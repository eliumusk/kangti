"""Dispatch a batch of exploration runs across the registered hosts.

This replaces the hand-written launch scripts: one queue, one lane per host slot,
one retry policy, one summary table. A lane is a host plus the GPUs it may hand
out; each run inside a lane takes its own leases, so the fleet never probes GPU
memory itself and two lanes on one host cannot collide.

Every unit is a (target, site) pair from `targets/`. A run is only considered
finished when it reports `completed` or `incomplete`; anything else is retried
with backoff. `--label` names the batch: it goes into the run names, decides what
`--rerun` would redo, and selects the runs the summary counts.
"""
import argparse
import json
from pathlib import Path
import queue
import shlex
import socket
import subprocess
import threading
import time

from runtime import single_writer
from settings import ROOT, load_config
from utils import read_json

FINISHED = ("completed", "incomplete")
SSH_OPTIONS = ["-o", "BatchMode=yes", "-o", "ConnectTimeout=10",
               "-o", "ServerAliveInterval=30", "-o", "ServerAliveCountMax=6"]


class Journal:
    """Append-only batch log, safe to write from every lane."""

    def __init__(self, path):
        self.path = Path(path)
        self.lock = threading.Lock()

    def write(self, line):
        with self.lock, self.path.open("a") as handle:
            handle.write(f"[{time.strftime('%Y-%m-%dT%H:%M:%S', time.gmtime())}] {line}\n")

    def lines(self):
        return self.path.read_text().splitlines() if self.path.is_file() else []


def panel(root, only=None, limit=None):
    """Every (target, site) the project can run, in panel order."""
    units = []
    for path in sorted((Path(root) / "targets").glob("*/target.json")):
        for site in read_json(path)["targets"]:
            units.append((path.parent.name, site["id"]))
    if only:
        wanted = set(only)
        units = [unit for unit in units if wanted & set(unit)]
    return units[:limit] if limit else units


def completed_sites(root, label):
    """Sites this label already finished; a rerun of the fleet would skip them."""
    done = set()
    for path in (Path(root) / "runs").glob("*/run.json"):
        record = read_json(path)
        if record.get("label") == label and record.get("status") == "completed":
            done.add(record.get("site"))
    return done


def lane_command(target, site, lane, args, root):
    """The run.py invocation for one unit on one lane."""
    argv = [args.python, str(Path(root) / "src/run.py"), "--target", target, "--site", site,
            "--backend", "codex", "--workers", str(args.workers), "--gpus", lane["gpus"],
            "--label", args.label]
    for flag, value in (("--hours", args.hours), ("--task", args.task)):
        if value:
            argv += [flag, str(value)]
    return argv


def invoked(argv, lane, args, root):
    """Run one unit locally, or on the lane's host over ssh."""
    if lane["local"]:
        return subprocess.run(argv, cwd=root, capture_output=True, text=True,
                              timeout=lane["timeout"], stdin=subprocess.DEVNULL)
    remote = f"cd {shlex.quote(str(root))} && {shlex.join(argv)}"
    return subprocess.run(["ssh", *SSH_OPTIONS, f"{args.ssh_user}@{lane['ip']}", remote],
                          capture_output=True, text=True, timeout=lane["timeout"], stdin=subprocess.DEVNULL)


def outcome(stdout, returncode):
    """run.py prints its run path, then one JSON line describing the run."""
    for line in reversed([line for line in stdout.splitlines() if line.strip()]):
        try:
            status = json.loads(line).get("status")
        except json.JSONDecodeError:
            continue
        return status or "unknown"
    return "completed" if returncode == 0 else "failed"


def calibrate(unit, lane, args, root, log_directory, journal):
    """Keep retrying one unit on one lane until it finishes or the attempts run out."""
    target, site = unit
    for attempt in range(1, args.attempts + 1):
        argv = lane_command(target, site, lane, args, root)
        journal.write(f"{lane['name']} launch {site} attempt={attempt} workers={args.workers}")
        try:
            result = invoked(argv, lane, args, root)
        except subprocess.TimeoutExpired as exc:
            result = subprocess.CompletedProcess(argv, 1, exc.stdout or "", str(exc))
        (Path(log_directory) / f"{site}.attempt{attempt}.log").write_text(
            " ".join(shlex.quote(a) for a in argv) + "\n\n" + result.stdout + result.stderr)
        status = outcome(result.stdout, result.returncode)
        journal.write(f"{lane['name']} done {site} attempt={attempt} status={status}")
        if status in FINISHED:
            return {"site": site, "status": status, "attempts": attempt}
        if attempt < args.attempts:
            time.sleep(args.backoff)
    journal.write(f"{lane['name']} GIVEUP {site} after {args.attempts} attempts")
    return {"site": site, "status": "giveup", "attempts": args.attempts}


