#!/usr/bin/env bash
# 全舰队巡检：逐台打印容器与 GPU 占用。机器清单读 config.toml 的 [[hosts]]。
# 用法：tasks/tools/fleet-status.sh
set -u
cd "$(dirname "$0")/../.."
mapfile -t entries < <(python3 - <<'PY'
import tomllib
for h in tomllib.load(open("config.toml", "rb"))["hosts"]:
    print(h["name"], h["ip"])
PY
)
for entry in "${entries[@]}"; do
  name=${entry%% *}; ip=${entry##* }
  echo "== $name ($ip)"
  if [ "$name" = "GPU-node005-2404" ]; then
    docker ps --filter name=kangti --format '  {{.Names}} {{.Status}}' 2>/dev/null
    nvidia-smi --query-gpu=index,memory.used,utilization.gpu --format=csv,noheader | awk '{printf "  gpu%s %s %s\n", $1, $2, $3}'
  else
    ssh -o ConnectTimeout=6 -o BatchMode=yes fenyi@"$ip" \
      'docker ps --filter name=kangti --format "  {{.Names}} {{.Status}}" 2>/dev/null; nvidia-smi --query-gpu=index,memory.used,utilization.gpu --format=csv,noheader | awk '"'"'{printf "  gpu%s %s %s\n", $1, $2, $3}'"'"'' \
      || echo "  UNREACHABLE"
  fi
done
