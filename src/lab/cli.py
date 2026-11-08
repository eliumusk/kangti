"""Scientific commands over a single object and job API."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys
import urllib.request
import urllib.error

from .registry import OPS, OPERATIONS, describe


def parser():
    p = argparse.ArgumentParser(prog="lab", description=__doc__)
    p.add_argument("--root", type=Path, default=Path(os.environ.get("KANGTI_LAB_ROOT", ".")))
    commands = p.add_subparsers(dest="command", required=True)
    tools = commands.add_parser("tools", help="Discover methods, parameters and environment checks")
    tc = tools.add_subparsers(dest="subcommand", required=True)
    tc.add_parser("list").add_argument("--all", action="store_true", help="include methods hidden from the default menu")
    tc.add_parser("show").add_argument("name", nargs='+', help='operation, e.g. evaluate or structure repack')
    _execution(tc.add_parser("check"))
    show = commands.add_parser("show", help="Read objects, comparisons and summaries; no hidden inference")
    show.add_argument("kind", choices=("campaign", "target", "summary", "history", "results", "compare", "experiment",
                                      "candidate", "candidate_set", "structure", "prediction", "measurement",
                                      "evaluation", "evidence", "note"))
    show.add_argument("ids", nargs="*")
    show.add_argument("--verdict", choices=("pass", "fail", "incomplete"))
    show.add_argument("--failed-rule")
    show.add_argument("--failed-count", type=int, help="exact number of failed rules, for near-miss queries")
    show.add_argument("--limit", type=int)
    show.add_argument("--offset", type=int, default=0)
    show.add_argument("--site", help="restrict target history to an explicit site")
    show.add_argument("--sort-by")
    show.add_argument("--descending", action="store_true")
    show.add_argument("--members", action="store_true", help="filter/sort individual members of candidate sets")
    imp = commands.add_parser("import", help="Import a sequence, complete complex, or source evidence")
    imp.add_argument("--kind", choices=("candidate", "structure", "evidence", "history"), required=True)
    imp.add_argument("--campaign", help="source campaign ID in the configured target history")
    imp.add_argument("--object", help="candidate or structure ID in captured target history")
    imp.add_argument("--experiment")
    imp.add_argument("--sequence")
    imp.add_argument("--file")
    imp.add_argument("--url")
    imp.add_argument("--citation")
    imp.add_argument("--description")
    imp.add_argument("--parent", action="append", default=[])
    imp.add_argument("--title")
    imp.add_argument("--text", default="")
    exp = commands.add_parser("experiment", help="Record hypotheses, observations and conclusions")
    ec = exp.add_subparsers(dest="subcommand", required=True)
    ec.add_parser("start").add_argument("--hypothesis", required=True)
    note = ec.add_parser("note")
    note.add_argument("--id", required=True)
    note.add_argument("--text", required=True)
    note.add_argument("--evidence", action="append", default=[])
    close = ec.add_parser("close")
    close.add_argument("--id", required=True)
    close.add_argument("--conclusion", required=True)
    close.add_argument("--abandoned", action="store_true")
    job = commands.add_parser("job", help="Inspect, wait for or cancel durable computations")
    jc = job.add_subparsers(dest="subcommand", required=True)
    jc.add_parser("list")
    multi = jc.add_parser("wait-many", help="Wait for any/all jobs; use returned cursor to suppress old results")
    multi.add_argument("ids", nargs="+")
    multi.add_argument("--mode", choices=("any", "all"), default="any")
    multi.add_argument("--timeout", type=float, default=60)
    multi.add_argument("--cursor", type=json.loads, default={})
    for name in ("show", "wait", "cancel"):
        sub = jc.add_parser(name)
        sub.add_argument("id")
        if name == "wait":
            sub.add_argument("--timeout", type=float, default=30)
    for action in ("inspect", "generate", "structure", "predict", "measure", "evaluate"):
        variants = [op for op in OPS if op.action == action]
        sub = commands.add_parser(action, help="; ".join(op.description for op in variants if op.default_visible))
        if action == "structure":
            sub.add_argument("method", choices=[op.method for op in variants])
        elif action in {"generate", "measure", "predict"}:
            sub.add_argument("--model" if action == "predict" else "--method", dest="method",
                             choices=[op.method for op in variants], required=True,
                             metavar="{" + ",".join(op.method for op in variants if op.default_visible) + "}")
        else:
            sub.set_defaults(method=variants[0].method)
        sub.add_argument("--input", dest="refs", action="append", default=[], help="candidate, structure or set ID; repeatable")
        sub.add_argument("--experiment", required=action != "inspect")
        sub.add_argument("--source", help="parent structure ID or seed")
        sub.add_argument("--file", help="input file within campaign scratch, for structure prepare")
        sub.add_argument("--structure-id", help="explicit submitted structure when a candidate has multiple poses")
        sub.add_argument("--help-route", action="store_true",
                         help="show the typed input/output route for this action and exit")
        added = set()
        for op in variants:
            for name, parameter in op.parameters.items():
                if name in added:
                    continue
                added.add(name)
                flag = "--" + name.replace("_", "-")
                options = {"dest": name, "default": argparse.SUPPRESS,
                           "help": parameter.help if op.default_visible else argparse.SUPPRESS}
                if parameter.type is bool:
                    options["action"] = "store_true"
                else:
                    options["type"] = parameter.type
                sub.add_argument(flag, **options)
        _execution(sub)
    # One explicit output option works before or after the subcommand.
    def output_options(parser):
        parser.add_argument("--format", choices=("json", "compact", "table", "brief"), default=argparse.SUPPRESS)
        for action in parser._actions:
            if isinstance(action, argparse._SubParsersAction):
                for child in action.choices.values():
                    output_options(child)
    output_options(p)
    return p


def _execution(p):
    p.add_argument("--wait", type=float, default=0, help="wait up to 60 seconds, otherwise return Job ID immediately")
    p.add_argument("--key", help="idempotency key for this request")
    p.add_argument("--new-attempt", action="store_true", help="start a new job attempt; evaluate still reuses fixed-protocol evidence")


def request_for(args):
    d = vars(args)
    command = args.command
    if command == "tools" and args.subcommand != "check":
        name = '.'.join(args.name) if d.get('name') else None
        if name and name not in OPERATIONS:
            matches = [op.name for op in OPS if op.action == name]
            if len(matches) != 1:
                raise ValueError(f'Unknown or ambiguous operation: {name}')
            name = matches[0]
        return {"action": "tools", "payload": {"name": name, "all": d.get('all', False)}}
    if command == "show":
        return {"action": "show", "payload": {k: d[k] for k in ("kind", "ids", "verdict", "failed_rule", "failed_count", "limit", "offset", "sort_by", "descending", "members", "site")}}
    if command == "import":
        return {"action": "import", "payload": {"kind": args.kind, "experiment": args.experiment,
                "campaign": args.campaign, "object": args.object,
                "sequence": args.sequence, "file": args.file, "parent_ids": args.parent, "title": args.title,
                "text": args.text, "source": {k: d[k] for k in ("url", "citation", "description") if d[k]}}}
    if command == "experiment":
        if args.subcommand == "start":
            payload = {"hypothesis": args.hypothesis}
        elif args.subcommand == "note":
            payload = {"id": args.id, "text": args.text, "evidence_ids": args.evidence}
        else:
            payload = {"id": args.id, "conclusion": args.conclusion, "abandoned": args.abandoned}
        return {"action": f"experiment.{args.subcommand}", "payload": payload}
    if command == "job" and args.subcommand == "wait-many":
        return {"action": "job.wait_many", "payload": {k:d[k] for k in ("ids","mode","timeout","cursor")}}
    if command == "job":
        return {"action": f"job.{args.subcommand}", "payload": {k: d[k] for k in ("id", "timeout") if k in d}}
    name = "tools.check" if command == "tools" else f"{command}.{args.method}"
    op = OPERATIONS[name]
    all_parameters = {name for item in OPS if item.action == command for name in item.parameters}
    supplied = {k: d[k] for k in all_parameters if k in d}
    params = op.normalize(supplied)
    request = {"operation": name, "parameters": params, "refs": d.get("refs", [])}
    for key in ("experiment", "source", "file", "structure_id"):
        if d.get(key) is not None:
            request[key] = d[key]
    return {"action": "submit", "payload": {"request": request, "key": args.key, "new_attempt": args.new_attempt}}


def call(root, command):
    endpoint = os.environ.get("KANGTI_LAB_ENDPOINT")
    client_path = Path(root) / "inputs/client.json"
    client = json.loads(client_path.read_text()) if client_path.is_file() else {}
    endpoint = endpoint or client.get("endpoint")
    if endpoint:
        token_path = os.environ.get("KANGTI_LAB_TOKEN_FILE") or client.get("token_file")
        if not token_path:
            raise ValueError("Lab client credential path is missing")
        token = Path(token_path).read_text().strip()
        if endpoint.startswith("unix:"):
            import http.client
            import socket
            class LocalConnection(http.client.HTTPConnection):
                def connect(self):
                    self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
                    self.sock.settimeout(self.timeout)
                    self.sock.connect(endpoint[5:])
            connection = LocalConnection("localhost", timeout=75)
            try:
                connection.request("POST", "/request", json.dumps(command),
                                   {"Content-Type": "application/json", "Authorization": "Bearer " + token})
                response = connection.getresponse()
                body = json.loads(response.read())
                if response.status != 200:
                    raise ValueError(body.get("error", f"HTTP {response.status}"))
                return body["result"]
            finally:
                connection.close()
        req = urllib.request.Request(endpoint + "/request", json.dumps(command).encode(),
                                     headers={"Content-Type": "application/json", "Authorization": "Bearer " + token})
        try:
            with urllib.request.urlopen(req, timeout=75) as response:
                return json.load(response)["result"]
        except urllib.error.HTTPError as exc:
            body = json.loads(exc.read())
            raise ValueError(body.get("error", str(exc))) from None
    from .api import dispatch
    from .lab import Lab
    return dispatch(Lab.open(root), command)


def wait_many_call(root, command):
    import time
    seconds = command["payload"].get("timeout", 60)
    if not 0 <= seconds <= 3600:
        raise ValueError("Client wait timeout must be in 0..3600")
    deadline = time.monotonic() + seconds
    current = dict(command["payload"])
    cursor = current.get("cursor")
    if isinstance(cursor, dict):
        # Reuse a cursor after dropping finished jobs without hand-editing it.
        selected = set(current["ids"])
        current["cursor"] = {key: value for key, value in cursor.items() if key in selected}
    changed = {}
    while True:
        current["timeout"] = min(60, max(0., deadline-time.monotonic()))
        value = call(root, command | {"payload": current})
        changed.update({job["id"]:job for job in value["jobs"]})
        if value["condition_met"] or value["all_finished"] or time.monotonic() >= deadline:
            return value | {"jobs":list(changed.values())}
        current["cursor"] = value["cursor"]


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        command = request_for(args)
        if getattr(args, 'help_route', False):
            op = OPERATIONS[f"{args.command}.{args.method}"]
            print(json.dumps({'operation':op.name,'inputs':op.inputs,'outputs':op.outputs,
                              'next_steps': {'generate':'register candidates; build missing structures; evaluate.v4',
                                              'structure':'evaluate.v4 on returned structure IDs',
                                              'evaluate':'inspect Evaluation verdict and failed_rules',
                                              'predict':'do not submit prediction as original design'} .get(args.command,'')},ensure_ascii=False,indent=2))
            return 0
        output_format = getattr(args, "format", os.environ.get("KANGTI_LAB_FORMAT", "json"))
        command["view"] = output_format
        if command["action"] == "tools" and not (args.root / "lab.json").is_file() and not os.environ.get("KANGTI_LAB_ENDPOINT"):
            name = command["payload"].get("name")
            result = describe(OPERATIONS[name]) if name else [describe(op) for op in OPS if op.default_visible or command["payload"].get("all")]
        else:
            result = wait_many_call(args.root, command) if command["action"] == "job.wait_many" else call(args.root, command)
        if command["action"] == "submit" and args.wait and result.get('execution') in {'queued', 'running'}:
            submission = result
            result = call(args.root, {"action": "job.wait", "view": output_format, "payload": {"id": result["id"], "timeout": args.wait}})
            result.update({k: submission[k] for k in ('job_reused', 'messages', 'loop_warning') if k in submission})
            if submission.get('execution') == 'succeeded' and submission.get('job_reused'):
                result['result'] = submission['result']
        if output_format in {'brief', 'table'}:
            from .views import notices
            for message in notices(result):
                print(message)
        if output_format == "table":
            from .views import table
            print(table(result))
        elif output_format == 'brief':
            from .discovery import brief
            print(brief(result))
        else:
            print(json.dumps({"schema_version": 2, "result": result}, ensure_ascii=False, indent=2))
        return 1 if isinstance(result, dict) and result.get("execution") in {"failed", "timed_out", "interrupted"} else 0
    except Exception as exc:
        print(json.dumps({"schema_version": 2, "error": {"kind": "request_error", "message": str(exc)}},
                         ensure_ascii=False), file=sys.stderr)
        return 1
