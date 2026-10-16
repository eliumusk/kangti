"""Split a site's submitted candidates into first-seen and reused, per run. Read-only.

`history_mode=all` lets a run re-submit sequences an earlier run already measured, so a
site's `passed` count is not the same thing as "what this run designed". The reward chain
records every submitted candidate's own sequence in its panel's `request.json`, so walking
the site's runs in time order marks a candidate *reused* exactly when its sequence appeared
in an earlier run of the same site. A candidate whose sequence is not on disk counts as
unknown rather than fresh.

Usage:
Usage:
    python3 tasks/tools/reuse_split.py --site arc-nl-vhh-exploration
    python3 tasks/tools/reuse_split.py --site cfl1-vhh-exploration --json
"""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PANEL_DEPTH = 6


def panels(run):
    """Every reward panel directory under one run, without walking its design trees.

    Panels sit at whatever depth the worker chose (`workers/<w>/reward-<name>/`, but also
    `workers/<w>/reward/<name>/`), so this is a bounded walk that stops descending into a
    panel once it finds one.
    """
    found, stack = [], [(run / "workers", 0)]
    while stack:
        directory, depth = stack.pop()
        if (directory / "reward-report.json").is_file():
            found.append(directory)
            continue
        if depth < PANEL_DEPTH:
            stack += [(child, depth + 1) for child in directory.iterdir()
                      if child.is_dir() and not child.is_symlink()]
    return sorted(found)


def submitted_sequences(panel):
    """{candidate id: sequence} as the panel's own request recorded them."""
    request = panel / "request.json"
    if not request.is_file():
        return {}
    try:
        payload = json.loads(request.read_text())
    except json.JSONDecodeError:
        return {}
    return {candidate["id"]: candidate["sequence"]
            for candidate in payload.get("candidates") or []
            if isinstance(candidate.get("sequence"), str)}


def candidates(run):
    """[(candidate id, status, sequence or None)] over one run's reward panels.

    De-duplicated across the whole run exactly as `fleet.summarize` does. Reward reports
    never carry a `sequence` field, so that rule resolves to the candidate id; keying on
    the AF3 sequence instead would merge two differently-named copies of one design and
    make `submitted` disagree with the batch table.
    """
    rows, seen = [], set()
    for panel in panels(run):
        report = json.loads((panel / "reward-report.json").read_text())
        if report.get("measurement_complete") is False or "candidates" not in report:
            continue
        sequences = submitted_sequences(panel)
        for candidate in report["candidates"]:
            sequence = sequences.get(candidate["id"])
            if candidate["id"] in seen:
                continue
            seen.add(candidate["id"])
            rows.append((candidate["id"], candidate["status"], sequence))
    return rows


def runs_for_site(site):
    """This site's runs in launch order, whatever their label or outcome."""
    found = []
    for record_path in (ROOT / "runs").glob("*/run.json"):
        try:
            record = json.loads(record_path.read_text())
        except json.JSONDecodeError:
            continue
        if record.get("site") == site:
            found.append((record.get("started_at") or "", record_path.parent, record))
    return sorted(found)


def split(site):
    """Per-run counters, walking the site's runs in time order."""
    seen, rows = {}, []
    for _, run, record in runs_for_site(site):
        counters = {"run": run.name, "label": record.get("label"),
                    "status": record.get("status"), "submitted": 0, "passed": 0,
                    "reused_submitted": 0, "reused_passed": 0, "unknown_sequence": 0,
                    "fresh_passed": 0}
        run_sequences = []
        for candidate_id, status, sequence in candidates(run):
            counters["submitted"] += 1
            passed = status == "pass"
            counters["passed"] += passed
            if sequence is None:
                counters["unknown_sequence"] += 1
                continue
            run_sequences.append(sequence)
            if sequence in seen:
                counters["reused_submitted"] += 1
                counters["reused_passed"] += passed
            elif passed:
                counters["fresh_passed"] += 1
        for sequence in run_sequences:
            seen.setdefault(sequence, run.name)
        rows.append(counters)
    return rows


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--site", action="append", required=True, help="Site id, repeatable")
    p.add_argument("--json", action="store_true", help="Emit the per-run rows as JSON")
    args = p.parse_args(argv)
    table = {site: split(site) for site in args.site}
    if args.json:
        print(json.dumps(table, ensure_ascii=False, indent=2))
        return 0
    for site, rows in table.items():
        print(f"=== {site}")
        print(f"{'run':<46}{'label':>11}{'sub':>6}{'pass':>6}{'reuse_sub':>11}"
              f"{'reuse_pass':>11}{'fresh_pass':>11}{'unknown':>9}")
        for row in rows:
            print(f"{row['run']:<46}{str(row['label']):>11}{row['submitted']:>6}{row['passed']:>6}"
                  f"{row['reused_submitted']:>11}{row['reused_passed']:>11}"
                  f"{row['fresh_passed']:>11}{row['unknown_sequence']:>9}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
