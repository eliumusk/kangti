#!/usr/bin/env python3
"""RFantibody VHH 冒烟测试（kangti 项目）。

链路：RFdiffusion(抗体微调) 生成 VHH 骨架 -> ProteinMPNN 设计 CDR 序列 -> RF2 验证。
GPU 走 src/runtime.py 的 gpu_lease（flock assets/locks/gpu-N.lock），
租到卡后按项目约定把 CUDA_VISIBLE_DEVICES 设为该卡 UUID。

用法：python3 tasks/rfantibody-smoke/run_smoke.py [--skip-rf2]
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path("/data/fenyiliu/kangti")
sys.path.insert(0, str(ROOT / "src"))
from runtime import gpu_lease  # noqa: E402

TASK = ROOT / "tasks" / "rfantibody-smoke"
RESULTS = TASK / "results"
VENV_BIN = ROOT / "assets" / "envs" / "rfantibody" / "bin"
WEIGHTS = ROOT / "assets" / "models" / "rfantibody"
TARGET = TASK / "ctla4-target-A.pdb"          # 6RPJ A 链抗原（118 aa）
FRAMEWORK = ROOT / "assets" / "sources" / "rfantibody" / "scripts" / "examples" / "example_inputs" / "h-NbBCII10.pdb"
HOTSPOTS = "A45,A63,A81"                      # targets/ctla4/target.json hotspots
LOOPS = "H1:7,H2:6,H3:5-13"                   # 官方 nanobody 示例区间


def run_step(name, argv, env, logfile):
    print(f"[smoke] {name}: {' '.join(argv)}", flush=True)
    t0 = time.time()
    with open(logfile, "w") as log:
        proc = subprocess.run(argv, env=env, stdout=log, stderr=subprocess.STDOUT, cwd=str(TASK))
    dt = time.time() - t0
    print(f"[smoke] {name} exit={proc.returncode} in {dt:.0f}s -> {logfile}", flush=True)
    if proc.returncode != 0:
        tail = subprocess.run(["tail", "-40", str(logfile)], capture_output=True, text=True).stdout
        print(f"[smoke] {name} FAILED, log tail:\n{tail}", flush=True)
        sys.exit(1)
    return dt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--num-designs", type=int, default=2)
    ap.add_argument("--seqs-per-struct", type=int, default=2)
    ap.add_argument("--rf2-recycles", type=int, default=3)
    ap.add_argument("--skip-rf2", action="store_true")
    ap.add_argument("--lease-timeout", type=int, default=7200)
    args = ap.parse_args()

    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / "logs").mkdir(exist_ok=True)
    for f in ("1_rfdiffusion.qv", "2_proteinmpnn.qv", "3_rf2.qv"):
        p = RESULTS / f
        if p.exists():
            p.unlink()

    with gpu_lease(ROOT, list(range(8)), args.lease_timeout) as gpu:
        uuid = subprocess.check_output(
            ["nvidia-smi", f"--id={gpu}", "--query-gpu=uuid", "--format=csv,noheader"],
            text=True, timeout=10).strip()
        print(f"[smoke] leased GPU {gpu} ({uuid})", flush=True)

        env = dict(os.environ)
        env["PATH"] = f"{VENV_BIN}:{env['PATH']}"
        env["CUDA_VISIBLE_DEVICES"] = uuid
        env["RFANTIBODY_WEIGHTS"] = str(WEIGHTS)
        env["PYTHONDONTWRITEBYTECODE"] = "1"  # 源码树保持只读语义

        meta = {"gpu_index": gpu, "gpu_uuid": uuid, "target": str(TARGET),
                "framework": str(FRAMEWORK), "hotspots": HOTSPOTS, "loops": LOOPS,
                "num_designs": args.num_designs, "seqs_per_struct": args.seqs_per_struct,
                "rf2_recycles": args.rf2_recycles, "steps": {}}

        qv1 = RESULTS / "1_rfdiffusion.qv"
        meta["steps"]["rfdiffusion"] = run_step("rfdiffusion", [
            str(VENV_BIN / "rfdiffusion"),
            "-t", str(TARGET), "-f", str(FRAMEWORK),
            "-q", str(qv1),
            "-n", str(args.num_designs),
            "-l", LOOPS, "-h", HOTSPOTS,
            "--no-trajectory", "--deterministic",
            "-e", f"hydra.run.dir={RESULTS}/hydra/rfdiffusion",
        ], env, RESULTS / "logs" / "1_rfdiffusion.log")

        qv2 = RESULTS / "2_proteinmpnn.qv"
        meta["steps"]["proteinmpnn"] = run_step("proteinmpnn", [
            str(VENV_BIN / "proteinmpnn"),
            "-q", str(qv1), "--output-quiver", str(qv2),
            "-n", str(args.seqs_per_struct), "-t", "0.2",
            "-l", "H1,H2,H3",
        ], env, RESULTS / "logs" / "2_proteinmpnn.log")

        if not args.skip_rf2:
            qv3 = RESULTS / "3_rf2.qv"
            meta["steps"]["rf2"] = run_step("rf2", [
                str(VENV_BIN / "rf2"),
                "-q", str(qv2), "--output-quiver", str(qv3),
                "-r", str(args.rf2_recycles),
                "--hotspot-show-prop", "0.0",
                "-e", f"hydra.run.dir={RESULTS}/hydra/rf2",
            ], env, RESULTS / "logs" / "3_rf2.log")

        meta["status"] = "ok"
        (RESULTS / "smoke_meta.json").write_text(json.dumps(meta, indent=2))
        print("[smoke] ALL STEPS PASSED", flush=True)


if __name__ == "__main__":
    main()
