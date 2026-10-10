from __future__ import annotations

import csv
import json
import os
import re
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "workflow_review"
AUDIT = ROOT / "runs/20261003-panel50-review-001"
PASS_LEDGER = AUDIT / "workers/denominators/pass-ledger.json"
EVAL_LEDGER = AUDIT / "workers/denominators/evaluation-ledger.tsv"
METHOD_INDEX = AUDIT / "workers/methods/artifact-method-index.json"


METRICS = [
    "sc_rmsd", "clashes", "pdockq2", "external_plddt", "external_iptm",
    "external_ptm", "external_pae", "ipsae", "binder_near_hotspot",
    "cdr3_hotspot_contacts", "percent_interface_cdr", "interface_shape_comp",
    "interface_hbonds", "surface_hydrophobicity", "interface_hydrophobicity",
]

THRESHOLDS = {
    "sc_rmsd": ("<", 6.0), "clashes": ("<", 1), "pdockq2": (">", 0.23),
    "external_plddt": ("≥", 0.8), "external_iptm": ("≥", 0.75),
    "external_ptm": ("≥", 0.8), "external_pae": ("<", 8),
    "ipsae": ("≥", 0.6), "binder_near_hotspot": ("=", True),
    "cdr3_hotspot_contacts": ("≥", 1), "percent_interface_cdr": ("≥", 0.5),
    "interface_shape_comp": ("≥", 0.6), "interface_hbonds": ("≥", 3),
    "surface_hydrophobicity": ("≤", 0.4), "interface_hydrophobicity": ("≥", 45),
}

