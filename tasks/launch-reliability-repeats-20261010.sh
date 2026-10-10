#!/bin/bash
# reliability-study 第二轮重复补跑：7 项，2 并发 + 失败退避重试
# 背景见 runs/20261008-reliability-study/repeats-20261010.md
set -u
cd /data/fenyiliu/kangti

STUDY=/data/fenyiliu/kangti/runs/20261008-reliability-study
LOGDIR=tasks/launch-reliability-repeats-logs
mkdir -p "$LOGDIR"

MAX_ATTEMPTS=6
BACKOFF_SECONDS=600

launch() {
  local target=$1 arm=$2 attempt status out name
  for attempt in $(seq 1 $MAX_ATTEMPTS); do
    # --name 不允许目录已存在；失败尝试会留下目录，故每次尝试用独立名字
    name="20261010-${target}-diagnosis-${arm}-002-r${attempt}"
    echo "[$(date -Is)] launch $name attempt=$attempt" >> "$LOGDIR/queue.log"
    out=$(python src/run.py --target "$target" --site "$target-vhh-exploration" \
      --workers 4 --gpus 0,1,2,3,4,5,6,7 \
      --name "$name" --task "$STUDY/exploration-task.md" \
      --main-prompt "$STUDY/main-$arm.md" --history none 2>&1)
    echo "$out" > "$LOGDIR/$name.log"
    status=$(echo "$out" | tail -1 | python -c "import sys,json; print(json.load(sys.stdin).get('status','?'))" 2>/dev/null || echo "?")
    echo "[$(date -Is)] done $name attempt=$attempt status=$status" >> "$LOGDIR/queue.log"
    if [ "$status" = "completed" ] || [ "$status" = "incomplete" ]; then
      return 0
    fi
    sleep $BACKOFF_SECONDS
  done
  echo "[$(date -Is)] GIVEUP ${target}-${arm} after $MAX_ATTEMPTS attempts" >> "$LOGDIR/queue.log"
}

running=0
for job in "ctla4 b" "fxn a" "fxn b" "tigit a" "tigit b"; do
  launch $job &
  running=$((running+1))
  if [ "$running" -ge 2 ]; then
    wait -n
    running=$((running-1))
  fi
done
wait
echo "[$(date -Is)] all done" >> "$LOGDIR/queue.log"
