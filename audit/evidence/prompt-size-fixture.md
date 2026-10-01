# Fixture prompt-size measurement

Measured with a synthetic exploration fixture and a deliberately inflated historical experience record (100 inner-call rows, 100 candidate-feedback rows, and 100,000 characters of research-note text). No Codex was called; planner and worker were fake callbacks.

| Input | Baseline `1eec01f` | Workspace-index change | Reduction |
|---|---:|---:|---:|
| Planner startup prompt | 175,149 bytes | 2,480 bytes | 98.6% |
| Worker startup prompt | 2,349 bytes (fixture has no prior history) | 2,142 bytes | 8.8% |

The worker prompt becomes substantially smaller on subsequent rounds because `task.json` now carries only `previous_round_index` and `experience_index`; the detailed rows stay in the referenced run/workspace. The baseline and changed runs used the same fixture and fake agent behavior.
