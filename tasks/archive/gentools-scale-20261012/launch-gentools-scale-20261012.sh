#!/bin/bash
# 生成式工具扩量批次（2026-10-12）：6 抗原 + pdl1（BoltzGen 论文基准抗原）。
# 串行单并发（dawnfm 限流），失败退避重试。任务书：tasks/generative-tools-scale-20261012.md
set -u
cd /data/fenyiliu/kangti

TASK=/data/fenyiliu/kangti/tasks/generative-tools-scale-20261012.md
LOGDIR=tasks/launch-gentools-scale-logs
mkdir -p "$LOGDIR"

TARGETS=(cep164-ntd cfl1 tigit arc-nl ctla4 fxn pdl1)
MAX_ATTEMPTS=6
BACKOFF_SECONDS=600

for t in "${TARGETS[@]}"; do
  ok=0
  for attempt in $(seq 1 $MAX_ATTEMPTS); do
    echo "[$(date -Is)] launch $t attempt=$attempt" >> "$LOGDIR/queue.log"
    out=$(python src/run.py --target "$t" --site "$t-vhh-exploration" \
      --backend codex --workers 2 --gpus 0,1,2,3,4,5,6,7 \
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