def dispatch(units, lanes, args, root, log_directory, journal):
    pending = queue.Queue()
    for unit in units:
        pending.put(unit)
    outcomes, lock = [], threading.Lock()

    def lane_worker(lane):
        while True:
            try:
                unit = pending.get_nowait()
            except queue.Empty:
                return
            result = calibrate(unit, lane, args, root, log_directory, journal)
            with lock:
                outcomes.append(result)

    threads = [threading.Thread(target=lane_worker, args=(lane,), daemon=True) for lane in lanes]
    for thread in threads:
        thread.start()
    try:
        for thread in threads:
            while thread.is_alive():
                thread.join(timeout=1)
    except KeyboardInterrupt:
        journal.write("interrupted; containers keep running and runs stay on disk")
    return outcomes


# A candidate the reward chain measured more than once inside one run settles on its most
# informative verdict: `pass` beats `fail` beats `incomplete`, because `incomplete` means
# "no verdict" rather than a fifth outcome. Without a rule the count would depend on the
# order `rglob` happens to walk the panels, and the same run would report two different
# pass totals for one disk.
VERDICT_RANK = {"pass": 2, "fail": 1, "incomplete": 0}


def tally(directory):
    """One run's reward panels as candidate verdicts plus the rule histograms.

    A reward directory is rewritten in place while a panel is still being measured, so a
    report that says it is unfinished is skipped rather than counted short.
    """
    totals = {"candidates": {}, "unfinished_panels": 0, "failed_rules": {}, "short_circuit": {}}
    for report_path in sorted(Path(directory).rglob("reward-report.json")):
        report = read_json(report_path)
        if report.get("measurement_complete") is False or "candidates" not in report:
            totals["unfinished_panels"] += 1
            continue
        for rule, count in (report.get("failed_rule_counts") or {}).items():
            totals["failed_rules"][rule] = totals["failed_rules"].get(rule, 0) + count
        for stage, count in (report.get("short_circuit_counts") or {}).items():
            totals["short_circuit"][stage] = totals["short_circuit"].get(stage, 0) + count
        for candidate in report["candidates"]:
            key, status = candidate.get("sequence") or candidate["id"], candidate["status"]
            if key not in totals["candidates"] or VERDICT_RANK[status] > VERDICT_RANK[totals["candidates"][key]]:
                totals["candidates"][key] = status
    return totals


def summarize(root, label):
    """Count candidates per site: submitted, fully evaluated, and all 15 gates passed."""
    rows = {}
    for run in sorted((Path(root) / "runs").glob("*/")):
        record_path = run / "run.json"
        if not record_path.is_file():
            continue
        record = read_json(record_path)
        if record.get("label") != label:
            continue
        counters = rows.setdefault(record.get("site"), {
            "runs": 0, "submitted": 0, "evaluated": 0, "passed": 0, "unfinished_panels": 0})
        counters["runs"] += 1
        totals = tally(run)
        counters["unfinished_panels"] += totals["unfinished_panels"]
        for status in totals["candidates"].values():
            counters["submitted"] += 1
            counters["evaluated"] += status != "incomplete"
            counters["passed"] += status == "pass"
    return rows


def print_summary(rows, units, outcomes):
    print(f"{'site':<28}{'runs':>5}{'submitted':>10}{'evaluated':>10}{'passed':>7}{'open':>6}")
    totals = {"runs": 0, "submitted": 0, "evaluated": 0, "passed": 0, "unfinished_panels": 0}
    for site, counters in sorted(rows.items()):
        print(f"{site:<28}{counters['runs']:>5}{counters['submitted']:>10}"
              f"{counters['evaluated']:>10}{counters['passed']:>7}{counters['unfinished_panels']:>6}")
        for key in totals:
            totals[key] += counters[key]
    print(f"{'TOTAL':<28}{totals['runs']:>5}{totals['submitted']:>10}"
          f"{totals['evaluated']:>10}{totals['passed']:>7}{totals['unfinished_panels']:>6}")
    if outcomes:
        counts = {}
        for result in outcomes:
            counts[result["status"]] = counts.get(result["status"], 0) + 1
        print("batch outcomes: " + ", ".join(f"{k}={v}" for k, v in sorted(counts.items())))
    missed = [site for _, site in units if site not in rows]
    if missed:
        print("no result yet: " + ", ".join(missed))


