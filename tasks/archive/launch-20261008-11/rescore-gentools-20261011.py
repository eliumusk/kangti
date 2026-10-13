#!/usr/bin/env python3
"""离线补评 2026-10-10 gentools-env 批次中已生成但未完成 reward 的候选。

候选取自各 run 被容器回收打断的 reward 调用的 request.json（已通过校验的版本），
跳过已有完成版 reward-report.json 的候选，按 12 条/批重跑（实测 ~127s/条，
工具超时 3600s，留足余量）。输出写在各 run 的 workers/rescore-20261011/ 下，
日志和汇总在 tasks/rescore-20261011-logs/。纯 GPU，无需 API。
"""
import concurrent.futures as cf
import glob
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path("/data/fenyiliu/kangti")
LOGDIR = ROOT / "tasks/rescore-20261011-logs"
BATCH = 12
PARALLEL = 4
CALL_TIMEOUT = 4200  # > 工具自身 3600s

JOBS = [
    ("20261010-tigit-vhh-gentools-env-001", "workers/bindcraft/rewards/bc-018/request.json", "bc018"),
    ("20261010-tigit-vhh-gentools-env-001", "workers/boltzgen/rewards/all20b/request.json", "boltzgen20"),
    ("20261010-tigit-vhh-gentools-env-001", "workers/boltzgen/rewards/inverse_all/request.json", "boltzgen-if22"),
    ("20261010-arc-nl-vhh-gentools-env-001", "workers/boltzgen/reward02/request.json", "boltzgen20"),
    ("20261010-cep164-ntd-vhh-gentools-env-001", "workers/bindcraft2/reward-complete-02/request.json", "bc2-traj26"),
    ("20261010-cep164-ntd-vhh-gentools-env-001", "workers/bindcraft2/reward-refolds-03/request.json", "bc2-refolds25"),
    ("20261010-cep164-ntd-vhh-gentools-env-001", "workers/boltzgen/reward-02/request.json", "boltzgen-if20"),
]


def scored_ids(run_dir):
    done = set()
    for report in glob.glob(str(run_dir / "workers/**/reward-report.json"), recursive=True):
        request = Path(report).parent / "request.json"
        if request.exists():
            try:
                done.update(c["id"] for c in json.load(open(request))["candidates"])
            except Exception:
                pass
    return done


def one_call(run, rel_candidates, output, log):
    argv = ["python3", "src/tools.py", "--context", f"runs/{run}/context.json",
            "reward", "--candidates", rel_candidates, "--output", output]
    try:
        proc = subprocess.run(argv, cwd=ROOT, capture_output=True, text=True, timeout=CALL_TIMEOUT)
        log.write_text(proc.stdout[-8000:] + "\n\n--- STDERR ---\n" + proc.stderr[-8000:])
        tail = proc.stdout.strip().splitlines()[-1] if proc.stdout.strip() else "{}"
        return {"run": run, "output": output, "returncode": proc.returncode,
                "record": json.loads(tail) if tail.startswith("{") else {"raw": tail[:200]}}
    except subprocess.TimeoutExpired:
        log.write_text(f"TIMEOUT after {CALL_TIMEOUT}s\n")
        return {"run": run, "output": output, "returncode": -1, "record": {"status": "host_timeout"}}


def main():
    LOGDIR.mkdir(parents=True, exist_ok=True)
    calls = []
    for run, request_rel, label in JOBS:
        run_dir = ROOT / "runs" / run
        request = json.load(open(run_dir / request_rel))
        candidates = request["candidates"]
        skip = scored_ids(run_dir)
        todo = []
        for c in candidates:
            if c["id"] in skip:
                print(f"[skip already scored] {run} {c['id']}")
                continue
            if not (run_dir / c["structure_file"]).is_file():
                print(f"[MISSING STRUCTURE] {run} {c['id']}: {c['structure_file']}")
                continue
            todo.append(c)
        if not todo:
            print(f"[nothing to do] {run} {label}")
            continue
        inputs = Path("workers/rescore-20261011/inputs")
        (run_dir / inputs).mkdir(parents=True, exist_ok=True)
        for i in range(0, len(todo), BATCH):
            chunk = todo[i:i + BATCH]
            name = f"{label}-{i // BATCH + 1:02d}"
            rel_in = f"{inputs}/{name}.json"
            (run_dir / rel_in).write_text(json.dumps(chunk, ensure_ascii=False, indent=1))
            calls.append((run, rel_in, f"workers/rescore-20261011/{name}", LOGDIR / f"{run}-{name}.log"))
    print(f"total calls: {len(calls)}")
    results = []
    with cf.ThreadPoolExecutor(max_workers=PARALLEL) as pool:
        futures = {pool.submit(one_call, *c): c for c in calls}
        for fut in cf.as_completed(futures):
            res = fut.result()
            results.append(res)
            rec = res["record"]
            print(f"[done] {res['run']}/{res['output']} rc={res['returncode']} status={rec.get('status')}", flush=True)
    (LOGDIR / "rescore-results.json").write_text(json.dumps(results, ensure_ascii=False, indent=1))
    ok = sum(1 for r in results if r["record"].get("status") == "completed")
    print(f"completed {ok}/{len(results)}; logs in {LOGDIR}")


if __name__ == "__main__":
    sys.exit(main())
