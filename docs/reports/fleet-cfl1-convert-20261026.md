# Fleet cfl1 · convert (near-miss conversion) · 2026-10-26

## Hypothesis / frame
Near-miss conversion axis: the cfl1 prior card lists 14/15 near-misses that fail only `percent_interface_cdr` (pic) on P1
(TAVGYPY pic 0.48; VAVGTSF, VAVGQSL pic 0.478) plus older B12-framework near-misses with interface_hydrophobicity=44.44 (VVVGREL).
Decomposition of the AF3->Rosetta relaxed P1 poses (`runs/20261026-fleet-cfl1-convert/scripts/interface_decomp.py`) showed the pic denominator is a fixed
non-CDR interface (L46-E47-W49-A50 core + A59 rim + 31-33 at 4 A) and the numerator is 2-3 editable side chains
(97/98/100) - so pic is movable but always near the boundary.
Design principle used (leakage-free): build only on the AF3-shape parent pose (relaxed prediction of TAVGYPY/VAVGQPQ)
with lab `design` (mutations only, backbone unchanged) so the edit rate reaches the measured agreement walls.

## Experiments (all closed)
| exp | what | n | pass | evidence |
|---|---|---|---|---|
| E1 | single probe VTLESGL (explicit V2 traj2 T-A-G-L-E-S + G-L lip) | 1 | 1 (pic 0.50 = boundary, hyd 50.0) | pass proves pic is clearable by a CDR3 edit |
| E2 | near-miss edits 96-102 on the same frame | 12 | 2 (Y2 VTLYSGL pic .565; I2 VTLISGL pic .52) | tip-99 is the selector; 102->W/F/K, 97/98 shift collapse |
| E3 | tip-99 mechanism (W/H/C99, 101/102) | 8 | 1 (Y102I VTLYSGI pic .60, verify .776 strong) | 'any ring at 99' falsified; C99/N99 pic near-misses |
| E4 | share-pose conversion test (framework ship 14/15 VGAEYEGEG on its own AF3 pose) | 1 | 0 (pic .619 PASS, fails shape_comp) | pose-share drives pic |
| E5 | near-miss windows on the share-0.357 framework pose | 8 | 1 (VAVGGRF pic .571, verify .801 strong; sc 5.60 edge) | VAVG-prefix required; engineering is the new wall |

Seed origin was not re-run: prior card + V2/V4 logs already show the transferred B12 seed fails Stage-I (ipSAE 0.014, ipTM 0.31).

## Audit (`lab audit --history-root /data/fenyiliu/kangti/runs`)
- pass rate 5/31 = **16.1%** (fresh 5/5)
- effective independent: **2.79** (CDR3 level) / **1.25** (full sequence)
- polish: one-shot share **1.0**, lineage depth 0 (no heir lineage inside this ship; all passes are first-shot)
- Stage-I survival 29% (22/31 short-circuited), failed rules ipsae 22, pdockq2 20, interface_ptm 20
- 4.15 fresh passes / GPU-hour (4338 s reward GPU)

## Conclusion
A P1 pic-wall 14/15 can be converted (probe pic 0.50, batch pic 0.52-0.565), but the conversion yield (5/31 = 16%,
effective 2.8/1.25) is not higher than ordinary CDR3 sampling on the same frame. The useful mechanism is a narrow
AF3-supported CDR3 currency: VTL96-98 + tip-99 (Y/I) + G101 + I/L102; hyd and pic both move with the same side chain
so passes sit at small margins (pic 0.50-0.57, hyd 40-44). On higher-share poses (framework ship) pic clears robustly
but engineering (sc_rmsd 5.6-6.5) becomes the wall. All of this is structural screening (AF3 + Rosetta), not
experimental binding evidence.

## Next
1. Take Y2/VTLYSGL and Y102I/VTLYSGI (P1 frame, pic 0.565/0.60, hyd 43.5/40, sc_rmsd 1.8) as the two best
   candidates for wet-lab priority; they clear pic with margin and keep low sc_rmsd.
2. Do not spend another round on 'pic-only' edits - the wall is solved in two directions; the affordable wall is
   Stage-I niche (only VAVG/VTL prefixes survive on P1 and framework).
3. For shape_comp near-misses, measure sc_rmsd before re-designing on a foreign pose; VGAEYEGEG x pose re-design
   moved pic +0.04 but broke shape (2.0 -> 4.0).
