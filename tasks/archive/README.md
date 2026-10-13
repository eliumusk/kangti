# tasks/archive/

已结束批次的启动脚本与日志，仅供审计回溯。**脚本内的相对路径已失效，不可重跑**；
各 run 目录（`runs/<run>/`）自带当时的任务书与 prompt 副本，以 run 目录为准。

- `launch-20261008-11/`：10/08–10/11 的 gentools 启动迭代（v4/v5/kimi/claude/env-rerun）
  及 10/11 一次性脚本（rescore、arc-nl normalize）。后续以 `../launch-gentools-scale-wave-20261012.sh` 为准。
