#!/usr/bin/env bash
# One night of concentrated re-runs on the sites that already have pass/near-miss
# evidence, under the two-route task sheet. Read tasks/panel-routes-20261013.md.
#
# Phase 1: node006 as soon as the panel2 phase-1 fleet exits (that host is free first).
# Phase 2: two fleets on disjoint hosts once panel2 is fully done, repeated until the
#          deadline so every site gets several independent attempts before morning.
set -uo pipefail
cd "$(dirname "$0")/.."

LOG=tasks/nohup-night-panel.out
TASK=tasks/panel-routes-20261013.md
HEAD_SITES=$(cat tasks/night-sites-head.txt)
SITES=$(cat tasks/night-sites.txt)
DEADLINE=$(date -u -d "$(date -u +%Y-%m-%d) 05:30" +%s)
[ "$DEADLINE" -le "$(date -u +%s)" ] && DEADLINE=$((DEADLINE + 86400))

log() { echo "[driver $(date -u +%FT%TZ)] $*" >> "$LOG"; }
wait_for() { while pgrep -f "fleet.py --label $1 " >/dev/null; do sleep 60; done; }
wait_label_host() {  # label host: wait until that label has no running run on that host
    until python3 - "$1" "$2" <<'PROBE'
import glob, json, sys
label, host = sys.argv[1], sys.argv[2]
busy = any(json.load(open(path)).get('status') == 'running'
           and json.load(open(path)).get('label') == label
           and json.load(open(path)).get('host') == host
           for path in glob.glob('runs/*/run.json'))
raise SystemExit(1 if busy else 0)
PROBE
    do sleep 120; done
}
fleet() {
    python3 src/fleet.py --label "$1" --only "$2" --hosts "$3" --lanes-per-host "$4" \
        --workers "${WORKERS:-2}" --attempts 2 --backoff 60 --hours "$5" --task "$TASK" \
        --log-dir "tasks/fleet-$1-20261013" >> "$LOG" 2>&1
    log "$1 exited with $?"
}

log "deadline $(date -u -d "@$DEADLINE" +%FT%TZ)"
if [ ! -f tasks/night-driver.n006 ]; then
    wait_label_host panel2 GPU-node006-2404
    fleet night-n006 "$HEAD_SITES" "GPU-node006-2404" 6 3
    touch tasks/night-driver.n006
fi

round=0
while :; do
    remaining=$((DEADLINE - $(date -u +%s)))
    [ "$remaining" -lt 6600 ] && break
    round=$((round + 1))
    hours=$((remaining / 3600)); [ "$hours" -gt 3 ] && hours=3
    wait_for panel2
    fleet "night-r${round}a" "$SITES" "GPU-node001,GPU-node002,GPU-node003" 4 "$hours" &
    first=$!
    fleet "night-r${round}b" "$SITES" "GPU-node004,GPU-node005-2404,GPU-node006-2404" 4 "$hours"
    wait "$first"
done
log "done after $round rounds"
bash tasks/morning_refresh.sh      # refresh the morning deliverable with the night's numbers
