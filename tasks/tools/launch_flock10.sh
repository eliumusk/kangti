#!/bin/bash
# Launch the 10-agent flock arm (B) for the vegfa comparison experiment.
# Usage: bash tasks/tools/launch_flock10.sh
set -euo pipefail
cd /data/fenyiliu/kangti

TIMEOUT=7200
for a in a1 a2 a3 a4 a5 a6 a7 a8 a9 a10; do
  root="runs/20261023-vegfa-flock-${a}"
  if [ -e "$root" ]; then echo "root exists, refusing: $root" >&2; exit 2; fi
done

for a in a1 a2 a3 a4 a5 a6 a7 a8 a9 a10; do
  root="runs/20261023-vegfa-flock-${a}"
  sheet="tasks/sheets/vegfa-flock-${a}-20261023.md"
  PYTHONPATH=src python3 -m lab.launch \
    --root "$root" \
    --target vegfa --site vegfa-vhh-exploration \
    --task "$sheet" \
    --history tasks/reports/lab-overnight-flat-cli-20261023.md \
    --history tasks/reports/lab-combo-flock-20261023.md \
    --timeout-seconds $TIMEOUT > "/tmp/flock10-${a}.log" 2>&1 &
  echo "launched $a (pid $!)"
done
wait
echo "all flock agents finished"
