"""Allowlisted Lab requests shared by CLI and the trusted HTTP service."""
from dataclasses import asdict
from pathlib import Path

from kernel.utils import digest
from .discovery import comparisons
from .domain import CandidateSet, Evaluation, Structure
from .facts import Facts, select_rows, summarize
from .history import History
from .queries.history import show as show_history
from .queries.journal import show as show_journal
from .interaction import observe, state_signature
from .jobs import Jobs
from .operations import Operations
from .registry import OPERATIONS, describe
from .transparency import NOTE_WARNING
from .views import Views


def input_path(lab, value):
    path = Path(value)
    if not path.is_absolute():
        path = lab.workspace.path(str(path))
    path = path.resolve()
    allowed = [lab.workspace.root / name for name in ("scratch", "inputs", "artifacts")]
    if not any(path.is_relative_to(root) for root in allowed):
        raise ValueError("Imports must be placed in campaign scratch (or refer to its existing artifacts/inputs)")
    if not path.is_file():
        raise ValueError("Import file does not exist")
    return path


def dispatch(lab, command, *, session_id=None):
    if not isinstance(command, dict):
        raise ValueError("Request must be an object")
    command = dict(command)
    view = command.pop("view", "json")
    if view not in {"json", "compact", "table", "brief"}:
        raise ValueError("view must be json, compact, table or brief")
    before = state_signature(lab)
    try:
        value = _dispatch(lab, command)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        warning = observe(lab, command, before, session_id)
        if warning:
            raise ValueError(f"{exc}\n{warning['message']}") from exc
        raise
    warning = observe(lab, command, before, session_id)
    if view != 'json':
        value = Views(lab, feedback=command['action'] != 'job.list').project(value)
    if warning:
        value = (value | {'loop_warning': warning} if isinstance(value, dict)
                 else {'rows': value, 'loop_warning': warning})
    return value


