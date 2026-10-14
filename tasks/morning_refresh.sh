#!/usr/bin/env bash
# Refresh the morning deliverable once the night batches have finished.
set -uo pipefail
cd "$(dirname "$0")/.."
OUT=tasks/nohup-morning-refresh.out
{
    date -u +'[refresh %FT%TZ] start'
    python3 tasks/reward_audit.py
    python3 tasks/expert_review.py
    python3 tasks/night_summary.py
    date -u +'[refresh %FT%TZ] done'
} >> "$OUT" 2>&1
