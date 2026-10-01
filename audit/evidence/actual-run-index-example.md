# Actual run path-index example (read-only observation)

Observed on `gpu_node5` on 2026-10-01; no remote files were written. The current release predates `run-index.md`, so this is the shallow index the new code will generate at the same run root while retaining these original paths:

```text
run: /data/fenyiliu/kangti/runs/il3-overnight-vhh-20260930-2026-09-30T130011.512480-0000
state: state.json                         status=completed, completed_rounds=2
report: report.md                         independent rates 0.0% for four tasks
planner session: round-000/planner/attempt-01/work
planner audit: round-000/planner/attempt-01/control/{stdin.txt,process.json,codex-sessions/,trajectory-manifest.json}
planner plan: round-000/plan.json
worker workspace: round-000/tasks/il3-r0-conformation/attempt-01/work
worker workspace: round-000/tasks/il3-r0-sequence/attempt-01/work
worker workspace: round-001/tasks/il3-r1-backbone-interface/attempt-01/work
worker workspace: round-001/tasks/il3-r1-folded-sequence/attempt-01/work
candidate/evaluation: round-*/tasks/*/attempt-01/{pipeline-execution/work/candidates.json,evaluation/candidates.json}
reward report: round-*/tasks/*/attempt-01/evaluation/reward-report.json
native trajectory: round-*/tasks/*/attempt-01/control/trajectory-manifest.json
retrieved experience: round-*/retrieved-experiences.json
```

The generated `index.md` links these paths; it does not copy rollout, tool output, or research notes. The same shape applies to the IL20 and PD-L1 roots recorded in `cohort.json`.
