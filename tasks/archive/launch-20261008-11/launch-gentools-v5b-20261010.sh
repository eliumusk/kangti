#!/bin/bash
# 生成式工具批次 v5b：串行版。dawnfm 端点限流（429），并发 2 会顶爆，改为单并发 + 等待空场。
# 剩余抗原：fxn tigit arc-nl cep164-ntd cfl1。workers 4→2：dawnfm 端点限流，4 worker 并发请求率顶爆 429。
set -u
cd /data/fenyiliu/kangti

TASK=/data/fenyiliu/kangti/tasks/generative-tools-env-20261010.md
LOGDIR=tasks/launch-gentools-v5-logs
mkdir -p "$LOGDIR"

TARGETS=(fxn tigit arc-nl cep164-ntd cfl1)
MAX_ATTEMPTS=8
BACKOFF_SECONDS=600

launch() {
  local t=$1 attempt status out
  for attempt in $(seq 1 $MAX_ATTEMPTS); do
    # 等场子空了再进（包括 v5 留下的孤儿 run）
    while pgrep -f 'src/run.py' > /dev/null; do sleep 60; done
    echo "[$(date -Is)] launch $t attempt=$attempt" >> "$LOGDIR/queue.log"
    out=$(python src/run.py --target "$t" --site "$t-vhh-exploration" \
      --backend codex --workers 2 --gpus 0,1,2,3,4,5,6,7 \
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

for t in "${TARGETS[@]}"; do
  launch "$t"
done
echo "[$(date -Is)] all done" >> "$LOGDIR/queue.log"
