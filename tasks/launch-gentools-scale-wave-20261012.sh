#!/bin/bash
# 扩量批全并行 wave（2026-10-12，GLM-5.3 高并发）：arc-nl ctla4 fxn pdl1 rfk idi2。
# 每个抗原独立 run（workers=2），失败退避重试；tigit/pmk 由孤儿化的在跑 run 覆盖。
set -u
cd /data/fenyiliu/kangti
TASK=/data/fenyiliu/kangti/tasks/generative-tools-scale-20261012.md
LOGDIR=tasks/launch-gentools-scale-wave-logs
mkdir -p "$LOGDIR"

launch() {
  local t=$1 attempt status out
  for attempt in $(seq 1 6); do
    echo "[$(date -Is)] launch $t attempt=$attempt" >> "$LOGDIR/queue.log"
    out=$(python src/run.py --target "$t" --site "$t-vhh-exploration" \
      --backend codex --workers 2 --gpus 0,1,2,3,4,5,6,7 \
      --label gentools-scale --task "$TASK" 2>&1)
    echo "$out" > "$LOGDIR/$t.attempt$attempt.log"
    status=$(echo "$out" | tail -1 | python -c "import sys,json; print(json.load(sys.stdin).get('status','?'))" 2>/dev/null || echo "?")
    echo "[$(date -Is)] done $t attempt=$attempt status=$status" >> "$LOGDIR/queue.log"
    if [ "$status" = "completed" ] || [ "$status" = "incomplete" ]; then return 0; fi
    sleep 600
  done
  echo "[$(date -Is)] GIVEUP $t" >> "$LOGDIR/queue.log"
}

for t in arc-nl ctla4 fxn pdl1 rfk idi2; do launch "$t" & done
wait
echo "[$(date -Is)] all done" >> "$LOGDIR/queue.log"