ROUTE_INFO = {
    "arc-nl": {
        "title": "ARC-NL / H11：全 CDR 联合设计与成功 motif 转移",
        "workflow": [
            "固定 ARC N-lobe–H11 起始复合物，先用 inspect / ANARCII number 检查 A/B 链和 IMGT 编号。",
            "用 ProteinMPNN 在 CDR1/2/3 联合位置采样，再用 PyRosetta design（mutate_residue + 6 Å repack）把序列落实为完整 A/B 结构。",
            "调用 reward；reward 内部完成 ANARCII、fresh AF3（target-only MSA、2 samples、best）、ipSAE 和 PyRosetta 几何/界面计算，最后执行 15 项门槛。",
            "根据失败规则分支：CDR3-only 方案出现姿态塌陷，于是转向全 CDR 联合设计；局部序列轮次做 A99/E114 变体；文献路线把已通过的 MPNN motif 转移到文献/结构启发的候选。",
            "对通过候选做确认或复用评分；保留未通过和未测提案，停止于已有路线不再提供新推进证据时。",
        ],
        "evidence": [
            "runs/20261003-arc-nl-vhh-panel50-001/workers/broad_scan/result.md",
            "runs/20261003-arc-nl-vhh-panel50-001/workers/local_seq/result.md",
            "runs/20261003-arc-nl-vhh-panel50-001/literature/result.md",
            "runs/20261003-arc-nl-vhh-panel50-001/summary.md",
        ],
        "note": "ARC-NL 的原始 H11 晶体参考在该无模板 AF3 协议下自身失败；通过记录是结构筛选证据，不是 H11 或新序列的实验结合证据。",
    },
    "cep164-ntd": {
        "title": "CEP164-NTD / 36Z：参考校准、MPNN 锚点和模块拆分",
        "workflow": [
            "固定 CEP164 NTD–36Z 晶体复合物，inspect / ANARCII number 验证 A=103 aa、B=117 aa 和热点。",
            "先对未改动 36Z 做一次 reward 参考校准；再用 ProteinMPNN 在指定 CDR/热点锚点位置采样。",
            "选择 MPNN 提案后用 PyRosetta design（mutate_residue + 6 Å repack）生成完整候选结构，再调用 reward。",
            "根据第一轮结果拆分 CDR1 与 CDR2/3 模块，并测试少量保守单点/组合；每个分支都重新调用 reward。",
            "观察到大多数失败只卡在 interface_hydrophobicity，或某些 CDR 背景导致全局折叠/姿态崩溃；在固定规则下停止并保留这些失败对照。",
        ],
        "evidence": [
            "runs/20261003-cep164-ntd-vhh-panel50-001/workers/reference/result.md",
            "runs/20261003-cep164-ntd-vhh-panel50-001/workers/mpnn/result.md",
            "runs/20261003-cep164-ntd-vhh-panel50-001/workers/hotspot/result.md",
            "runs/20261003-cep164-ntd-vhh-panel50-001/summary.md",
        ],
        "note": "36Z 参考的通过是输入参考通过；新序列通过只说明在固定计算筛选协议下满足 15 项规则。",
    },
    "hsa-d2": {
        "title": "HSA-D2：先恢复 VHH 预测折叠，再做热点单点改造",
        "workflow": [
            "固定白蛋白 domain II–MY6321 截域输入，先做结构、编号和构建体适用性检查。",
            "用 ProteinMPNN 采样 CDR/外围位置，分别探索 broad、anchored 和 peripheral 面板；用 PyRosetta design 构建完整候选。",
            "先用 reward 识别能恢复整体 binder fold/pose 的 CDR 背景；原始 MY6321 和多数局部单点在该协议下出现低置信折叠。",
            "在恢复折叠的 Y32restore 背景上，依据局部接触/包装诊断提出 S30V 等热点变体，再用 design → reward 重评。",
            "保留 15/15 通过候选，同时记录额外 seed 下的翻转结果；固定 seed 通过不等于跨 seed 稳定，也不等于实验结合。",
        ],
        "evidence": [
            "runs/20261003-hsa-d2-vhh-panel50-001/workers/cdr_sampling/result-02.md",
            "runs/20261003-hsa-d2-vhh-panel50-001/workers/hotspot_design/result-02.md",
            "runs/20261003-hsa-d2-vhh-panel50-001/workers/hotspot_design/result-03.md",
            "runs/20261003-hsa-d2-vhh-panel50-001/summary.md",
        ],
        "note": "该输入是孤立 HSA domain II 截域；通过候选的实验折叠、亲和力和全长 HSA 适用性均未测量。hotspot_y32_s30v 的额外 seed 复核未保持 15/15。",
    },
    "cd9-ec2": {
        "title": "CD9-EC2：构象/局部柔性假设与配对验证",
        "workflow": [
            "固定 CD9 EC2 截域和来源 VHH 输入，先检查截域、缺失原子和链/编号契约。",
            "用结构接触和局部构象诊断提出 conservative、backrub、工程二硫键和框架/环变体。",
            "先用 design/backrub 或局部 Cartesian 结构构建，再逐条调用 reward；修复缺原子只另存修复结构，不静默改写来源。",
            "I57V 背景上的 G111A 达到 14/15，仅 ipSAE 未过；将其作为近通过机制对照，不能称为成功。",
        ],
        "evidence": [
            "runs/20261003-cd9-ec2-vhh-panel50-001/workers/conformation/result.md",
            "runs/20261003-cd9-ec2-vhh-panel50-001/summary.md",
        ],
        "note": "CD9-EC2 是截域输入，膜、跨膜螺旋和伙伴环境未进入该评分；近通过仍需实验和独立重复。",
    },
    "il6": {
        "title": "IL6：生成式 backbone/pose 路线与全原子修复",
        "workflow": [
            "固定 IL6–VHH 输入，先检查目标构建体、编号、链顺序和设计结构完整性。",
            "运行 RFantibody/RFdiffusion 生成 target-conditioned nanobody backbone，再用 ProteinMPNN 采样序列。",
            "对初始 backbone-only 产物做 PyRosetta 补全侧链、声明二硫键和局部 Cartesian 松弛，重新检查 A/B 顺序与序列。",
            "对修复后的完整设计调用 reward，内部执行 AF3、ipSAE、几何和 15 项门槛；生成路线的最佳候选仍未过全局界面门槛。",
        ],
        "evidence": [
            "runs/20261003-il6-vhh-panel50-001/workers/pose/generative04/result.md",
            "runs/20261003-il6-vhh-panel50-001/summary.md",
        ],
        "note": "该案例包含 backbone-only 和链顺序等输入契约问题，最终完整全原子 batch 与早期不完整 batch 分开计数。未通过不等于 IL6 实验不结合。",
    },
}

