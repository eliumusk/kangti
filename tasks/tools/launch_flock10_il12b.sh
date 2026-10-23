#!/bin/bash
# Launch the 10-agent flock arm (B) for the il12b comparison experiment.
set -euo pipefail
cd /data/fenyiliu/kangti

TIMEOUT=7200
for a in a1 a2 a3 a4 a5 a6 a7 a8 a9 a10; do
  root="runs/20261024-il12b-flock-${a}"
  if [ -e "$root" ]; then echo "root exists, refusing: $root" >&2; exit 2; fi
done

for a in a1 a2 a3 a4 a5 a6 a7 a8 a9 a10; do
  root="runs/20261024-il12b-flock-${a}"
  sheet="tasks/sheets/il12b-flock-${a}-20261023.md"
  PYTHONPATH=src python3 -m lab.launch \
    --root "$root" \
    --target il12b --site il12b-vhh-exploration \
    --task "$sheet" \
    --history tasks/reports/lab-overnight-flat-cli-20261023.md \
    --history tasks/reports/lab-combo-flock-20261023.md \
    --timeout-seconds $TIMEOUT > "/tmp/il12b-flock-${a}.log" 2>&1 &
  echo "launched $a (pid $!)"
done
wait
echo "all il12b flock agents finished"