def lanes_for(config, args, local_name):
    """One lane per host slot. Every lane of a host may use all of that host's GPUs."""
    hosts = [host for host in config["hosts"] if not args.hosts or host["name"] in args.hosts]
    timeout = args.hours * 3600 + 900 if args.hours else None
    lanes = []
    for host in hosts:
        gpus = ",".join(str(index) for index in range(int(host["gpus"])))
        for slot in range(args.lanes_per_host):
            lanes.append({"name": f"{host['name']}#{slot + 1}", "host": host["name"], "ip": host["ip"],
                          "gpus": gpus, "local": host["name"] == local_name, "timeout": timeout})
    return lanes


def tsv(rows):
    lines = ["\t".join(["site", "runs", "submitted", "evaluated", "passed", "unfinished_panels"])]
    for site, counters in sorted(rows.items()):
        lines.append("\t".join([site] + [str(counters[key]) for key in
                     ("runs", "submitted", "evaluated", "passed", "unfinished_panels")]))
    return "\n".join(lines) + "\n"


def parser():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--label", required=True, help="Batch name: run names, rerun skipping and the summary all key off it")
    p.add_argument("--only", help="Comma-separated target directories or site ids to run")
    p.add_argument("--limit", type=int, help="Run at most this many units")
    p.add_argument("--hosts", help="Comma-separated names from config.toml; default every registered host")
    p.add_argument("--lanes-per-host", type=int, default=2, help="Concurrent runs per host (default 2)")
    p.add_argument("--workers", type=int, default=2, help="Sub-agents inside each run")
    p.add_argument("--attempts", type=int, default=6, help="Attempts per unit before giving up")
    p.add_argument("--backoff", type=int, default=600, help="Seconds to wait between attempts")
    p.add_argument("--hours", type=float, default=3, help="Wall-clock cap per run; 0 for no cap")
    p.add_argument("--task", type=Path, help="Extra task Markdown handed to every run of the batch")
    p.add_argument("--python", default="python3", help="Host interpreter that launches run.py")
    p.add_argument("--ssh-user", default="fenyi", help="Account used for the remote hosts")
    p.add_argument("--rerun", action="store_true", help="Also redo units this label already completed")
    p.add_argument("--dry-run", action="store_true", help="Print the commands that would run, then stop")
    p.add_argument("--summary-only", action="store_true", help="Print the summary table and stop")
    p.add_argument("--log-dir", type=Path, help="Defaults to tasks/batches/fleet-<label>-<date>")
    return p


def main():
    args = parser().parse_args()
    if not args.hours:
        args.hours = None
    root = ROOT
    log_directory = args.log_dir or root / "tasks/batches" / f"fleet-{args.label}-{time.strftime('%Y%m%d', time.gmtime())}"
    selected = panel(root, args.only.split(",") if args.only else None, args.limit)
    units = selected if args.rerun else [u for u in selected if u[1] not in completed_sites(root, args.label)]
    lanes = lanes_for(load_config(), args, socket.gethostname())
    if not lanes:
        raise SystemExit("No host selected; check --hosts against config.toml")
    if args.dry_run:
        for index, (target, site) in enumerate(units):
            lane = lanes[index % len(lanes)]
            print(f"{lane['name']}  " + shlex.join(lane_command(target, site, lane, args, root)))
        print(f"{len(units)} units, {len(lanes)} lanes, workers {args.workers}, "
              f"hours {args.hours}; log would be {log_directory}")
        return 0
    if args.summary_only:
        print_summary(summarize(root, args.label), selected, [])
        return 0
    if not units:
        print(f"Nothing to do: label {args.label} already completed all {len(selected)} selected units")
        return 0
    log_directory.mkdir(parents=True, exist_ok=True)
    journal = Journal(log_directory / "queue.log")
    print(f"{len(units)} units on {len(lanes)} lanes (label {args.label}, workers {args.workers}, "
          f"hours {args.hours}); log {log_directory}", flush=True)
    with single_writer(log_directory):
        outcomes = dispatch(units, lanes, args, root, log_directory, journal)
        rows = summarize(root, args.label)
        print_summary(rows, selected, outcomes)
        (log_directory / "summary.tsv").write_text(tsv(rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
