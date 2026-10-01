# Experience and workspace entry points

`TaskExecutor` still owns task completion and calls `remember()` after evidence collection. The task status and all tool/Reward/Codex files remain in the attempt workspace. `remember()` records a deterministic experience ID, target and Reward hashes, status and evaluation counters, the workspace path, method bundle pointer, report/trajectory pointers, and hashes for the preserved evidence files under `shared/experience/<id>.json`.

`retrieve()` verifies those hashes and returns a compact path index. Legacy records remain readable, but copied `inner_calls`, candidate checks, and note text are removed from the planner/worker view. A round writes `retrieved-experiences.json`; the planner receives its path together with the previous round's `summary.json` path, the run config/reward paths, and its own workspace. A worker receives the same kind of entry in its prompt and `task.json`; the detailed status, method, report, hypotheses, and native trajectory are read from the referenced workspace on demand.

The Docker adapter mounts only the current writable workspace plus the explicit target files, run indexes, assigned parent workspace/method bundle, and selected experience workspaces/method bundles. It never mounts the project root or the whole `runs/` tree. The replay path continues to receive the full host-built context, so candidate generation, Reward execution, and independent scoring retain their existing inputs.

Every finished run now has `index.md` and `run-index.json` at its root. The index identifies round/planner/attempt semantics and links to host-generated `stdin.txt`, native trajectory manifests, preserved raw rollout directories, task workspaces, pipeline bundles, Reward reports, and cross-run experience indexes. It is regenerated deterministically by the existing report path and does not move or copy raw evidence.

Migration is read-only: existing experience JSON and run directories are not rewritten. New runs use the compact schema; old records are validated and projected into the same compact retrieval view. The server release and observed campaigns are unchanged until a separate review and publish step.
