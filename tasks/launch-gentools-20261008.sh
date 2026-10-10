#!/bin/bash
# 生成式工具批次 v2：6 抗原，串行 + 失败退避重试
# 原因：v1 全部因 Codex 账号并发上限（Concurrency limit exceeded）秒挂；
# 瓶颈是账号 API 并发而非 GPU，故串行执行，失败时退避重试。
set -u
cd /data/fenyiliu/kangti

TASK=/data/fenyiliu/kangti/tasks/generative-tools-20261008.md
LOGDIR=tasks/launch-gentools-20261008-logs
mkdir -p "$LOGDIR"

TARGETS=(ctla4 fxn tigit arc-nl cep164-ntd cfl1)
MAX_ATTEMPTS=8
BACKOFF_SECONDS=900   # 15 分钟

for t in "${TARGETS[@]}"; do
  ok=0
  for attempt in $(seq 1 $MAX_ATTEMPTS); do
    echo "[$(date -Is)] launch $t attempt=$attempt" >> "$LOGDIR/queue.log"
    out=$(python src/run.py --target "$t" --site "$t-vhh-exploration" \
      --workers 4 --gpus 0,1,2,3,4,5,6,7 \
      --label gentools --task "$TASK" 2>&1)
    echo "$out" > "$LOGDIR/$t.attempt$attempt.log"
    # run.py 最后一行输出 run 状态 JSON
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