FAIL_CASES = [
    ("arc-cdr3-collapse", "arc-nl", "cdr3-01", "CDR3-only 设计导致 AF3 全局姿态/界面置信度塌陷"),
    ("arc-near-pass", "arc-nl", "cdr3-17", "仅 sc_rmsd 超过严格门槛的近通过"),
    ("cep164-fold-collapse", "cep164-ntd", "anchor-mpnn-007", "MPNN 锚点组合导致 binder 折叠和姿态崩溃"),
    ("hsa-hydrophobic-boundary", "hsa-d2", "cdr2-broad003", "整体指标通过但 interface_hydrophobicity 不足"),
    ("cd9-ipsae-near-pass", "cd9-ec2", "conf_i57v_g111a", "14/15，仅 ipSAE 未过的机制近通过"),
    ("il6-generative", "il6", "rfab-v2-3-refined", "生成骨架保留局部热点，但全局界面置信度仍不足"),
]


def load_json(p: Path):
    return json.loads(p.read_text())


def rel(target: Path, from_file: Path) -> str:
    return Path(os.path.relpath(target, from_file.parent)).as_posix()


def run_path(absolute: str | Path) -> Path:
    p = Path(str(absolute))
    try:
        return p.relative_to(ROOT)
    except ValueError:
        return p


def reward_report(row):
    return load_json(Path(row["report_path"]))


def candidate_observation(row):
    report = reward_report(row)
    return next(x for x in report["candidates"] if x["id"] == row["id"])


def request_candidate(row):
    req = load_json(Path(row["request_path"]))
    return req, next(x for x in req["candidates"] if x["id"] == row["id"])


def design_metadata(row):
    req, cand = request_candidate(row)
    if row.get("run"):
        run = ROOT / Path(row["run"])
    else:
        request_path = Path(row["request_path"]).resolve()
        parts = request_path.parts
        try:
            pos = parts.index("runs")
            run = ROOT.joinpath(*parts[pos:pos + 2])
        except ValueError:
            run = request_path.parent
    source = run / cand["structure_file"]
    meta = None
    for p in [source.with_suffix(".design.json"), source.parent / "result.json", source.parent / "invocation.json"]:
        if p.exists():
            try:
                meta = load_json(p)
                break
            except Exception:
                pass
    return req, cand, source, meta


def route_key(target: str, reward_dir: str) -> str:
    s = reward_dir.replace("\\", "/")
    if target == "arc-nl":
        if "/literature/task02_reward" in s: return "literature-motif-transfer"
        if "/reward-panel1" in s: return "mpnn-full-cdr-round1"
        if "/reward-panel2" in s: return "local-sequence-round2"
        if "reward_panel3" in s: return "broad-cdr-scan"
        if "reward_confirm" in s: return "held-out-confirmation"
        if "task02_reward" in s: return "cdr3-near-pass-rescue"
    if target == "cep164-ntd":
        if "/reference/reward-reference" in s: return "reference-calibration"
        if "/mpnn/reward-anchor" in s: return "mpnn-anchor-panel"
        if "/mpnn/reward-module" in s: return "mpnn-module-ablation"
        if "/reference/reward-probes" in s: return "reference-local-probes"
        if "/hotspot/reward" in s: return "hotspot-local-variant"
    if target == "hsa-d2": return "fold-recovery-then-hotspot"
    return "target-specific-route"


def route_label(key: str) -> str:
    return {
        "literature-motif-transfer": "文献/结构 motif 转移",
        "mpnn-full-cdr-round1": "ProteinMPNN 全 CDR 第一轮",
        "local-sequence-round2": "局部序列第二轮",
        "broad-cdr-scan": "全 CDR 扫描",
        "held-out-confirmation": "全 CDR 留出确认",
        "cdr3-near-pass-rescue": "CDR3 近通过救援/复用",
        "reference-calibration": "参考结构校准",
        "mpnn-anchor-panel": "ProteinMPNN 锚点面板",
        "mpnn-module-ablation": "CDR 模块拆分",
        "reference-local-probes": "参考局部突变探针",
        "hotspot-local-variant": "热点局部变体",
        "fold-recovery-then-hotspot": "先恢复折叠，再做热点变体",
        "target-specific-route": "靶点专属路线",
    }.get(key, key)


