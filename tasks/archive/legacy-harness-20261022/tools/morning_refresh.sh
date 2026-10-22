#!/usr/bin/env bash
# Refresh the morning deliverable once the night batches have finished.
set -uo pipefail
cd "$(dirname "$0")/../.."
OUT=tasks/logs/nohup-morning-refresh.out
{
    date -u +'[refresh %FT%TZ] start'
    python3 tasks/tools/reward_audit.py
    python3 tasks/tools/expert_review.py
    python3 tasks/tools/night_summary.py
    date -u +'[refresh %FT%TZ] done'
} >> "$OUT" 2>&1
