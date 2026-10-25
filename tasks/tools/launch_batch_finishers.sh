#!/bin/bash
# Finisher campaigns for the three T2 near-miss targets from the 50-target batch.
# Waits for the batch screen to fully exit, then launches 3 finishers (DSH, 2h).
#   gsn   : interface_hydrophobicity 26.67 -> 45 (interface hydrophobicity rework)
#   isg15 : interface_hydrophobicity 26.09 -> 45 with surface 0.37/0.4 conflict
#   dcx   : surface_hydrophobicity 0.49 -> <=0.4 (opposite direction, reduction)
set -euo pipefail
cd /data/fenyiliu/kangti

echo "waiting for the 50-target batch script to exit..."
while pgrep -f "bash tasks/tools/launch_batch_screen.sh" > /dev/null; do sleep 60; done
while [ ! -f runs/20261025-batch-tpsab1/launch-latest.json ] || [ ! -f runs/20261025-batch-usp30/launch-latest.json ]; do
  sleep 60
done
echo "batch done at $(date '+%H:%M:%S'); launching 3 finishers"

pids=()
for t in gsn isg15 dcx; do
  root="runs/20261025-${t}-finisher-001"
  if [ -e "$root" ]; then echo "skip (exists): $root" >&2; continue; fi
  PYTHONPATH=src python3 -m lab.launch \
    --root "$root" \
    --target "$t" --site "${t}-vhh-exploration" \
    --task "tasks/sheets/${t}-finisher-20261025.md" \
    --history "runs/20261025-batch-${t}" \
    --harness dsh --timeout-seconds 7200 > "/tmp/${t}-finisher.log" 2>&1 &
  pids+=($!)
  echo "  launched $t finisher (pid $!)"
done
for pid in "${pids[@]}"; do wait "$pid" || true; done
echo "all finishers done at $(date '+%H:%M:%S')"
