#!/bin/bash
# 论文抗原批（2026-10-12）：pmvk、rfk、idi2（BoltzGen 论文实验验证抗原，targets/ 已构建）。
# workers=1 控制请求率；429 退避重试。
set -u
cd /data/fenyiliu/kangti
TASK=/data/fenyiliu/kangti/tasks/generative-tools-scale-20261012.md
LOGDIR=tasks/launch-gentools-scale-paper-logs
mkdir -p "$LOGDIR"
for t in pmvk rfk idi2; do
  ok=0
  for attempt in $(seq 1 6); do
    echo "[$(date -Is)] launch $t attempt=$attempt" >> "$LOGDIR/queue.log"
    out=$(python src/run.py --target "$t" --site "$t-vhh-exploration" \
      --backend codex --workers 1 --gpus 0,1,2,3,4,5,6,7 \
      --label gentools-scale --task "$TASK" 2>&1)
    echo "$out" > "$LOGDIR/$t.attempt$attempt.log"
    status=$(echo "$out" | tail -1 | python -c "import sys,json; print(json.load(sys.stdin).get('status','?'))" 2>/dev/null || echo "?")
    echo "[$(date -Is)] done $t attempt=$attempt status=$status" >> "$LOGDIR/queue.log"
    if [ "$status" = "completed" ] || [ "$status" = "incomplete" ]; then ok=1; break; fi
    sleep 600
  done
  [ "$ok" = "0" ] && echo "[$(date -Is)] GIVEUP $t" >> "$LOGDIR/queue.log"
done
echo "[$(date -Is)] all done" >> "$LOGDIR/queue.log"