def fmt(v):
    if isinstance(v, bool): return "true" if v else "false"
    if v is None: return "—"
    if isinstance(v, float): return f"{v:.6g}"
    return str(v)


def call_links(row, doc_path):
    req, cand, source, meta = design_metadata(row)
    links = []
    if source.exists(): links.append(f"design source: [{source.relative_to(ROOT)}]({rel(source, doc_path)})")
    for p in [source.parent / "invocation.json", source.parent / "call.json", Path(row["reward_dir"]) / "invocation.json", Path(row["reward_dir"]) / "call.json"]:
        if p.exists(): links.append(f"[{p.relative_to(ROOT)}]({rel(p, doc_path)})")
    return links, source, meta


def write_route_docs():
    d = OUT / "workflows"
    d.mkdir(parents=True, exist_ok=True)
    for key, info in ROUTE_INFO.items():
        p = d / f"{key}.md"
        lines = [f"# {info['title']}", "", "## 实际路线", ""]
        lines += [f"{i}. {x}" for i, x in enumerate(info["workflow"], 1)]
        lines += ["", "## 证据文件", ""]
        for e in info["evidence"]:
            ep = ROOT / e
            lines.append(f"- [{e}]({rel(ep, p)})" if ep.exists() else f"- `{e}`（路径未找到，需复核）")
        lines += ["", "## 复核边界", "", info["note"], "", "## reward 内部固定子流程", "",
                  "每次正式 `reward` 都会复制提交设计、检查序列/链和 ANARCII 编号，然后执行 fresh AF3；之后提取 AF3 置信度、计算 ipSAE/pDockQ2，转换预测结构并执行 PyRosetta 几何/界面指标，最后按 15 项规则判定。此处的 `predict` 是 reward 内部步骤，不能把它误记为每条候选都有独立的外部 `predict` 调用。"]
        p.write_text("\n".join(lines) + "\n")


