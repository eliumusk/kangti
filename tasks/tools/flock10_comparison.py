"""Solo vs flock-10 comparison for the vegfa experiment (2026-10-23/24).

Read-only. Produces the three-metric comparison (pass rate, effective
independence, polish) plus collective vs per-agent views and joint pose
clustering across both arms. The comparison answers: with the same GPU pool
and wall clock, does 10-direction exploration convert evaluation budget into
more and more independent passing solutions than single-agent exploration?
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from lab.audit import audit  # noqa: E402


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--solo", type=Path, required=True)
    parser.add_argument("--flock-glob", default="runs/20261024-il12b-flock-a*",
                        help="glob for flock campaign roots")
    parser.add_argument("--history-root", type=Path, default=ROOT / "runs")
    args = parser.parse_args(argv)

    import glob as globlib
    flock_roots = [Path(p) for p in sorted(globlib.glob(str(args.flock_glob)))]
    all_roots = [args.solo, *flock_roots]
    rows = [audit(root, history_roots=[args.history_root], current_roots=all_roots)
            for root in all_roots]
    solo, flock = rows[0], rows[1:]

    def metric(row, *keys):
        value = row
        for key in keys:
            value = (value or {}).get(key) if isinstance(value, dict) else None
        return value

    print("== A 臂 solo ==")
    print(f"  candidates={solo['candidates']} evaluated={solo['evaluated']} "
          f"pass={solo['pass']} rate={solo['pass_rate']} "
          f"fresh={solo['fresh_pass']} uniq_seq={solo['unique_pass_sequences']}")
    print(f"  effective_cdr3={metric(solo, 'effective_independent', 'pass_cdr3')} "
          f"one_shot={solo['polish']['one_shot_share']} "
          f"stage1={solo['stage1_survival']} "
          f"gpu_h={(solo['reward']['gpu_seconds'] or 0) / 3600:.2f}")

    total_evaluated = sum(r["evaluated"] for r in flock)
    total_pass = sum(r["pass"] for r in flock)
    total_fresh = sum(r["fresh_pass"] for r in flock)
    total_gpu = sum(r["reward"]["gpu_seconds"] or 0 for r in flock) / 3600

    print("\n== B 臂 flock-10（合计） ==")
    print(f"  agents={len(flock)} evaluated={total_evaluated} pass={total_pass} "
          f"rate={round(total_pass / total_evaluated, 4) if total_evaluated else None} "
          f"fresh={total_fresh} "
          f"uniq_seq={sum(r['unique_pass_sequences'] for r in flock)}")
    print(f"  total_gpu_h={total_gpu:.2f} per_agent_gpu_h={total_gpu / len(flock):.2f}")

    print("\n== 每站 ==")
    for row in flock:
        name = row["campaign"].replace("20261023-vegfa-flock-", "")
        eff = metric(row, "effective_independent", "pass_cdr3", "effective")
        one = (row["polish"]["one_shot_share"] or 0)
        print(f"  {name}: eval={row['evaluated']:>3} pass={row['pass']:>2} "
              f"fresh={row['fresh_pass']:>2} eff={eff} one_shot={one:.0%} "
              f"stage1={row['stage1_survival']}")

    # joint attribution: which agent found each pass
    print("\n== pass 归属 ==")
    for row in flock + [solo]:
        for item in row["pass_attribution"]:
            print(f"  {row['campaign'].replace('20261023-vegfa-', '')}: "
                  f"{item['candidate'][:20]} via {item['origin_tool']} "
                  f"(exp {str(item['experiment'])[:8]}, parents={item['parent_count']})")

    # near-miss comparison when neither arm passes
    print("\n== Stage-I 存活 / 近失 ==")
    for label, row in (("solo", solo), *[(r["campaign"].replace("20261023-vegfa-flock-", ""), r)
                                          for r in flock]):
        print(f"  {label}: stage1={row['stage1_survival']} "
              f"failed_rules={dict(list(row['failed_rules'].items())[:5])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
