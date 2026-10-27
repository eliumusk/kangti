# Agent-Guided De Novo Design of Nanobody Binders Against a Novel Cancer Target

- **作者**：Yue Zhao, Melih Yilmaz, Edward Lee, Chuanyui Teh, Lan Guo, Kemal Sonmez,
  Luca Giancardo, Gordon Trang, Fangda Xu, Madelyn Espinosa-Cotton, Nai-Kong V. Cheung,
  Jiwon Kim, Xinyun (Nina) Cheng
- **机构**：Amazon Web Services (Applied AI Solutions, Life Sciences) / Memorial Sloan
  Kettering Cancer Center
- **DOI**：`10.64898/2026.04.13.717816`
- **bioRxiv posted**：2026-04-17；**license**：CC-BY 4.0
- **会议**：ICML 2026 Workshop: Generative and Agentic AI for Biology（Spotlight）
- **本目录文件**：
  - `paper.pdf`：作者版全文（Amazon Science CDN；15 MB）
  - `paper.txt`：`pdftotext` 抽取的全文（便于 grep）
  - `icml-slides.pdf`：ICML workshop slides（1 页）
  - `biorxiv-metadata.json`：bioRxiv API 元数据/摘要
  - `README.md`：本文件（元数据 + 关键结果）
  - `lessons.md`：对我们的具体启发与第一性原理讨论

**获取说明**：bioRxiv 页面被 Cloudflare 429 挡住；全文 PDF 从 Amazon Science
CDN 取得（同一作者版）。引用时请以 DOI / bioRxiv 版本为准。

## 摘要（原文）

> Therapeutic antibody discovery remains slow and resource-intensive, with traditional
> methods providing limited control over epitope selection. We present a workflow for de
> novo nanobody design applied to a novel Desmoplastic Small Round Cell Tumor target
> encompassing four stages: (1) epitope identification guided by our hotspot
> recommendation agent using physical chemistry-based structure and sequence analysis
> tools with two curated databases (IEDB, PFAM), (2) de novo nanobody generation using
> three independent methods (RFantibody, IgGM, mBER) across multiple predicted antigen
> structures and nanobody frameworks, (3) multi-metric scoring including structural
> metrics from folding models, and in silico binding affinity from our sequence-based
> predictor, (4) high-throughput yeast surface display (YSD) screening followed by
> surface plasmon resonance (SPR) characterization of the specific binders. We generated
> 288,000 nanobody designs spanning eight target epitope regions and three variable
> domains of heavy chain-only antibody (VHH) frameworks. Multi-objective Pareto filtering
> with our candidate selection agent yielded 100,000 candidates for YSD screening with
> fluorescence-activated cell sorting (FACS). Of 116 enriched candidates advanced to SPR
> characterization, 46/116 (39.7%) produced reliable kinetic fits with Rmax ≥ 30 RU,
> yielding KD values from 0.66 nM to 305 nM (median 31.7 nM). These results show that an
> agent-guided computational workflow can design nanomolar to sub-nanomolar nanobody
> binders against a novel target without experimental structure or prior antibody
> information.

## 关键结果（正文/slides）

| 项 | 数值 |
|---|---|
| 靶点 | 新 DSRCT 靶点；无实验结构、无既有抗体 |
| 表位 | hotspot agent 提出 **8 个**区域 |
| 生成器 | RFantibody / IgGM / mBER（3 个独立方法，序列集非重叠） |
| VHH framework | 3 个；CDR3 长度 4–13 |
| 抗原构象 | 5 个预测结构（AF2、Boltz-2、Boltz-2 potential-guided、Chai-1、IntelliFold） |
| 设计量 | **288,000** |
| 计算筛选 | Pareto（5 目标）→ **100,000** 进 YSD |
| YSD | 2 轮 FACS；酵母表达率 90.6% |
| SPR | 116 条；**46/116（39.7%）** Rmax≥30 RU |
| KD | 0.66–305 nM；中位 **31.7 nM**；另有 29 条低 Rmax、14 条 sub-nM（暂定） |
| 框架偏置 | **Framework B 占 45/46 个高信号 binder**；3 个框架里只有 2 个出 binder |
| 表位偏置 | 8 个 hotspot 组都有 binder；B/F/G 在最低 KD 中富集；热点在结构上部分重叠 |

## Pipeline（正文）

1. **Hotspot Recommendation Agent**：LLM 编排 **7 个确定性生信工具** + IEDB/PFAM 两个数据库：
   - Unique Regions Analyzer（与 negative targets 比对，排除共享表位）
   - IEDB epitope search（MMseqs2，短表位 E-value 调参）
   - PFAM domain annotation（MMseqs2 替代 InterPro/HMMer3，>10 min → <1 min）
   - SASA（复合物输入先移除抗体链，否则真实界面被遮挡）
   - Secondary structure（helix/sheet/coil）
   - Hydrophobicity profiling
   - Interface analyzer（有复合物时用；本研究无复合物，未用）
   - 验证：SAbDab test n=320（70% identity 聚类去冗余）+ curated holdout n=76；
     top-5 区域命中率 **~80%**。
2. **Generation**：3 个生成器 × 8 hotspots × 3 frameworks × 5 抗原构象 × CDR3 长度 ×
   多随机种子 = 288K。
3. **Scoring / Candidate Selection**：
   - 5 个目标：CDR-antigen min distance（反向）、MochiBind 预测亲和力（反向）、
     protein ipTM、complex ipLDDT、nanobody avg pLDDT；
   - **Pareto ranks（ENS）**，不用加权和；取前 9 个 Pareto rank + rank 10 随机采样
     到 100K；
   - MochiBind：AWS 自研、ESM-2 embedding + pairwise head、sequence-only；
     稿件在审；论文称在 out-of-distribution 未见抗体-抗原对上优于结构代理。
   - Developability：LAP 风格的 liability 检查（N-glycosylation、deamidation、
     fragmentation、oxidation、isomerization、Cys 等），red flag 过滤。
4. **Wet screen**：YSD 2 轮 FACS → 116 条 SPR；同时测 TfR1 无关抗原，
   116 条全部无交叉结合；表达中位 184 mg/L。

## 论文自己承认的限制

- **in-silico folding metrics 与 binding 相关性弱**（slides takeaway；正文说
  “filtering remains a challenge”，median vs top-percentile 可能给出不同结论）。
- 设计与 Boltz-2 共享 PDB 训练数据，hotspot adherence 不是完全独立验证。
- SPR 确认 binding，但不确认 epitope；实验 epitope mapping 未做。
- 46 个高信号 binder 分到 5 个结构预测模型/3 个生成器/8 个 hotspot，每组 n 很小，
  统计功效不足。
- 单靶点、单项目；不能外推为“通用 de novo 平台命中率”。

## 引用

- bioRxiv: https://www.biorxiv.org/content/10.64898/2026.04.13.717816v1
- DOI: https://doi.org/10.64898/2026.04.13.717816
- ICML: https://icml.cc/virtual/2026/70825
- Slides: https://icml.cc/media/icml-2026/Slides/70825.pdf
- Amazon Science: https://www.amazon.science/publications/agent-guided-de-novo-design-of-nanobody-binders-against-a-novel-cancer-target