def _dispatch(lab, command):
    if not isinstance(command, dict) or set(command) != {"action", "payload"}:
        raise ValueError("Request must contain action and payload")
    action, p = command["action"], command["payload"]
    if not isinstance(p, dict):
        raise ValueError("payload must be an object")
    if action == "tools":
        if set(p) - {"name", "all"}:
            raise ValueError("Unknown tools arguments")
        if p.get("name"):
            if p["name"] not in OPERATIONS:
                raise ValueError("Unknown operation")
            return describe(OPERATIONS[p["name"]], lab)
        return [describe(op, lab) for op in OPERATIONS.values() if op.default_visible or p.get("all")]
    if action == "show":
        if set(p) - {"kind", "ids", "verdict", "failed_rule", "failed_count", "limit", "offset", "sort_by", "descending", "members", "site"}:
            raise ValueError("Unknown show arguments")
        kind = p.get("kind", "summary")
        if kind == "results":
            facts = Facts(lab)
            selected = select_rows(facts.rows(p.get('ids', [])), p | {'limit': None, 'offset': 0})
            evaluations = [facts.state[row['evaluation']['id']] for row in selected if row['evaluation']]
            rows = select_rows(selected, {'offset': p.get('offset', 0), 'limit': p.get('limit')})
            return {'summary': facts.passed_statistics(evaluations), 'matching_rows': len(selected),
                    'rows': comparisons(lab, facts.state, rows)}
        if kind in {"summary", "campaign"}:
            return summarize(lab)
        if kind == "target":
            context = lab.workspace.context()
            return {"target": context["target"], "contract": context["contract"], "reward": context["reward"], "seed": lab.seed()}
        if kind == "history":
            return show_history(History(lab), p)
        if kind == "journal":
            return show_journal(History(lab), p)
        if p.get("ids"):
            values = [lab.get(i).to_dict() for i in p["ids"]]
            if kind != "compare" and any(v["kind"] != kind for v in values):
                raise ValueError("Object kind does not match requested view")
        else:
            values = [o.to_dict() for o in lab.list(kind)]
        if p.get("members"):
            if kind != "candidate_set":
                raise ValueError("--members requires candidate_set view")
            values = [dict(item, candidate_set_id=batch["id"]) for batch in values for item in batch["items"]]
        if p.get("verdict"):
            values = [v for v in values if v.get("verdict") == p["verdict"]]
        if p.get("failed_rule"):
            values = [v for v in values if p["failed_rule"] in v.get("failed_rules", [])]
        if p.get("failed_count") is not None:
            if type(p["failed_count"]) is not int or p["failed_count"] < 0 or kind != "evaluation":
                raise ValueError("failed_count requires an evaluation view and a nonnegative integer")
            values = [v for v in values if len(v.get("failed_rules", [])) == p["failed_count"]]
        if p.get("sort_by"):
            key = p["sort_by"].split(".")
            def get(v):
                for k in key:
                    v = v.get(k) if isinstance(v, dict) else None
                return v
            available = [v for v in values if get(v) is not None]
            missing = [v for v in values if get(v) is None]
            values = sorted(available, key=get, reverse=p.get("descending", False)) + missing
        limit = p.get("limit")
        if limit is not None:
            if type(limit) is not int or limit < 1:
                raise ValueError("limit must be a positive integer")
        offset = p.get("offset", 0)
        if type(offset) is not int or offset < 0:
            raise ValueError("offset must be a nonnegative integer")
        values = values[offset:offset + limit if limit is not None else None]
        values = [v | {'interpretation_warning': NOTE_WARNING, 'verified': False}
                  if v.get('kind') in {'experiment', 'note'} else v for v in values]
        return values
    if action == "experiment.start":
        if set(p) != {"hypothesis"}:
            raise ValueError("start only accepts hypothesis")
        return lab.start_experiment(p["hypothesis"]).to_dict()
    if action == "experiment.note":
        if set(p) - {"id", "text", "evidence_ids"}:
            raise ValueError("Unknown note arguments")
        return lab.note(p["id"], p["text"], p.get("evidence_ids", [])).to_dict()
    if action == "experiment.close":
        if set(p) - {"id", "conclusion", "abandoned"}:
            raise ValueError("Unknown close arguments")
        return lab.close_experiment(p["id"], p["conclusion"], abandoned=p.get("abandoned", False)).to_dict()
    if action == "import":
        allowed = {"kind", "experiment", "sequence", "file", "source", "title", "text", "parent_ids", "campaign", "object"}
        if set(p) - allowed:
            raise ValueError("Unknown import arguments")
        source = p.get("source") or {}
        if p["kind"] == "history":
            if any(p.get(k) for k in ('file', 'sequence', 'parent_ids', 'source')):
                raise ValueError('History import takes only campaign/object IDs and an experiment')
            return History(lab).import_object(p.get('campaign'), p.get('object'), p['experiment'])
        if p["kind"] == "evidence":
            return lab.import_evidence(p["title"], source, p.get("text", "")).to_dict()
        if p["kind"] not in {"candidate", "structure"}:
            raise ValueError("Import kind must be candidate, structure or evidence")
        path = input_path(lab, p["file"]) if p.get("file") else None
        sequence = p.get("sequence")
        if not sequence and path:
            from biology.structures import pdb_sequences
            sequence = pdb_sequences(path)["B"]
        source = source | {"category": "modified" if p.get("parent_ids") else "imported"}
        batch = lab.register_batch(p["experiment"], "imported", [{"sequence": sequence,
                                   "structure_file": str(path) if path else None,
                                   "parent_ids": p.get("parent_ids", [])}], source=source, role="reference")
        return batch.to_dict()
    jobs = Jobs(lab)
    if action == "submit":
        if set(p) - {"request", "key", "new_attempt"}:
            raise ValueError("Unknown submission arguments")
        request = p["request"]
        if request.get("file"):
            request = dict(request, file=str(input_path(lab, request["file"]).relative_to(lab.workspace.root)))
        return jobs.submit_response(request, key=p.get("key"), new_attempt=p.get("new_attempt", False))
    if action == "job.wait_many":
        if set(p) - {"ids", "mode", "timeout", "cursor"}:
            raise ValueError("Unknown multi-job wait arguments")
        return jobs.wait_many(p["ids"], mode=p.get("mode", "any"), timeout=p.get("timeout", 30), cursor=p.get("cursor")).copy()
    if action == "job.list":
        if p:
            raise ValueError("job list takes no arguments")
        return [job.to_dict() for job in jobs.list()]
    if action in {"job.show", "job.wait", "job.cancel"}:
        if set(p) - {"id", "timeout"}:
            raise ValueError("Unknown job arguments")
        if action == "job.wait":
            return jobs.wait(p["id"], p.get("timeout", 30)).to_dict()
        if action == "job.cancel":
            return jobs.cancel(p["id"]).to_dict()
        return jobs.get(p["id"]).to_dict()
    raise ValueError(f"Unknown or private action: {action}")
