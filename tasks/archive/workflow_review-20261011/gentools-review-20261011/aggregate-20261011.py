#!/usr/bin/env python3
"""汇总 gentools-env 批次（2026-10-10 六抗原 + 2026-10-11 补跑/补评）的全部 reward 结果。

口径：
- 只统计 label 为 gentools-env 的 run（20261010 六个抗原的有效 run + 20261011 arc-nl/fxn 补跑）。
- 逐候选按 (run, sequence) 去重（同一序列重复评价只计一次，含 seed 参考的重复打分）。
- 工具归属按候选 id/路径模式；显式 control/fallback 批次（fxn 的 PyRosetta 对照）
  与内置路线（MPNN/Rosetta/seed）单独计数，不计入生成式合计。
输出 Markdown 表 + 明细 TSV。
"""
import collections
import glob
import json

ROWS = collections.defaultdict(collections.Counter)
NEAR = []
DETAIL = []
SEEN = set()


def attribute(path, cid):
    p = path.lower()
    if "controls" in p or "fallback" in p:
        return "control-pyrosetta"
    if "boltzgen" in p or cid.startswith(("boltzgen", "bg_")):
        return "boltzgen"
    if "bindcraft" in p:
        return "bindcraft2"
    if cid.startswith(("bc2_", "bc-", "bindcraft_t")):
        return "bindcraft2"
    if "rescore-20261011" in p:
        batch = p.split("rescore-20261011/")[1]
        if batch.startswith(("bc2-", "bc0")):
            return "bindcraft2"
    return "built-in"


for rep in glob.glob("runs/2026101[01]-*-vhh-gentools-env-*/workers/**/reward-report.json", recursive=True):
    run = rep.split("/")[1]
    antigen = run.split("-vhh-")[0].split("-", 1)[1]
    report = json.load(open(rep))
    for c in report["candidates"]:
        key = (run, c.get("sequence") or c["id"])
        if key in SEEN:
            continue
        SEEN.add(key)
        n_pass = 15 - len(c["failed_rules"]) - len(c.get("unavailable_rules", []))
        tool = attribute(rep, c["id"])
        fails = ",".join(c["failed_rules"] + c.get("unavailable_rules", []))
        ROWS[(antigen, tool)]["n"] += 1
        ROWS[(antigen, tool)]["pass"] += n_pass == 15
        if n_pass >= 13:
            NEAR.append((n_pass, antigen, tool, c["id"], fails, run))
        DETAIL.append((run, antigen, tool, c["id"], n_pass, fails))

print("| 抗原 | 路线 | 评分数 | 全过 |")
print("|---|---|---:|---:|")
total = collections.Counter()
for (antigen, tool), cnt in sorted(ROWS.items()):
    print(f"| {antigen} | {tool} | {cnt['n']} | {cnt['pass']} |")
    if tool in ("bindcraft2", "boltzgen"):
        total["n"] += cnt["n"]
        total["pass"] += cnt["pass"]
print(f"| **合计（仅生成式）** | | **{total['n']}** | **{total['pass']}** |")
print()
print("| 通过数 | 抗原 | 路线 | 候选 | 未过项 | run |")
print("|---:|---|---|---|---|---|")
for n, antigen, tool, cid, fails, run in sorted(NEAR, key=lambda x: (-x[0], x[1])):
    print(f"| {n}/15 | {antigen} | {tool} | {cid} | {fails} | {run} |")

with open("workflow_review/gentools-20261010/detail-20261011.tsv", "w") as f:
    f.write("run\tantigen\ttool\tcandidate\tpassed_rules\tfailed_rules\n")
    for d in DETAIL:
        f.write("\t".join(map(str, d)) + "\n")
print(f"\ndetail rows: {len(DETAIL)} -> workflow_review/gentools-20261010/detail-20261011.tsv")
