#!/usr/bin/env python3
"""Batch screen report: per-target metrics table + cross-target distribution.

Offline analysis over finished batch campaigns. Read-only: imports lab.audit
and never touches run directories. Usage:

    PYTHONPATH=src python3 tasks/tools/batch_screen_report.py --prefix runs/20261025-batch- [--out FILE.md]

Outputs a markdown report: one row per target (evals / pass / fresh /
effective_independent / polish / stage1_survival / top failed rules /
launch status), then cross-target aggregates (failed-rule frequency as the
failure-archetype proxy, tool usage, GPU cost, pass-rate histogram).
"""
from __future__ import annotations

import argparse
import glob
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, "src")

from lab.audit import audit  # noqa: E402


def fmt(x, nd=2):
    if x is None:
        return "—"
    if isinstance(x, float):
        return f"{x:.{nd}f}"
    return str(x)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--prefix", default="runs/20261025-batch-")
    ap.add_argument("--out", default=None, help="write markdown here instead of stdout")
    args = ap.parse_args()

    roots = sorted(Path(p) for p in glob.glob(args.prefix + "*"))
    roots = [r for r in roots if (r / "journal.jsonl").is_file()]
    if not roots:
        print(f"no campaigns under {args.prefix}*", file=sys.stderr)
        return 1

    rows = []
    for root in roots:
        try:
            a = audit(root, current_roots=[root])  # same semantics as `lab audit`
        except Exception as exc:  # a broken run must not sink the report
            rows.append({"campaign": root.name, "error": str(exc)})
            continue
        rows.append(a)

    lines = []
    lines.append(f"# Batch screen report — {len(rows)} campaigns ({args.prefix})\n")

    ok = [r for r in rows if "error" not in r]
    if rows and len(ok) < len(rows):
        lines.append(f"({len(rows) - len(ok)} campaign(s) failed to audit)\n")

    lines.append("| target | evals | pass | fresh | eff.ind | 1shot | stg1 | top failed rules | tools | gpu_s | status |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|---|")
    tot_ev = tot_pass = tot_fresh = 0
    status_counter = Counter()
    rule_counter = Counter()
    tool_counter = Counter()
    gpu_total = 0.0
    for r in sorted(ok, key=lambda x: -(x.get("pass", 0))):
        tot_ev += r.get("evaluated", 0)
        tot_pass += r.get("pass", 0)
        tot_fresh += r.get("fresh_pass", 0)
        status_counter[r.get("launch_status", "?")] += 1
        for rule, n in (r.get("failed_rules") or {}).items():
            rule_counter[rule] += n
        for tool, n in (r.get("tool_runs_by_name") or {}).items():
            tool_counter[tool] += n
        gpu_total += (r.get("reward") or {}).get("gpu_seconds", 0) or 0
        eff = (r.get("effective_independent") or {}).get("pass_cdr3", {}).get("effective")
        one = (r.get("polish") or {}).get("one_shot_share")
        rules = (r.get("failed_rules") or {})
        top_rules = ",".join(k for k, _ in sorted(rules.items(), key=lambda kv: -kv[1])[:3]) or "—"
        lines.append(
            f"| {r['target']} | {r.get('evaluated', 0)} | {r.get('pass', 0)} | {r.get('fresh_pass', 0)} "
            f"| {fmt(eff)} | {fmt(one)} | {fmt(r.get('stage1_survival'))} | {top_rules} "
            f"| {r.get('candidates', 0)}c | {round((r.get('reward') or {}).get('gpu_seconds', 0) or 0)} "
            f"| {r.get('launch_status', '?')} |"
        )

    n = len(ok)
    lines.append("")
    lines.append(f"- campaigns: {n} | evaluations: {tot_ev} | passes: {tot_pass} | fresh passes: {tot_fresh}")
    lines.append(f"- targets with ≥1 pass: {sum(1 for r in ok if r.get('pass', 0) > 0)}/{n}")
    if tot_ev:
        lines.append(f"- pooled pass rate: {tot_pass / tot_ev * 100:.1f}% ({tot_pass}/{tot_ev})")
    lines.append(f"- launch statuses: {dict(status_counter)}")
    lines.append(f"- total reward GPU seconds: {round(gpu_total)} ({gpu_total / 3600:.1f} h)")
    lines.append("")
    lines.append("## Failed-rule frequency (failure-archetype proxy)\n")
    lines.append("| rule | total failures | campaigns hitting it |")
    lines.append("|---|---|---|")
    for rule, cnt in rule_counter.most_common():
        ncamp = sum(1 for r in ok if rule in (r.get("failed_rules") or {}))
        lines.append(f"| {rule} | {cnt} | {ncamp} |")
    lines.append("")
    lines.append("## Tool usage (all campaigns)\n")
    lines.append("| tool | runs |")
    lines.append("|---|---|")
    for tool, cnt in tool_counter.most_common():
        lines.append(f"| {tool} | {cnt} |")

    text = "\n".join(lines) + "\n"
    if args.out:
        Path(args.out).write_text(text)
        print(f"wrote {args.out} ({n} campaigns)")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