def candidate_doc(row, idx):
    target = row["target"]
    doc = OUT / "candidates" / f"{idx:02d}-{target}-{re.sub(r'[^A-Za-z0-9_.-]+','_',row['id'])}.md"
    doc.parent.mkdir(parents=True, exist_ok=True)
    obs = candidate_observation(row)
    req, cand, source, meta = design_metadata(row)
    route = route_key(target, row["reward_dir"])
    route_file = OUT / "workflows" / f"{target}.md"
    run = ROOT / Path(row["run"])
    report = Path(row["report_path"])
    reward_dir = Path(row["reward_dir"])
    lines = [f"# {target} / `{row['id']}`", "", 
             "> 这是固定 reward 协议下的计算筛选记录，不是实验结合、亲和力或功能结果。", "",
             "## 结果摘要", "", f"- 抗原/位点：`{target}` / `{row['site']}`",
             f"- 运行：`{row['run']}`", f"- 候选 ID：`{row['id']}`",
             f"- 序列分类：`{row['classification']}`",
             f"- workflow 路线：[{route_label(route)}]({rel(route_file, doc)})",
             f"- 通过状态：`pass`（15/15）",
             f"- 重复标记：sequence_repeat=`{row['is_sequence_repeat']}`, exact_structure_repeat=`{row['is_exact_structure_repeat']}`, new_structure_same_sequence=`{row['is_new_structure_same_sequence']}`",
             "", "## 候选序列", "", "```text", cand["sequence"], "```", ""]
    if meta and meta.get("mutations"):
        lines += [f"- 设计方法：`{meta.get('method', '见设计产物')}`", f"- 相对来源的突变：`{', '.join(meta['mutations'])}`"]
    lines += ["", "## 15 项 reward 指标", "", "|指标|实测值|门槛|", "|---|---:|---:|"]
    for m in METRICS:
        ch, t = THRESHOLDS[m]
        c = obs["checks"][m]
        lines.append(f"|`{m}`|{fmt(c.get('value'))}|{ch} {fmt(t)}|")
    lines += ["", "## 实际 workflow", "", f"1. 上游路线：[{route_label(route)}]({rel(route_file, doc)})。",
              "2. 候选设计结构先于本次 reward 保存；reward 重新执行候选序列检查、ANARCII 编号、AF3、ipSAE 和 Rosetta/几何评分。",
              "3. 本条记录在 15 项规则上全部通过；没有把 AF3 输出回填到提交设计。"]
    if target == "hsa-d2" and row["id"] == "hotspot_y32_s30v":
        lines += ["4. 特别限制：该候选固定 seed 通过，但 run 中额外 seed 诊断出现 4/15 和 14/15，不能称为跨 seed 稳定。"]
    if row["is_sequence_repeat"] == "True":
        lines += ["4. 这是同一 site–sequence 的重复评价或复用记录；统计时应同时保留这条评价行，并在去重统计中只计一次序列。"]
    evidence_links, _, _ = call_links(row, doc)
    if evidence_links:
        lines += ["", "## 调用记录", ""]
        lines += [f"- {x}" for x in evidence_links]
    lines += ["", "## 可追溯产物", "", f"- reward 目录：`{run_path(reward_dir)}`",
              f"- [reward-report.json]({rel(report, doc)})",
              f"- [request.json]({rel(Path(row['request_path']), doc)})",
              f"- [metrics.json]({rel(Path(row['metrics_path']), doc)})",
              f"- [设计快照]({rel(Path(row['design_snapshot_path']), doc)})",
              f"- [AF3 输入]({rel(Path(row['af3_input_path']), doc)})"]
    if source.exists(): lines.append(f"- [原始设计结构]({rel(source, doc)})")
    lines += ["", "## 解释边界", "", "通过只表示这个候选在冻结的结构筛选协议和 15 项门槛下通过；还需要匹配构建体上的表达、单分散性、结合和功能实验。"]
    doc.write_text("\n".join(lines) + "\n")
    return doc


def make_index(rows, docs):
    p = OUT / "passing-index.md"
    lines = ["# 41 条 reward 通过记录索引", "", "统计口径：41 条完整 15 项通过评价行；按 site–序列去重为 34 个组合，其中 33 个非登记参考候选和 1 个输入参考。重复评价行保留。", "", "|#|靶点|候选|路线|关键指标|文档|", "|---:|---|---|---|---|---|"]
    for i, (r, d) in enumerate(zip(rows, docs), 1):
        o = candidate_observation(r)["checks"]
        key = f"sc={fmt(o['sc_rmsd']['value'])}, ipTM={fmt(o['external_iptm']['value'])}, ipSAE={fmt(o['ipsae']['value'])}"
        lines.append(f"|{i}|`{r['target']}`|`{r['id']}`|{route_label(route_key(r['target'], r['reward_dir']))}|{key}|[{d.stem}]({rel(d,p)})|")
    lines += ["", "## 按靶点计数", "", "|靶点|通过评价行|去重 site–序列|", "|---|---:|---:|"]
    for target in sorted(set(r["target"] for r in rows)):
        rr=[r for r in rows if r["target"]==target]
        pairs={(r["site"],r["sequence"]) for r in rr}
        lines.append(f"|`{target}`|{len(rr)}|{len(pairs)}|")
    lines += ["", "## 统计与解释边界", "", "- 这些记录来自 `pass-ledger.json` 与逐条 `reward-report.json` 的联合核对。",
              "- reward 是结构筛选协议，不能直接等同于实验结合成功。",
              "- 只有 3 个 run 产生了本批次通过记录：ARC-NL、CEP164-NTD、HSA-D2；这不表示其余抗原没有被探索。"]
    p.write_text("\n".join(lines)+"\n")


