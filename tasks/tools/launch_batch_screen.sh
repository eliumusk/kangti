#!/bin/bash
# Batch screening: 50 targets × 45 min, 10 concurrent waves, DSH harness.
# Usage: bash tasks/tools/launch_batch_screen.sh [targets.txt]
set -euo pipefail
cd /data/fenyiliu/kangti

CONCURRENT=8
TIMEOUT=7200  # 2 h — one full design loop (45 min cannot fit generation + evaluation)
SHEET="tasks/sheets/batch-screen-20261024.md"
HARNESS="dsh"

TARGETS_FILE="${1:-/tmp/batch-targets.txt}"
if [ ! -f "$TARGETS_FILE" ]; then
  echo "targets file missing: $TARGETS_FILE" >&2; exit 1
fi
mapfile -t TARGETS < <(tr -s "[:space:]" "\n" < "$TARGETS_FILE" | grep -v "^$")

echo "batch: ${#TARGETS[@]} targets, $CONCURRENT concurrent, ${TIMEOUT}s timeout, harness=$HARNESS"
echo "started at $(date '+%H:%M:%S')"

# Launch in waves of CONCURRENT
for ((i=0; i<${#TARGETS[@]}; i+=CONCURRENT)); do
  wave_targets=("${TARGETS[@]:i:CONCURRENT}")
  wave_num=$((i/CONCURRENT + 1))
  total_waves=$(( (${#TARGETS[@]} + CONCURRENT - 1) / CONCURRENT ))
  echo "--- wave $wave_num/$total_waves ($(date '+%H:%M:%S')): ${wave_targets[*]}"

  pids=()
  for target in "${wave_targets[@]}"; do
    root="runs/20261025-batch-${target}"
    if [ -e "$root" ]; then
      echo "skip (exists): $root"
      continue
    fi
    PYTHONPATH=src python3 -m lab.launch \
      --root "$root" \
      --target "$target" --site "${target}-vhh-exploration" \
      --task "$SHEET" \
      --harness "$HARNESS" \
      --timeout-seconds "$TIMEOUT" > "/tmp/batch-${target}.log" 2>&1 &
    pids+=($!)
    echo "  launched $target (pid $!)"
  done

  # Wait for all in this wave
  for pid in "${pids[@]}"; do
    wait "$pid" || true
  done
  echo "--- wave $wave_num done at $(date '+%H:%M:%S')"
done

echo "=== batch complete at $(date '+%H:%M:%S') ==="

# Aggregate results
echo ""
echo "=== RESULTS ==="
python3 - <<'PYEOF'
import json, sys
from pathlib import Path
sys.path.insert(0, "src")

targets_file = sys.argv[1] if len(sys.argv) > 1 else "/tmp/batch-targets.txt"
targets = [line.strip() for line in open(targets_file) if line.strip()]
print(f"{'target':<16} {'eval':>4} {'pass':>4} {'rate':>6} {'fresh':>5} {'eff':>5} {'uniq':>4} {'1shot':>5} {'stg1':>5}")
total_eval = total_pass = total_fresh = 0
for target in targets:
    root = Path(f"runs/20261025-batch-{target}")
    if not (root / "journal.jsonl").is_file():
        print(f"{target:<16}    -    -     -     -     -     -     -     -")
        continue
    ev = passes = 0
    for line in open(root / "journal.jsonl"):
        e = json.loads(line)
        if e["type"] == "evaluation_completed":
            ev += 1
            if e["data"].get("verdict") == "pass":
                passes += 1
    total_eval += ev; total_pass += passes
    rate = f"{passes/ev*100:.0f}%" if ev else "—"
    print(f"{target:<16} {ev:>4} {passes:>4} {rate:>6}")
print(f"{'TOTAL':<16} {total_eval:>4} {total_pass:>4}")
PYEOF
"$TARGETS_FILE"
