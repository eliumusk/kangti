"""Launch the 10-target 5+1 fleet, one target per wave.

The validated fleet shape is 5 explorers + 1 finisher on 8 GPUs (rfk: 447
evaluations, 5 passes, 5.46 GPU-h, zero contention; 10 agents contend). This
script writes one task per role, starts six `lab.launch` processes for a
target, waits, then moves to the next target. It never edits a campaign and
never chooses a scientific direction at runtime: the direction is the task
text below, and the target prior card is injected by the launcher.

    PYTHONPATH=src python3 scripts/launch_fleet10.py --dry-run
    PYTHONPATH=src python3 scripts/launch_fleet10.py --wave 20261026

Each launch is one DSH trajectory: `runs/<wave>-fleet-<target>-<role>/
launches/launch-001/agent-console.jsonl`.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TARGETS = ["cfl1", "cep164-ntd", "dcx", "gsn", "isg15",
                   "klrk1", "hla-e", "cxcl13", "her2-d4-fragment", "bcma"]
ROLES = ["framework", "cdr3", "pose", "generator", "convert", "fin"]
ROLE_TEXT = {
    "framework": """本舰方向：**框架修复轴**。保留全部 CDR，只重采样 framework
（`lab sample --positions <framework 范围> --source seed.pdb --temperature 0.05-0.2`
→ `lab design --input` → 评估）。目标：不改 paratope，抬高界面置信度/几何。
这条路线在 il12b 上验证过（ipTM 0.19→0.87）；gsn 上已证伪，
若先验卡把本靶点的框架修复标 ✗，直接改走 pose/CDR2，不要重复。""",
    "cdr3": """本舰方向：**CDR3 重采样/逃逸轴**。对 CDR3（及邻近接触位点）做
ProteinMPNN 采样（`lab sample --positions <cdr3> --temperature 0.5-0.8`），
或在历史 near-miss 上做定点修复。目标：产生新的 CDR3 family，或把 14/15 的
near-miss 转过门。不要只做同 family 的单点抛光；连续 8 次无新 family 就换父代。""",
    "pose": """本舰方向：**姿态枚举轴**。用 `lab perturb` / `lab sample` / 导入
历史结构，寻找第二个 AF3 可重建的 binding mode；同序列换姿态不算独立解。
目标：找一个新 pose basin，并给出该 pose 下的序列。
如果历史已经证明"单一姿态簇"（先验卡写"唯一姿态"），先记录证伪，再转向
不同抗原构象或不同表位。""",
    "generator": """本舰方向：**生成器骨架轴**。只选 1–2 个生成器（BoltzGen /
RFantibody / IgGM / Germinal），不要全家桶；输出先用自带 metrics/廉价分诊
（esmfold2 / chai / designs.csv）排序，只把 top-K 送 `evaluation run`。
目标：获得与 seed 不同 scaffold 的独立候选；生成是假设，不是通过。""",
    "convert": """本舰方向：**近失转化轴**。从先验卡/历史 journal 找出 14/15 或
只差 1 条规则的候选，做定向化学修补（单点/双点、疏水/氢键/形状），
`lab sample --positions` + `design` + `evaluation run`。
目标：至少转化 1 个 14/15；转化不了就写清楚"为什么这条规则在这个姿态下不可满足"。
不要碰 seed 原点；不要重复已知失败的替换。""",
    "fin": """本舰角色：**finisher（补完者）**。先读同靶点其他 5 舰的
`lab peers {siblings}` 和 `lab audit {siblings} --history-root /data/fenyiliu/kangti/runs`；
只做两件事：
1) 收割别人留下的 near-miss（14/15、差 1 条、贴着阈值），做最小修补；
2) 如果所有近失都不可转化，写"证伪报告"（哪条规则在哪个姿态下不可满足）。
不做新的大范围生成；目标是转化率，不是评估量。""",
}
TARGET_NOTES = {
    "cfl1": "T1；V2 6 pass / V4 1 pass（0.56 厚）；先验卡已厚。避免只抛光同一 CDR3。",
    "cep164-ntd": "T1；V4 35 pass 但 eff_ind 1.83，锚定 ipSAE 0.3153；最大风险是同质化。"
                  "本舰必须优先新 family/新 scaffold，不做第 36 个近邻。",
    "dcx": "T1；finisher 已转化 2 个厚 pass；5 个 pass 都是同一 CDR3 家族的框架补丁。"
           "本舰优先新 paratope/新 pose；框架补丁只作为对照。",
    "gsn": "T2；只有一个 AF3 支持的 pose，ipSAE 0.45–0.42 是真实墙；"
           "iphob 26.67 曾是唯一 fail。框架局部修补已证伪；优先新 pose/CDR2 构象。",
    "isg15": "T2；seed 可过（ipTM 0.83），但姿态由极性网络维持；局部疏水编辑会毁姿态。"
             "优先新 pose/新表位，或 binder MSA 协议的对照。",
    "klrk1": "T3；119 评估 0 pass，ipSAE 墙；高努力低产出，先做 1 轮诊断再决定是否继续。",
    "hla-e": "T4 最佳信号；best ipTM 0.77，差 2 条 Stage-I；优先 Stage-I 而非几何。",
    "cxcl13": "T4；best ipTM 0.69；注意 MOA/受体阻断表位，不要只追 ipTM。",
    "her2-d4-fragment": "T4；best ipTM 0.63，68 评估 0 pass；D4 片段，难度高，先诊断。",
    "bcma": "T4；AF3 盲种子（ipTM 0.12），锚定层无效；优先 binder MSA 模式或"
            "RFantibody/BoltzGen 的新 scaffold，不要重复 seed 原点。",
}
HISTORY = [
    "docs/reports/v4-field-comparison-20261026.md",
    "docs/reports/lab-batch50-report-20261025.md",
    "docs/reports/target-selection-and-reward-20261025.md",
    "docs/reports/reward-v4-calibration-20261025.md",
]
DISCIPLINE = """## 纪律（与全局 prompt 一致，不重复展开）

