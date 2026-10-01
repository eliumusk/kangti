# Kimi Code / K2.8 接入记录（2026-09-29）

最新实测：已实现 `kangti/agents/kimi.py` 和独立配置。容器内调用 K2.8 的请求到达服务端，但返回 `provider.auth_error: 401 Incorrect API key provided`；此次完整管线使用 Codex Astra。失败记录：`runs/kimi-live-probe-20260929/attempt-03/control/stderr.log`。下面保留早期调研，凡“尚未调用”仅描述调研阶段。

版本 0.28.0 的实测命令必须使用 `-p ... --output-format stream-json`，**不能同时加 `--auto` 或 `--yolo`**，否则 CLI 在发请求前拒绝运行。适配器用工作目录 `.kangti-result.json` 作为唯一最终交付入口，严格校验完整 schema，原始 stdout 仅用于公开事件记录。配置文件只读挂载，会话目录位于单次容器 tmpfs，退出后清理。

## 实机确认

| 项目 | 结果 |
|---|---|
| 4090 服务器可执行文件 | `/home/fenyi/.kimi-code/bin/kimi`，0.28.0 |
| 本机可执行文件 | `/Users/musk/.kimi-code/bin/kimi`，2.0.2 |
| 远端 SSH 非交互 PATH | 不包含 kimi 所在目录；后端应使用绝对路径 |
| 远端已配置 K2.8 别名 | `moonshot-cn/kimi-k2.8-preview` |
| 该别名实际模型 ID | `kimi-k2.8-preview` |
| provider | `moonshot-cn` |
| 是否真实调用模型验证 | 尚未调用；本轮按优先级仅做安装/配置/接口调研 |

通过 CLI `--version`、`--help`、`provider list --help` 及配置白名单读取验证。未打印或复制凭证，也未修改默认模型、认证或升级 CLI。模型出现在配置中不等于服务端可用或额度充足；后续需要一次最小调用验证。

## 后端约定

官方旧 `MoonshotAI/kimi-cli` 已归档，应使用 [Kimi Code](https://github.com/MoonshotAI/kimi-code) 的接口。两台实机 help 都支持：

```text
kimi -m <model-alias> -p <prompt> --output-format stream-json
```

`-m` 接受配置中的完整别名，不能假设裸 `k2.8` 可解析。`-p` 是非交互入口，`stream-json` 用于留存公开事件。`--auto` 会自动执行工具；将来只能放在项目约定的隔离执行环境内使用。`-y` 仍可能产生提问，不宜直接当作无人值守方案。

实现应新增 `kangti/agents/kimi.py`，满足与 Codex 后端一致的 `call(directory, prompt, schema, timeout, gpu)` 输出协议。主 Agent 仍可用 Codex，子 Agent 选 Kimi；后端选择与具体模型放进 `configs/agents/`。

Kimi help 没有 Codex 的 `--output-schema`。因此适配器必须自行校验最终 JSON，拒绝缺字段/非法状态/越界路径，并从 stream-json 区分真正的最后回答、工具输出、错误与运行结束；不能把任意 stdout JSON 作为候选结果。

每次调用要有独立工作区和会话记录。官方文档支持 `KIMI_CODE_HOME` 改变配置、session、日志和 OAuth 凭证目录；容器挂载和凭证刷新行为须以远端 0.28.0 实测，不能直接假设最新版文档完全适用。不要让多个任务任意写入全局配置，也不要将整份用户目录暴露给任务。

## 实施验收顺序

1. 固定远端 CLI 版本和配置别名，确认认证入口可用，做一次最小非交互响应测试。
2. 实现并验证容器隔离、超时清理、结构化输出解析和任务日志。
3. 用纯数值问题验证两个并行子任务、独立 evaluator 和下一轮反馈。
4. 真实抗体计算器复现通过后，再用于抗体任务。

本次没有为了更换后端跳过 Reward 科学核验，也没有把 Kimi 别名存在写成真实调用已成功。

参考资料（阅读版本 commit `a940f2ff049ed57abce68c59526de7a6628a4112`）：[配置与数据目录](https://github.com/MoonshotAI/kimi-code/blob/a940f2ff049ed57abce68c59526de7a6628a4112/docs/en/configuration/data-locations.md)、[环境变量](https://github.com/MoonshotAI/kimi-code/blob/a940f2ff049ed57abce68c59526de7a6628a4112/docs/en/configuration/env-vars.md)。远端旧版本命令参数以实机 help 为准。
