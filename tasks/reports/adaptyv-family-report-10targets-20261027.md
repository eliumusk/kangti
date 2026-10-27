# Adaptyv 目标内排序（Phase 1：10 个有正例靶点）

预注册判据：stable = pooled mean ≥0.65 且 CI 下限 >0.55 且 ≥8/10 靶点方向 >0.5；reversed = pooled ≤0.5 或 ≥6/10 靶点 <0.5；其余为 ambiguous。

## 逐靶点

| 靶点 | pos | neg | family | AUC(pos vs neg) | mean pos pct | top-3 precision | 方向 |
|---|---:|---:|---|---:|---:|---:|---|
| `IL-7RA` | 7 | 8 | af3 | 0.679 | 0.679 | 0.67 | positive |
| `IL-7RA` | 7 | 8 | physical | 0.482 | 0.482 | 0.00 | negative |
| `IL-7RA` | 7 | 8 | epitope | 0.714 | 0.714 | 1.00 | positive |
| `Insulin` | 4 | 11 | af3 | 0.364 | 0.364 | 0.33 | negative |
| `Insulin` | 4 | 11 | physical | 0.614 | 0.614 | 0.33 | positive |
| `Insulin` | 4 | 11 | epitope | 0.602 | 0.602 | 0.33 | positive |
| `PDGFR` | 6 | 4 | af3 | 0.583 | 0.583 | 0.67 | positive |
| `PDGFR` | 6 | 4 | physical | 0.792 | 0.792 | 0.67 | positive |
| `PDGFR` | 6 | 4 | epitope | 0.500 | 0.500 | 0.67 | flat |
| `hnmt` | 1 | 13 | af3 | 0.462 | 0.462 | 0.00 | negative |
| `hnmt` | 1 | 13 | physical | 0.769 | 0.769 | 0.00 | positive |
| `hnmt` | 1 | 13 | epitope | 0.385 | 0.385 | 0.00 | negative |
| `idi2` | 1 | 13 | af3 | 1.000 | 1.000 | 0.33 | positive |
| `idi2` | 1 | 13 | physical | 1.000 | 1.000 | 0.33 | positive |
| `idi2` | 1 | 13 | epitope | 1.000 | 1.000 | 0.33 | positive |
| `mzb1` | 1 | 14 | af3 | 0.143 | 0.143 | 0.00 | negative |
| `mzb1` | 1 | 14 | physical | 0.393 | 0.393 | 0.00 | negative |
| `mzb1` | 1 | 14 | epitope | 0.679 | 0.679 | 0.00 | positive |
| `pdl1` | 6 | 9 | af3 | 0.870 | 0.870 | 1.00 | positive |
| `pdl1` | 6 | 9 | physical | 0.481 | 0.481 | 0.33 | negative |
| `pdl1` | 6 | 9 | epitope | 0.611 | 0.611 | 0.33 | positive |
| `phhy` | 1 | 4 | af3 | 0.000 | 0.000 | 0.00 | negative |
| `phhy` | 1 | 4 | physical | 0.250 | 0.250 | 0.00 | negative |
| `phhy` | 1 | 4 | epitope | 0.875 | 0.875 | 0.33 | positive |
| `pmvk` | 8 | 6 | af3 | 0.333 | 0.333 | 0.33 | negative |
| `pmvk` | 8 | 6 | physical | 0.510 | 0.510 | 0.67 | positive |
| `pmvk` | 8 | 6 | epitope | 0.354 | 0.354 | 0.67 | negative |
| `rfk` | 2 | 12 | af3 | 0.708 | 0.708 | 0.33 | positive |
| `rfk` | 2 | 12 | physical | 0.729 | 0.729 | 0.33 | positive |
| `rfk` | 2 | 12 | epitope | 0.375 | 0.375 | 0.00 | negative |

## 10 靶点 sign consistency / pooled

| family | positives | pooled mean pos pct | 95% CI | positives >0.5 | sign p | targets >0.5 | verdict |
|---|---:|---:|---|---:|---:|---:|---|
| af3 | 37 | 0.557 | [0.445, 0.665] | 20/37 | 0.743 | 5/10 | **ambiguous** |
| physical | 37 | 0.579 | [0.493, 0.667] | 22/37 | 0.324 | 6/10 | **ambiguous** |
| epitope | 37 | 0.557 | [0.455, 0.656] | 19/37 | 1.000 | 6/10 | **ambiguous** |

## 单特征（same within-target percentile）

| feature | pooled mean pos pct | n |
|---|---:|---:|
| `ipsae` | 0.569 | 37 |
| `external_iptm` | 0.574 | 37 |
| `pdockq2` | 0.548 | 37 |
| `external_pae` | 0.588 | 37 |
| `interface_shape_comp` | 0.603 | 37 |
| `interface_hbonds` | 0.523 | 37 |
| `percent_interface_cdr` | 0.560 | 37 |
| `cdr3_hotspot_contacts` | 0.542 | 37 |
| `binder_near_hotspot` | 0.485 | 37 |
