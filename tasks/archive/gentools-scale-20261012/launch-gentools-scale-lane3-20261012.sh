#!/bin/bash
# 扩量批 lane 3（2026-10-12）：pdl1 重跑（lane2 的 pdl1 提前 incomplete 终止）。
set -u
cd /data/fenyiliu/kangti
TASK=/data/fenyiliu/kangti/tasks/generative-tools-scale-20261012.md
LOGDIR=tasks/launch-gentools-scale-lane3-logs
mkdir -p "$LOGDIR"
for attempt in 1 2 3 4 5 6; do
  echo "[$(date -Is)] launch pdl1 attempt=$attempt" >> "$LOGDIR/queue.log"
  out=$(python src/run.py --target pdl1 --site pdl1-vhh-exploration \
    --backend codex --workers 1 --gpus 0,1,2,3,4,5,6,7 \
    --label gentools-scale --task "$TASK" 2>&1)
  echo "$out" > "$LOGDIR/pdl1.attempt$attempt.log"
  status=$(echo "$out" | tail -1 | python -c "import sys,json; print(json.load(sys.stdin).get('status','?'))" 2>/dev/null || echo "?")
  echo "[$(date -Is)] done pdl1 attempt=$attempt status=$status" >> "$LOGDIR/queue.log"
  [ "$status" = "completed" ] && break
  sleep 600
done
echo "[$(date -Is)] all done" >> "$LOGDIR/queue.log"