def failure_doc(case, row, obs):
    slug, route_target, cid, title = case
    target = row["target"]
    doc = OUT / "failures" / f"{slug}.md"
    doc.parent.mkdir(parents=True, exist_ok=True)
    req, cand, source, meta = design_metadata(row)
    route_file = OUT / "workflows" / f"{route_target}.md"
    reward_hint = row.get("reward_dir", str(Path(row["report_path"]).parent))
    run_hint = ROOT / Path(row["run"]) if row.get("run") else Path(row["request_path"]).resolve()
    report = Path(row["report_path"])
    lines=[f"# 失败案例：{title}", "", "> 失败表示未通过固定计算筛选规则，不表示实验不结合。", "",
           "## 基本信息", "", f"- 抗原：`{target}` / `{row['site']}`", f"- 候选：`{cid}`", f"- 通过项：{15-len(obs['failed_rules'])}/15", f"- 失败规则：{', '.join('`'+x+'`' for x in obs['failed_rules'])}", f"- workflow：[{route_label(route_key(target,reward_hint))}]({rel(route_file,doc)})", "", "## 序列", "", "```text", cand['sequence'], "```", "", "## 关键指标", "", "|指标|值|门槛|", "|---|---:|---:|"]
    for m in METRICS:
        c=obs['checks'][m]
        if c.get('status')=='fail' or m in ['sc_rmsd','external_iptm','ipsae','interface_hydrophobicity','percent_interface_cdr']:
            ch,t=THRESHOLDS[m];lines.append(f"|`{m}`|{fmt(c.get('value'))}|{ch} {fmt(t)}|")
    lines += ["", "## 该案例说明", ""]
    if slug == "arc-cdr3-collapse": lines.append("只改 CDR3 的候选在该 ARC-NL 输入上反复出现 sc_rmsd、pDockQ2、ipTM、pTM、PAE 和 ipSAE 同时恶化；它说明 CDR3-only 不是这个起始背景下的稳健路线。")
    elif slug == "arc-near-pass": lines.append("该候选其余 14 项都通过，只有 sc_rmsd=6.12 Å 超过严格的 <6 Å 门槛；它适合作为近通过对照，但不能改阈值计为通过。")
    elif slug == "cep164-fold-collapse": lines.append("该 MPNN 锚点组合同时损失 binder pLDDT、ipTM、pTM、PAE 和 ipSAE；后续回退 CDR3 模块后整体姿态恢复，提示背景依赖。")
    elif slug == "hsa-hydrophobic-boundary": lines.append("整体折叠、界面置信度和热点规则都通过，但 interface_hydrophobicity=42.86% 低于 45% 门槛；这是一个清晰的边界失败。")
    elif slug == "cd9-ipsae-near-pass": lines.append("I57V+G111A 达到 14/15，仅 ipSAE=0.580776 低于 0.6；它是有机制价值的近通过，但不能当作成功。")
    elif slug == "il6-generative": lines.append("RFantibody 生成路线保留热点和部分 CDR 接触，但 sc_rmsd、pDockQ2、ipTM、pTM、PAE 和 ipSAE 仍显示全局界面置信度不足。")
    lines += ["", "## 可追溯产物", "", f"- [reward-report.json]({rel(report,doc)})", f"- [request.json]({rel(Path(row['request_path']),doc)})", f"- [metrics.json]({rel(Path(row['metrics_path']),doc)})"]
    source_run = (ROOT / Path(row['run'])) if row.get('run') else (Path(row['request_path']).resolve().parent.parent)
    for p in [source_run/'summary.md']:
        if p.exists():lines.append(f"- [run summary]({rel(p,doc)})")
    lines += ["", "## 复核提示", "", "应将该案例作为失败机制或边界案例阅读；不要把失败自动解释为抗原不可成药、候选实验不结合或路线完全无效。"]
    doc.write_text("\n".join(lines)+"\n")
    return doc


