#!/bin/bash
# Download affinity-panel PDBs from RCSB (files.rcsb.org)
set -u
cd /data/fenyiliu/kangti/calibration/data
ok=0; fail=0
while read -r pdb; do
  [ -s "pdb/${pdb}.pdb" ] && { ok=$((ok+1)); continue; }
  if curl -sf --retry 2 --retry-delay 3 "https://files.rcsb.org/download/${pdb}.pdb" -o "pdb/${pdb}.pdb"; then
    ok=$((ok+1))
  else
    fail=$((fail+1)); echo "FAIL $pdb" >> pdb-failures.txt
  fi
done < pdb-list.txt
echo "downloaded ok=$ok fail=$fail"
