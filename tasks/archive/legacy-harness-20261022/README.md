# Legacy harness archive (2026-10-22)

This directory is a **read-only snapshot** of the harness generations that preceded the
current agent-native lab. Nothing here is imported by the running code, included in the test
path, or expected to run again. Paths inside the archived scripts are historical and may be
invalid.

## Archived here

| Path | Contents |
|---|---|
| `code/src/` | Old `run.py` / `fleet.py` launcher, sub-agent runtime, `env/` adapter, `loop/` search driver, generator wrapper, recording and SFT export |
| `code/src/tests/` | Tests that imported the archived modules |
| `prompts/` | Old `main.md` / `worker.md` multi-agent prompts |
| `docs/harness.md` | Two-generation driver design history |
| `reports/` | `loop-v1`, `loop-v1r2` and the first lab `arc-nl` result snapshots |
| `sheets/` | Task sheets for the archived loop/lab runs |
| `tools/` | Old reward audit, expert-review, attribution, short-circuit and nightly scripts |
| `batches/` | Finished `sft-wave1` fleet batches |
| `outputs/` | Generated expert-review packs, the SFT site table and RSI wave-1 state from the old launcher |
| `dataset/sft-20261016/` | The 188-sample SFT dataset and its drop manifest built from the old fleet sessions |
| `logs/` | Loop driver logs |

The corresponding run directories are **not** copied here. They remain unchanged under
`runs/archive/20261022-pre-lab/` so large artifacts are not duplicated.

## Current replacement

- Architecture: `docs/agent-lab.md`
- Diagram: `docs/agent-pipeline.drawio` and `docs/agent-pipeline.svg`
- Launcher: `src/lab/launch.py`
- Agent interface and facts: `src/lab/`
- Prompt: `prompts/lab.md`
- Current result: `tasks/reports/lab-five-targets-20261022.md`

Do not add compatibility shims or import archives from current code. If an old mechanism is
needed again, copy the minimum idea into a current module with tests rather than reviving the
old execution path.