def main():
    OUT.mkdir(exist_ok=True)
    write_route_docs()
    rows = load_json(PASS_LEDGER)
    rows = sorted(rows, key=lambda r: (r["target"], r["call_started_at"], r["id"]))
    docs = [candidate_doc(r, i) for i, r in enumerate(rows, 1)]
    make_index(rows, docs)

    eval_rows = list(csv.DictReader(EVAL_LEDGER.open(), delimiter="\t"))
    failures=[]
    for case in FAIL_CASES:
        _, _, cid, _ = case
        matches=[r for r in eval_rows if r["id"]==cid and r["status"]=="fail"]
        if not matches:
            print("missing failure",cid)
            continue
        row=matches[0]; obs=candidate_observation(row); failures.append((case,row,obs,failure_doc(case,row,obs)))
    p=OUT/'failure-index.md'
    lines=["# 失败案例索引", "", "这些案例用于帮助专家理解 reward 卡点和路线分支；它们都不是实验阴性标签。", "", "|案例|抗原|通过项|失败规则|文档|", "|---|---|---:|---|---|"]
    for case,row,obs,d in failures: lines.append(f"|{case[3]}|`{row['target']}`|{15-len(obs['failed_rules'])}/15|{', '.join(obs['failed_rules'])}|[{d.stem}]({rel(d,p)})|")
    p.write_text("\n".join(lines)+"\n")
    # Machine-readable ledgers for downstream analysis.
    with (OUT/'passing-index.tsv').open('w',newline='') as f:
        w=csv.writer(f,delimiter='\t');w.writerow(['number','target','site','id','classification','sequence_repeat','reward_dir','report_path','doc'])
        for i,(r,d) in enumerate(zip(rows,docs),1): w.writerow([i,r['target'],r['site'],r['id'],r['classification'],r['is_sequence_repeat'],run_path(r['reward_dir']),run_path(r['report_path']),rel(d,OUT/'passing-index.tsv')])
    with (OUT/'passing-results.tsv').open('w',newline='') as f:
        fields=['number','target','site','id','classification','sequence_repeat','exact_structure_repeat','new_structure_same_sequence','sequence','route']+METRICS+['reward_dir','report_path','request_path','metrics_path','design_snapshot_path','af3_input_path']
        w=csv.DictWriter(f,fieldnames=fields,delimiter='\t'); w.writeheader()
        for i,r in enumerate(rows,1):
            o=candidate_observation(r)
            row={k:r.get(k,'') for k in fields}
            row.update(number=i,route=route_label(route_key(r['target'],r['reward_dir'])),sequence=r['sequence'])
            row.update({m:o['checks'][m].get('value') for m in METRICS})
            for k in ['reward_dir','report_path','request_path','metrics_path','design_snapshot_path','af3_input_path']:
                row[k]=run_path(r[k])
            w.writerow(row)
    readme=OUT/'README.md'
    readme.write_text("""# Kangti reward 通过结果与 workflow 复核包

这是给生物专家复核的只读资料包。

## 口径

- 本包收录 41 条完整 15 项 reward 通过评价行。
- 按 site–序列去重后为 34 个组合：33 个非登记参考候选和 1 个输入参考。
- 通过记录集中在 ARC-NL（32 行）、CEP164-NTD（8 行）和 HSA-D2（1 行）。
- `reward` 是结构筛选协议，不是实验结合/亲和力分类器。HSA-D2 通过候选还存在额外 seed 不稳定性。

## 阅读顺序

1. [passing-index.md](passing-index.md)：41 条记录总索引。
2. [workflows/](workflows/)：通过路线和失败案例路线的靶点专属说明。
3. [candidates/](candidates/)：每条通过评价一份 Markdown 卡片，含序列、15 项指标、设计路径和原始产物链接。
4. [failure-index.md](failure-index.md) 与 [failures/](failures/)：6 个失败/近通过案例。
5. `passing-index.tsv`：简要索引；`passing-results.tsv`：含序列和全部 15 项指标，便于后续表格、统计或导入分析。

## 重要解释

每次正式 `reward` 内部都会执行 ANARCII 编号、fresh AF3、ipSAE、PyRosetta/几何指标和 15 项门槛；不能默认所有候选都有独立的外部 `predict` 调用。文档中明确区分了实际记录和根据记录归纳的 workflow。

原始 run、结构、序列、AF3 结果和 reward 报告均保留在上级 `runs/` 目录中，卡片中的链接指向这些文件。
""")
    print(f"generated {len(rows)} passing docs and {len(failures)} failure docs under {OUT}")


if __name__ == '__main__':
    main()