- 先读先验卡；seed 原点评估先做；不要重复先验卡已标 ✗ 的路线。
- `pass` 数不是目标：有效独立数、唯一 CDR3、厚度才是。
- 生成器输出先廉价分诊，只把 top-K 送 `evaluation run`；同序列姿态变体不算独立解。
- 工具自己管 GPU 租约；不要设 `CUDA_VISIBLE_DEVICES`。
- 2h 看门狗；科学信息枯竭即停，负结果照实写。
- 收尾：`lab audit --history-root /data/fenyiliu/kangti/runs`，三指标写进 conclusion。
"""


def task_text(target: str, role: str, wave: str) -> str:
    siblings = " ".join(f"--also ../{wave}-fleet-{target}-{sibling}"
                        for sibling in ROLES if sibling != "fin")
    direction = ROLE_TEXT[role].replace("{siblings}", siblings)
    return f"""# 10 靶点舰队 · {target} · {role}（{wave}）

## 靶点地形

{TARGET_NOTES[target]}

## 本舰方向

{direction}

{DISCIPLINE}
"""


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wave", default=datetime.now(timezone.utc).strftime("%Y%m%d"))
    parser.add_argument("--targets", default=",".join(DEFAULT_TARGETS))
    parser.add_argument("--roles", default=",".join(ROLES))
    parser.add_argument("--timeout-seconds", type=int, default=7200)
    parser.add_argument("--start-at", help="skip targets before this one")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    targets = [item.strip() for item in args.targets.split(",") if item.strip()]
    roles = [item.strip() for item in args.roles.split(",") if item.strip()]
    if args.start_at:
        targets = targets[targets.index(args.start_at):]
    sheets = ROOT / "docs" / "prompts" / "tasks" / f"fleet-{args.wave}"
    logs = ROOT / "runs" / "archive" / "studies" / "fleet-logs"
    sheets.mkdir(parents=True, exist_ok=True)
    logs.mkdir(parents=True, exist_ok=True)
    log_path = logs / f"fleet-{args.wave}.log"

    def log(message):
        line = f"{datetime.now(timezone.utc).isoformat(timespec='seconds')} {message}"
        print(line, flush=True)
        with log_path.open("a", encoding="utf-8") as handle:
            handle.write(line + "\n")

    log(f"fleet start wave={args.wave} targets={targets} roles={roles} dry_run={args.dry_run}")
    for target in targets:
        site = f"{target}-vhh-exploration"
        processes = []
        for role in roles:
            task_path = sheets / f"{target}-{role}.md"
            task_path.write_text(task_text(target, role, args.wave), encoding="utf-8")
            root = ROOT / "runs" / f"{args.wave}-fleet-{target}-{role}"
            command = [sys.executable, "-m", "lab.launch",
                       "--root", str(root), "--target", target, "--site", site,
                       "--task", str(task_path), "--harness", "dsh",
                       "--timeout-seconds", str(args.timeout_seconds)]
            for item in HISTORY:
                command += ["--history", item]
            if args.dry_run:
                command += ["--dry-run"]
            log(f"launch {target}/{role} -> {root.name}")
            if args.dry_run:
                subprocess.run(command, cwd=ROOT, check=True,
                               env=dict(os.environ, PYTHONPATH=str(ROOT / "src")))
            else:
                log_file = logs / f"{args.wave}-{target}-{role}.out"
                processes.append(subprocess.Popen(
                    command, cwd=ROOT, env=dict(os.environ, PYTHONPATH=str(ROOT / "src")),
                    stdout=log_file.open("w"), stderr=subprocess.STDOUT))
        if args.dry_run:
            log(f"dry-run complete for {target}")
            continue
        started = time.monotonic()
        for process in processes:
            process.wait()
        elapsed = round(time.monotonic() - started, 1)
        log(f"target {target} finished in {elapsed}s "
            f"({sum(p.returncode == 0 for p in processes)}/{len(processes)} clean)")
    log("fleet finished")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
