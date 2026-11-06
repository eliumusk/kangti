"""Render the observed fleet results and paired targets without inventing results."""
import argparse
from collections import Counter
from datetime import datetime
import json
from pathlib import Path
import signal
import threading
from zoneinfo import ZoneInfo


def read(path):
    return json.loads(path.read_text())


def rate(passed, evaluated):
    return f'{passed}/{evaluated} ({passed/evaluated:.1%})' if evaluated else '尚无完整评价'


def render(root, comparison=None):
    report = read(root/'fleet-observation.json')
    manifest = read(root/'manifest.json')
    finished = (root/'finalized.json').exists()
    sessions = report['sessions']
    totals = {k:sum(s.get(k,0) for s in sessions) for k in
              ('unique_evaluated','unique_pass','new_unique_evaluated','new_unique_pass','effective_new_pass','incomplete_only_candidates')}
    at = datetime.fromisoformat(report['at']).astimezone(ZoneInfo('Asia/Shanghai')).strftime('%Y-%m-%d %H:%M:%S')
    lines = [f'# Qwen 多靶点真实探索：{"已结束" if finished else "进行中"}', '',
             f'观测时间：北京时间 {at}。模型 `{manifest["model"]}`，{len(sessions)} 个独立 cold session，'
             f'{len(manifest["pool"]["workers"])} 张已分配 GPU，每会话预算 {manifest["seconds"]/3600:g} 小时。', '',
             f'- 完整评价及通过：{rate(totals["unique_pass"],totals["unique_evaluated"])}。',
             f'- 排除 seed 与首次导入的已知序列：{rate(totals["new_unique_pass"],totals["new_unique_evaluated"])}。',
             f'- 新增通过序列的有效数量合计：{totals["effective_new_pass"]:.3f}。',
             f'- 仅有 incomplete 评价的候选：{totals["incomplete_only_candidates"]}，未计入 pass/fail 分母。',
             f'- 会话状态：`{json.dumps(report["status_counts"],ensure_ascii=False)}`。', '']
    gpu = report['gpu']
    if gpu.get('mean_utilization_pct') is not None:
        lines += [f'已分配卡的时间加权平均 GPU 利用率为 **{gpu["mean_utilization_pct"]:.1f}%**，'
                  f'采样覆盖 {gpu["device_hours"]:.2f} GPU 小时。'
                  f'每 GPU 小时新增通过数为 {totals["new_unique_pass"]/gpu["device_hours"]:.3f}。', '']
    lines += ['有效数量根据通过序列之间的距离折算；相似序列贡献会降低。这是本轮多样性描述，'
              '不证明全球新颖性或实验结合活性。跨靶点数字按“靶点＋序列”计数。', '',
              '| 靶点 | 完整评价 | pass | 新序列评价 | 新序列 pass | 有效新增通过数 |',
              '|---|---:|---:|---:|---:|---:|']
    for s in sessions:
        lines.append(f'| {s["target"]} | {s.get("unique_evaluated",0)} | {s.get("unique_pass",0)} | '
                     f'{s.get("new_unique_evaluated",0)} | {s.get("new_unique_pass",0)} | {s.get("effective_new_pass",0):.3f} |')
    errors = Counter()
    for s in sessions:errors.update(s.get('errors',{}))
    lines += ['', f'Job 错误分类：`{json.dumps(dict(errors),ensure_ascii=False)}`。'
              '取消、环境故障和工具故障不计作科学 fail；会话超时也不等于正常主动结束。', '']
    if manifest.get('maintenance_interventions'):
        lines += ['本轮包含维护介入，不能表述为全程无干预的固定版本试验：', '']
        for event in manifest['maintenance_interventions']:
            lines.append(f'- {event["target"]}：从已完成计算恢复 {event["count"]} 个输出，'
                         f'集合 `{event["candidate_set_id"]}`；原失败 Job `{event["failed_job_id"]}` 保留，未重新生成。')
        lines.append('')
    if comparison and (comparison/'fleet-observation.json').exists():
        old = {s['target']:s for s in read(comparison/'fleet-observation.json')['sessions']}
        lines += ['## 同靶点前后观察', '',
                  '下表只匹配相同 site 与 Reward 规则哈希。前后并发和每会话得到的 GPU 份额不同，'
                  '因此这是实际运行对照，不能独立证明改动造成了质量变化。', '',
                  '| 靶点 | 前轮新序列 pass / 评价 | 本轮新序列 pass / 评价 |', '|---|---:|---:|']
        for s in sessions:
            prior = old.get(s['target'])
            if prior and (prior['site'],prior['reward_rules_sha256']) == (s['site'],s['reward_rules_sha256']):
                lines.append(f'| {s["target"]} | {rate(prior["new_unique_pass"],prior["new_unique_evaluated"])} | '
                             f'{rate(s.get("new_unique_pass",0),s.get("new_unique_evaluated",0))} |')
    tools = Counter();categories = Counter()
    for s in sessions:
        tools.update(s.get('tools',{}).get('calls',{}))
        categories.update(s.get('tools',{}).get('command_categories',{}))
    if tools:
        lines += ['', '## 工具交互', '', f'原生工具调用：`{json.dumps(dict(tools))}`。', '',
                  f'命令分类：`{json.dumps(dict(categories))}`。分类来自正则规则，只用于筛选待审查记录；'
                  '科学分析脚本不应直接算作无效胶水代码。']
    lines += ['', '## 原始证据', '',
              '- `manifest.json`：模型、目标、协议、代码和计算资源。',
              '- `fleet-observation.json`：逐靶点评价、来源、多样性和工具统计。',
              '- `gpu-utilization.png`、`gpu-monitor.jsonl`、`cpu-monitor.jsonl`、`compute-monitor.jsonl`：资源与队列。',
              '- 各靶点 `campaign/journal.jsonl` 与 `session.json`：正式对象和会话边界。', '']
    destination = root/'results.md'
    temporary = destination.with_suffix('.tmp')
    temporary.write_text('\n'.join(lines));temporary.replace(destination)
    return finished


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,required=True)
    parser.add_argument('--compare',type=Path)
    parser.add_argument('--watch',action='store_true')
    args = parser.parse_args();stop = threading.Event()
    signal.signal(signal.SIGTERM,lambda *_:stop.set())
    signal.signal(signal.SIGINT,lambda *_:stop.set())
    while not stop.is_set():
        if (args.root/'fleet-observation.json').exists():
            if render(args.root,args.compare) or not args.watch:break
        elif not args.watch:
            raise FileNotFoundError(args.root/'fleet-observation.json')
        stop.wait(30)


if __name__ == '__main__':
    main()
