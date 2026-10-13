#!/bin/bash
# 扩量批 lane 2（2026-10-12）：pdl1、fxn 两个抗原，workers=1 控制 API 请求率（与 lane 1 并行试探 dawnfm 上限）。
# 若 lane 1 后续也排到 fxn/pdl1，由人工/主会话停掉 lane 1 的对应部分，避免重复。
set -u
cd /data/fenyiliu/kangti

TASK=/data/fenyiliu/kangti/tasks/generative-tools-scale-20261012.md
LOGDIR=tasks/launch-gentools-scale-lane2-logs
mkdir -p "$LOGDIR"

TARGETS=(pdl1 fxn)
MAX_ATTEMPTS=6
BACKOFF_SECONDS=600

for t in "${TARGETS[@]}"; do
  ok=0
  for attempt in $(seq 1 $MAX_ATTEMPTS); do
    echo "[$(date -Is)] launch $t attempt=$attempt" >> "$LOGDIR/queue.log"
    out=$(python src/run.py --target "$t" --site "$t-vhh-exploration" \
      --backend codex --workers 1 --gpus 0,1,2,3,4,5,6,7 \
      --label gentools-scale --task "$TASK" 2>&1)
    echo "$out" > "$LOGDIR/$t.attempt$attempt.log"
    status=$(echo "$out" | tail -1 | python -c "import sys,json; print(json.load(sys.stdin).get('status','?'))" 2>/dev/null || echo "?")
    echo "[$(date -Is)] done $t attempt=$attempt status=$status" >> "$LOGDIR/queue.log"
    if [ "$status" = "completed" ] || [ "$status" = "incomplete" ]; then
      ok=1
      break
    fi
    sleep $BACKOFF_SECONDS
  done
  [ "$ok" = "0" ] && echo "[$(date -Is)] GIVEUP $t after $MAX_ATTEMPTS attempts" >> "$LOGDIR/queue.log"
done
echo "[$(date -Is)] all done" >> "$LOGDIR/queue.log"
