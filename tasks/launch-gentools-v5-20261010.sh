#!/bin/bash
# 生成式工具批次 v5：固化环境版。BindCraft2/BoltzGen 环境构建完成后使用。
# 与 v4 的差别仅在于任务文件指向 tasks/generative-tools-env-20261010.md（使用 assets/ 固化环境）。
set -u
cd /data/fenyiliu/kangti

TASK=/data/fenyiliu/kangti/tasks/generative-tools-env-20261010.md
LOGDIR=tasks/launch-gentools-v5-logs
mkdir -p "$LOGDIR"

TARGETS=(ctla4 fxn tigit arc-nl cep164-ntd cfl1)
MAX_ATTEMPTS=6
BACKOFF_SECONDS=600

launch() {
  local t=$1 attempt status out
  for attempt in $(seq 1 $MAX_ATTEMPTS); do
    echo "[$(date -Is)] launch $t attempt=$attempt" >> "$LOGDIR/queue.log"
    out=$(python src/run.py --target "$t" --site "$t-vhh-exploration" \
      --backend codex --workers 4 --gpus 0,1,2,3,4,5,6,7 \
      --label gentools-env --task "$TASK" 2>&1)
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

running=0
for t in "${TARGETS[@]}"; do
  launch "$t" &
  running=$((running+1))
  if [ "$running" -ge 2 ]; then
    wait -n
    running=$((running-1))
  fi
done
wait
echo "[$(date -Is)] all done" >> "$LOGDIR/queue.log"
