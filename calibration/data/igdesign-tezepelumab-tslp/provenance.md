# IgDesign Tezepelumab-TSLP 数据来源

- 数据集：IgDesign 实验验证集，Tezepelumab-TSLP 体系 176 条（SPR 二元标签 Binder + KD(nM)）。
- 论文：Shanehsazzadeh et al., "IgDesign: In vitro validated antibody design against multiple therapeutic antigens using inverse folding", bioRxiv 2023.12.08.570889, https://www.biorxiv.org/content/10.1101/2023.12.08.570889.full
- 分发仓库：AbSciBio/igdesign，文件 `data/Tezepelumab-TSLP.csv`
  - https://github.com/AbSciBio/igdesign/blob/main/data/Tezepelumab-TSLP.csv
- 许可：MIT（仓库根 LICENSE，本目录留存副本 `LICENSE`）。
- 本目录文件（2026-10-08 经 GitHub contents API 下载；raw.githubusercontent.com 在本机网络下超时）：
  - `Tezepelumab-TSLP.csv`（176 行；关键列：Method、HCDRs Designed、HCDR1/2/3、KD (nM)、Binder）。
  - `5J13.pdb`：参考复合物实验结构，RCSB PDB 5J13，"Structural basis for TSLP antagonism by the therapeutic antibody Tezepelumab (MEDI9929 / AMG-157)"，https://files.rcsb.org/download/5J13.pdb 。链组成：A = TSLP（109 aa，构建体删除 127–131 RRKRK）；B = 轻链（lambda）；C = 重链 Fab（VH+CH1）。
  - `LICENSE` / `igdesign-README.md`：许可与仓库说明。

## 数据格式要点（转换依据）

- CSV **只给 HCDR1/2/3 字符串**，不给完整 VH/VL。框架区需从参考抗体（Tezepelumab，5J13 C 链 VH 段）重建。
- 经验证（`calibration/panel-prep/convert.py` 内置自检）：CSV 的 HCDR 定义与 IMGT 跨度 27–38 / 56–65 / 105–117 完全一致——5J13 VH 经 ANARCII 2.0.8 IMGT 编号后，这三个跨度的残基字符串与 CSV 中 Positive Control 行的 HCDR1=`GFTFRTYG`、HCDR2=`IWYDGSNK`、HCDR3=`ARAPQWELVHEAFDI` 逐字相等，且按跨度拼接可逐字还原参考 VH（122 aa）。
- 标签语义：Binder=True/False 来自 SPR；阴性是"设计失败"语义，不是天然阴性。Binder 115 条 / 非 binder 61 条。
- 数据怪癖（记录备查）：1 条 SAbDab 来源行 `HCDR3=AREPPLFYSSWSLDN` 标 Binder=False 但带 KD=0.203 nM，与"非 binder 无 KD"的常规行不一致，正式抽样时应人工核对此行来源。
- 体系标签是在**完整 IgG/Fab** 上测的；本项目 reward 的 B 链是单域抗体（单 IMGT 重链域）。B 层用重建的 VH 单域评分是近似，结论不能外推为 Fab 水平的判别力。
