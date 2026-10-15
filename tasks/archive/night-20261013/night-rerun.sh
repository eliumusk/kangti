#!/usr/bin/env bash
# Concentrated re-runs under the two-route task sheet (tasks/panel-routes-20261013.md).
# Replaces the gate in night-panel.sh: that driver blocked on `pgrep -f "fleet.py --label panel2"`
# while the shared-label panel2b fleet was still finishing its last unit (idi2) on GPU-node002.
# This driver owns no shared label and skips GPU-node002 so it can start immediately.
set -uo pipefail
cd "$(dirname "$0")/.."

LOG=tasks/nohup-night-rerun.out
TASK=tasks/panel-routes-20261013.md
SITES=$(cat tasks/night-sites.txt)
DEADLINE=$(date -u -d "$(date -u +%Y-%m-%d) 05:30" +%s)
[ "$DEADLINE" -le "$(date -u +%s)" ] && DEADLINE=$((DEADLINE + 86400))

log() { echo "[rerun $(date -u +%FT%TZ)] $*" >> "$LOG"; }

run_fleet() {  # label hosts lanes hours
    python3 src/fleet.py --label "$1" --only "$SITES" --hosts "$2" --lanes-per-host "$3" \
        --workers 2 --attempts 2 --backoff 60 --hours "$4" --task "$TASK" \
        --log-dir "tasks/fleet-$1-20261013" >> "$LOG" 2>&1
    log "$1 exited with $?"
}

log "start deadline $(date -u -d "@$DEADLINE" +%FT%TZ)"
round=0
while :; do
    remaining=$((DEADLINE - $(date -u +%s)))
    [ "$remaining" -lt 5400 ] && break
    round=$((round + 1))
    hours=$((remaining / 3600)); [ "$hours" -gt 3 ] && hours=3
    log "round $round: hours=$hours remaining=${remaining}s"
    run_fleet "night-r${round}a" "GPU-node001,GPU-node003,GPU-node004,GPU-node005-2404" 4 "$hours" &
    first=$!
    run_fleet "night-r${round}b" "GPU-node006-2404" 6 "$hours" &
    second=$!
    wait "$first"; wait "$second"
done
log "done after $round rounds"
bash tasks/morning_refresh.sh >> "$LOG" 2>&1
log "refresh done"
