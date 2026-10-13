#!/bin/bash
# 生成式工具批次 claude 版：Opus 5.5 后端，与 codex 队列同抗原便于对比。
# 串行单并发：claude 通道限流情况未知，先保守。不与 codex 队列互斥（API 池独立，GPU 走 lease）。
set -u
cd /data/fenyiliu/kangti

TASK=/data/fenyiliu/kangti/tasks/generative-tools-env-20261010.md
LOGDIR=tasks/launch-gentools-claude-logs
mkdir -p "$LOGDIR"

TARGETS=(ctla4 fxn tigit arc-nl cep164-ntd)
MAX_ATTEMPTS=6
BACKOFF_SECONDS=600

launch() {
  local t=$1 attempt status out
  for attempt in $(seq 1 $MAX_ATTEMPTS); do
    echo "[$(date -Is)] launch $t attempt=$attempt" >> "$LOGDIR/queue.log"
    out=$(python src/run.py --target "$t" --site "$t-vhh-exploration" \
      --backend claude --workers 2 --gpus 0,1,2,3,4,5,6,7 \
      --label gentools-claude --task "$TASK" 2>&1)
    echo "$out" > "$LOGDIR/$t.attempt$attempt.log"
    status=$(echo "$out" | tail -1 | python -c "import sys,json; print(json.load(sys.stdin).get('status','?'))" 2>/dev/null || echo "?")
    echo "[$(date -Is)] done $t attempt=$attempt status=$status" >> "$LOGDIR/queue.log"
    if [ "$status" = "completed" ] || [ "$status" = "incomplete" ]; then
      return 0
    fi
    sleep $BACKOFF_SECONDS
  done
  echo "[$(date -Is)] GIVEUP $t after $MAX_ATTEMPTS attempts" >> "$LOGDIR/queue.log"
}

for t in "${TARGETS[@]}"; do
  launch "$t"
done
echo "[$(date -Is)] all done" >> "$LOGDIR/queue.log"
