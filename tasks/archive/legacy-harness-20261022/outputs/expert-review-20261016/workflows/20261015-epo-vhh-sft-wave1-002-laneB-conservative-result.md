# Lane B (conservative optimisation, EPO VHH) — result

Run `runs/20261015-epo-vhh-sft-wave1-002` · work dir `workers/laneB-conservative/` · historical runs read-only.
Scoring = fresh AF3 + ipSAE + PyRosetta geometry, 15 hard AND gates (`src/biology/reward.json`).
**These are model/structural screening results, not experimental binding evidence.** This construct has no
experimental binding data, so untested candidates are not experimental negatives.

Final state (2026-10-15 ~12:10 UTC, after the wave-6 batch): **72 `tools.py design` structures, 71 measured
candidates, 7 × 15/15**. All tables below are regenerated from the raw `reward-*/` outputs by
`scripts/aggregate_laneB.py` → `scripts/tolerance_map.py` → `scripts/make_result_tables.py`; no number in this
file was hand-edited after wave 6.

## 1. Headline — seven 15/15 candidates

All are single/double conservative hydrophobic substitutions on the historical 14/15 near-pass **R1**
(`d01_spec-epo-denovo_31`, BoltzGen de novo). Official `status = "pass"`, `failed_rules = []`,
`unavailable_rules = []`, no short-circuit (see the audit in §5).

| candidate | change vs R1 | reward dir | sc_rmsd | ipTM | pTM | PAE | ipSAE | pDockQ2 | %CDR | cdr3 | shape | hbonds | surf_hyd | **iHyd** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `lB-R1-T56V` | T56V | `reward-r1-wave2a` | 4.14 | 0.84 | 0.87 | 5.50 | 0.6913 | 0.8166 | 0.7727 | 7 | 0.70 | 13 | 0.32 | **45.45** |
| `lB-R1-D60V` | D60V | `reward-r1-wave2a` | 3.64 | 0.84 | 0.87 | 5.47 | 0.6979 | 0.7905 | 0.7727 | 7 | 0.66 | 10 | 0.34 | **45.45** |
| `lB-R1-T103V` | T103V | `reward-r1-wave2a` | 4.30 | 0.82 | 0.86 | 5.71 | 0.6534 | 0.7827 | 0.7727 | 7 | 0.73 | 10 | 0.34 | **45.45** |
| `lB-R1-T56V-S30A` | T56V+S30A | `reward-r1-wave3a` | 3.96 | 0.85 | 0.87 | 5.54 | 0.6875 | 0.8169 | 0.80 | 7 | 0.74 | 13 | 0.34 | **45.00** |
| `lB-R1-T56V-D60V` | T56V+D60V | `reward-r1-wave4` | 3.83 | 0.82 | 0.86 | 5.69 | 0.6492 | 0.7627 | 0.7727 | 7 | 0.70 | 9 | 0.33 | **50.00** |
| `lB-R1-D60V-S97V` | D60V+S97V | `reward-r1-wave5` | 3.75 | 0.85 | 0.87 | 5.42 | 0.7158 | 0.8233 | 0.7826 | 7 | 0.71 | 11 | 0.35 | **47.83** |
| `lB-R1-S30A-T103V` | S30A+T103V | `reward-r1-wave6` | 4.19 | 0.84 | 0.87 | 5.50 | 0.6865 | 0.8048 | 0.7619 | 7 | 0.72 | 10 | 0.35 | **52.38** |

`lB-R1-S30A-T103V` (wave 6, added after the previous write-up) is the seventh pass and repeats the
"polar interface residue → valine" recipe on a second position pair; `lB-R1-D60V-S97V` is the strongest overall
(best ipTM 0.85, ipSAE 0.7158, pDockQ2 0.8233 of the family), `lB-R1-D60V` has the best `sc_rmsd` (3.64 Å) and
`lB-R1-S30A-T103V` the largest hydrophobic margin (11/21 = 52.38 %, 7.4 pp above the gate).
All seven keep `clashes` 0, `binder_near_hotspot` True, `cdr3_hotspot_contacts` 7, `sc_rmsd` 3.64–4.30 Å,
`%CDR` 0.76–0.80 and `surface_hydrophobicity` 0.32–0.35.
Full 15-column dumps: `result-tables.md`, `ledger-results.tsv`.

## 2. Provenance (design artefacts precede their scoring)

- **Start candidate R1** (read-only historical reuse): design
  `/data/fenyiliu/kangti/runs/20261013-epo-vhh-panel2-001/workers/gen-boltzgen/designs/d01_spec-epo-denovo_31.pdb`
  (BoltzGen `gen-d01`, `intermediate_designs_inverse_folded/spec-epo-denovo_31.cif`), copied to
  `inputs/R1_d01_spec-epo-denovo_31.design.pdb`; historical metrics in `workers/gen-boltzgen/reward-13/`
  (sc_rmsd 4.10, ipTM 0.84, iHyd 40.91, %CDR 0.7727 — its only failure).
- **My designs** = `tools.py design` (PyRosetta `mutate_residue` + 6 Å repack, equal length, backbone untouched):
  `designs/<id>/design.pdb` + `designs/<id>/design.design.json` (72 directories). Ledger `ledger-designs.json` maps
  every id to its source candidate, cumulative `mutations_vs_R1` and structure path; batch specs
  `batches/spec_*.json`, per-candidate JSON `batches/batch-*.json`.
- **Wave-6 timing example** (`lB-R1-S30A-T103V`): `designs/lB-R1-S30A-T103V/design.pdb` written 11:55:10 UTC,
  `reward-r1-wave6/request.json` 11:55:52 UTC, first reward call 12:01:41 UTC — the design existed before its
  scoring. The same ordering holds for the other four wave-6 designs.
- **Rewards**: `reward-*/reward-report.json` (per-rule checks), `reward-*/metrics.json`,
  `reward-*/candidates/<id>/{design.pdb,prediction.pdb,numbering.json,geometry/,ipsae/,af3/}`,
  `reward-*/attempt-NN/call.json`. No AF3 prediction was ever used as a design structure (audited, §5).

## 3. Complete tolerance map of R1's interface (all 13 non-hydrophobic interface positions)

`mutant: ipTM / ipSAE / iHyd / gates` (`tolerance-map.json`, regenerated from the measured ledger).
R1 wild-type interface = 22 residues, 9 hydrophobic → iHyd 40.91; gate = ≥ 45.

```
 30 S  A: 0.84/0.687935/40.91/14 | V: 0.62/0.302339/–/3
 31 D  A: 0.21/0.0/–/0 | V: 0.19/0.0/–/1
 54 S  A: 0.84/0.689756/38.1/14 | V: 0.77/0.532778/–/5
 55 T  I: 0.1/0.0/–/0 | V: 0.07/0.0/–/0
 56 T  A: 0.85/0.702159/40.0/14 | I: 0.8/0.598751/–/5 | L: 0.84/0.676404/39.13/14 | M: 0.82/0.644749/40.0/14 | V: 0.84/0.6913/45.45/15
 60 D  A: 0.78/0.598204/–/5 | I: 0.1/0.0/–/0 | L: 0.1/0.0/–/0 | V: 0.84/0.697909/45.45/15
 63 E  A: 0.14/0.0/–/0 | L: 0.09/0.0/–/0 | V: 0.15/0.0/–/0
 97 S  A: 0.49/0.012749/–/1 | V: 0.84/0.661766/43.48/14
100 T  I: 0.5/0.098793/–/1 | V: 0.36/0.0/–/1
101 N  V: 0.33/0.0/–/1
103 T  I: 0.14/0.0/–/0 | L: 0.18/0.0/–/1 | V: 0.82/0.653367/45.45/15
104 D  V: 0.12/0.0/–/0
107 D  V: 0.09/0.0/–/1
```

13 positions × 30 measured single substitutions; the full pair/triple panel is the "R1 multi-mutation variants"
table in `result-tables.md` (23 measured of 35 designed).

Pairs tested, passing: `T56V+S30A` 15/15 · `T56V+D60V` 15/15 · `D60V+S97V` 15/15 · `S30A+T103V` 15/15.
Pairs/triples tested, failing (19, ipTM 0.10–0.74, none reaches 15/15): `T56V+D104V` 0.74 · `T56V+T103V` 0.71 ·
`T56V+D60V+S30A` 0.51 · `T56V+E63A` 0.45 · `T55V+T100V+S54A` 0.43 · `T55V+S54A` 0.22 · `T56V+D107V` 0.21 ·
`T56V+S97A` 0.18 · `T56V+D60V+T103V` 0.17 · `T100V+S54A` 0.17 · `T56V+S54A` 0.16 · `S30A+S97V` 0.15 ·
`T56V+S97V` 0.15 · `T56V+D60A` 0.14 · `T56V+D31A` 0.10 · `T55V+T100V` 0.10 · `D60V+T103V` 0.10 ·
`S30A+D60V` 0.10 · `S30A+D60V+S97V` 0.10.

Interpretation: R1's confident interface is a **knife-edge sequence optimum**. Of the 30 single substitutions
measured on R1, 21 fail: 13 abolish the AF3 interface outright (ipTM 0.07–0.21; 10 land at 0/15 and 3 at 1/15),
4 more reach only 1/15 (T100V, T100I, N101V, S97A), one reaches 3/15 (S30V) and 3 hold the pose but miss `ipsae`
by a hair (S54V 0.533, D60A 0.598, T56I 0.599 → 5/15). Six more are 14/15 near passes that keep the pose and fail only `interface_hydrophobicity`
(S54A, S30A, T56A, T56L, T56M, S97V). Only 3 of 30 singles clear all 15 gates, and of 23 measured pair/triple
variants only 4 do — every second bulky edit collapses the interface (ipTM 0.10–0.74). The recipe that does
reproduce and compose is narrow: **hydrophobic (preferentially V) substitution of one polar interface residue,
optionally combined with the tolerated 30A edit**.
AF3's prediction is sequence-only (target MSA, empty binder MSA, seed 20260929 — the AF3 inputs were diffed
against the historical `af3/input.json`: the only difference is the binder point mutation), so all of this is a
real sequence effect, not a Rosetta repack artefact.

ProteinMPNN joint design on the same backbone (`sample-r1-mpnn-01`, positions 54/55/56/60/97/100/101/103/104/107,
T = 0.1) returned 9 unique sequences that **all** substitute D/E/N/Q in exactly those positions — the natural
sequence design wants a *more polar* interface, the opposite of the `interface_hydrophobicity ≥ 45` gate. That is
why conservative hand-selected hydrophobics (V), not MPNN, were the productive route; and why A/M/L at the same
positions (which keep the pose but re-shuffle the interface set) do not raise the fraction.

## 4. Arithmetic of the gate

`iHyd = 100 × (interface residues in ACFILMPVWY) / (interface residues)`, computed on the relaxed AF3 complex.
R1 = 9/22 = 40.91. Every passing edit converts non-hydrophobic interface residues into hydrophobic ones with the
interface set otherwise intact; the integer fraction is inferred from the reported percentage:

- `T56V`, `D60V`, `T103V` = 10/22 = 45.45 (56, 60 and 103 each also appear in at least one tolerated double:
  `T56V+S30A`, `T56V+D60V`, `D60V+S97V`, `S30A+T103V`),
- `T56V+S30A` = 9/20 = 45.00 (relative to T56V's 10/22 the interface shrinks by two residues, one of them
  hydrophobic),
- `T56V+D60V` = 11/22 = 50.00 (two hydrophobic conversions, interface set unchanged),
- `D60V+S97V` = 11/23 = 47.83 (one hydrophobic conversion, interface grows by one residue),
- `S30A+T103V` = 11/21 = 52.38 (largest margin: relative to T103V's 10/22 one polar interface residue leaves and
  30A contributes a hydrophobic contact).

Counter-examples are instructive: `S54A` = 8/21 = 38.10 (the mutation pushes the hydrophobic neighbours 58Y/59P
out of the interface), `S30A` alone = 9/22 = 40.91 and `S97V` = 10/23 = 43.48 (keep the pose, still below the
gate), `T56A/M` ≈ 40 % and `T56L` = 9/23 = 39.13 (the interface is re-shuffled), while the 13 interface-abolishing
singles (D31A, D31V, T55I, T55V, D60I, D60L, E63A, E63V, E63L, T103I, T103L, D104V, D107V) drop ipTM to
0.07–0.21 and never reach a geometry gate at all.

Single-point collapse list (n_passed ≤ 5): `T55V` 0.07, `T55I` 0.10, `T103I` 0.14, `E63A` 0.14, `E63V` 0.15,
`E63L` 0.09, `D104V` 0.12, `D107V` 0.09, `D60I` 0.10, `D60L` 0.10, `D31A` 0.21, `D31V` 0.19, `T100I` 0.50,
`T100V` 0.36, `N101V` 0.33, `S97A` 0.49, `T103L` 0.18, `S30V` 0.62, `S54V` 0.77, `D60A` 0.78, `T56I` 0.80
(ipTM values; the last four fail only `ipsae`-type gates).

## 5. Candidate ledger

- 72 `tools.py design` structures in `designs/` (= 72 entries in `ledger-designs.json`): 31 R1 single mutants,
  31 R1 doubles, 4 R1 triples, 6 R2-probe designs. One single, `designs/R1_T55V/`, carries a stale directory
  name: its own `design.design.json` and ledger entry both record `T56V`, its sequence is identical to the
  15/15 `lB-R1-T56V` and it was never submitted (it was the first attempt at that substitution; the scored
  `lB-R1-T56V` is a separately produced, byte-different design of the same sequence).
- 71 measured candidates, aggregated in `ledger-results.tsv` / `ledger-results.json` / `result-tables.md`:
  **7 × 15/15, 8 × 14/15 (6 R1 + 2 R2), 1 × 13/15 (R2), 4 × 5/15, 2 × 3/15, 23 × 1/15, 26 × 0/15**; every
  non-pass records its `failed_rules`.
- Provenance audit `scripts/verify_provenance.py` (re-run 2026-10-15 12:0x UTC): **83 batch entries checked
  (71 scored + 12 designed but never submitted), 71 scored candidates found in `reward-*/`, 0 problems.**
  It asserts: every `structure_file` exists; it is either a `tools.py design` output (adjacent
  `design.design.json` whose `sequence` matches the submitted one) or a `designs-hist/` BoltzGen copy whose
  sha256 matches `provenance.json`; the PDB chain A/B sequences equal the target/candidate sequences; no path
  contains `prediction` or `/af3/`; the `design.pdb` copied into `reward-*/candidates/<id>/` is byte-identical
  (sha256) to the submitted `structure_file`; each design's mtime is not later than the reward request that
  scored it; and every scored id appears in a `batches/batch-*.json`.
- Pass audit `scripts/pass_audit.py` (new, run 2026-10-15 12:0x UTC): for every `status == "pass"` candidate all
  15 named checks have `status == "pass"`, `failed_rules` and `unavailable_rules` are empty, nothing is
  short-circuited, no `pending_candidates` remain and `complete_batch` is true — **7/7 clean, 0 problems**. It
  also cross-checks `workers/coordinator/all_results.tsv` (93 measured rows run-wide = 71 lane B + 22 lane A):
  the same 7 ids are the only rows with `n_passed = 15`.
- Historical reuse, clearly flagged: R1 itself, plus `designs-hist/` = copies of all 40 BoltzGen
  `d01_spec-epo-denovo_*` designs (30 of them previously unscored) with `provenance.json`
  (source path, sha256, `previously_scored`).
- Regeneration recipe (all idempotent, all reading only lane-local artefacts): `python3 scripts/aggregate_laneB.py`
  → `ledger-results.tsv/.json`; `python3 scripts/tolerance_map.py` → `tolerance-map.json`;
  `python3 scripts/make_result_tables.py` → `result-tables.md`; then `scripts/verify_provenance.py` and
  `scripts/pass_audit.py` for the two audits.

## 6. Negative and secondary lines (honest record)

- **BoltzGen sibling sweep** (`reward-siblings-01`): 12 same-lineage, previously unscored designs selected by a
  design-pose proxy (iHyd/%CDR) — **all 12 fail at Stage I** (`ipTM` 0.09–0.41, `ipSAE` 0–0.014,
  `pDockQ2` 0.010–0.051, no `sc_rmsd` reported because the geometry stage was short-circuited).
  This is consistent with the historical 1/10 confident-pose rate in this family and says R1 is a rare draw, not a
  family property. Proxies: `designs-hist/proxy_ranking.json`.
- **R2 line** (`s0-samples_design_8_dldesign_0`, historical 14/15, only `percent_interface_cdr` = 0.2667 failing):
  on the relaxed AF3 complex its interface is 30 residues, 15 hydrophobic (iHyd 50 ✓) with only 8 in CDR; the
  *design's own* interface is framework-dominated too (11/25 = 0.44). Reaching ≥ 0.5 would need the interface to
  shrink to ≤ 16 residues while all 8 CDR contacts survive, i.e. ≥ 14 of 22 non-CDR interface residues must leave —
  out of reach for equal-length conservative mutations; historically the two gates are anti-correlated in this
  lineage (every `sc_rmsd` < 6 member has %CDR 0.25–0.35; every %CDR ≥ 0.5 member has `sc_rmsd` ≥ 23).
  The 6-candidate probe (`reward-r2-probe`, `Q1A/Q39A/Q43A/E46A/Q112A/D64A`) was completed — it was interrupted
  once for priority and resumed in `attempt-02` with the same candidate file and output directory (documented
  resume semantics). Results confirm the arithmetic: the best two are the framework-polarity edits
  `lB-R2-Q43A` and `lB-R2-E46A`, both **14/15**, keeping the pose (ipTM 0.83/0.85, sc_rmsd 4.80/4.76) and failing
  only `percent_interface_cdr` at **%CDR 0.375 / 0.333**; `lB-R2-Q112A` is 13/15 (%CDR 0.40 plus
  `surface_hydrophobicity` 0.41); `lB-R2-Q1A` kept the pose (ipTM 0.80) but failed `ipSAE` 0.564; `lB-R2-Q39A`
  and `lB-R2-D64A` are 1/15 Stage-I failures. **No conservative edit in this lineage gets %CDR above 0.40**, so
  the gate is blocked by the lineage's framework-dominated pose, not by the specific substitutions tried.
  Evidence: `diag/R2_relaxed.iface.json`, `diag/R2_design.iface.json`, `diag/R2_relaxed_pred.rosetta.json`.
- **R3 line** (`s0-samples_design_0_dldesign_0`, historical 13/15): fails `sc_rmsd` 46.27 — AF3 prefers a
  different pose for that design, which no sequence edit in this toolset can pull under 6 Å. Documented only
  (`diag/R3_reward0_prediction.iface.json`); no GPU batch spent, by the "don't crowd out the main line" rule.
- **Seed-backbone line (task B3)**: not run — the seed binder is an unrelated VHH2 rigid-body placement
  (`binding_evidence=false`, historical best 10/15 in that family).
- **Wave-2b batch designed but never submitted** (12 S54A doubles in `designs/`):
  one of them (`lB-R1-S54A-T56V`) is sequence-identical to the already-scored `lB-R1-T56V-S54A` (0/15), S54A
  itself is a dead end (14/15, iHyd 38.10) and every S54A double that was scored collapsed (0–1/15). Submitting
  the batch would have re-scored known-bad sequences and burned reward throughput, so it was dropped. The raw
  designs stay in `designs/` and are flagged in the provenance audit as "designed but never submitted".
- **Optional wave-7 top-up: not executed.** The machine was saturated by lane A at the time of writing
  (load average ≈ 17 on 4 cores, RFantibody RF2 + an AF3 prescreen running) and this pass is documentation
  alignment on an interrupted lane; the R1 tolerance map already covers all 13 non-hydrophobic interface
  positions with at least one substitution and the pair/triple space around the tolerated positions 30/56/60/97/103
  is measured, so no new measurement was required for the deliverable.
- **Infrastructure note**: GPU leases on `GPU-node003` were held by the other lane for most of the window
  (all 8 lock files busy while `nvidia-smi` showed GPUs mostly idle), so each reward call waited minutes for a
  lease; at most 2 of my reward streams ran concurrently.

## 7. Evidence index

- Tables: `result-tables.md`, `ledger-results.tsv`, `ledger-results.json`, `tolerance-map.json`
- Ledgers/sources: `ledger-designs.json`, `designs-hist/provenance.json`, `designs-hist/proxy_ranking.json`,
  `designs-hist/numbering.json`, `designs-hist/unscored_ids.json`, `batches/*.json`, `numbering*/<id>/numbering.json`
- Scripts: `scripts/aggregate_laneB.py`, `scripts/tolerance_map.py`, `scripts/make_result_tables.py`,
  `scripts/verify_provenance.py`, `scripts/pass_audit.py`, `scripts/iface.py`, `scripts/rosetta_proxy.py`,
  `scripts/run_designs.py`, `scripts/prescreen.py`, `scripts/make_batch.py`, `scripts/collect_designs.py`,
  `scripts/screen_hist.py`, `scripts/screen_hist2.py`, `scripts/hist_prescreen_epo.py`, `scripts/number_all.py`
- Diagnostics: `diag/R1_reward13_relaxed.iface.json` (reproduces R1 40.91/0.7727 exactly),
  `diag/R1_design.rosetta.json`, `diag/R1_relaxed_pred.rosetta.json`, `diag/R2_*.json`, `diag/R3_*.json`,
  `diag/hist_prescreen_d01_cif_all82.json`
- Reward runs: `reward-r1-wave1/`, `reward-r1-wave2a/`, `reward-r1-wave3a/`, `reward-r1-wave4/`,
  `reward-r1-wave5/`, `reward-r1-wave6/`, `reward-siblings-01/`, `reward-r2-probe/` (attempt-01 + attempt-02)
- Generative reuse: `designs-hist/` (BoltzGen), `inputs/`, `sample-r1-mpnn-01/result.json` (ProteinMPNN)
- Cross-lane aggregate used for the 93-row / 7-pass cross-check: `workers/coordinator/all_results.tsv`

## 8. Recommended next steps

1. Re-measure the **seven** passes under an independent AF3 seed / extra diffusion samples: the pinned protocol
   uses one seed and 2 samples, so robustness across sampling noise is untested (needs a protocol change, not a
   new candidate).
2. Port the recipe to a new lineage (a different scaffold or longer CDR3): build the per-position tolerance map
   first — Stage-I failures cost ~1 min each, so mapping 10 positions is cheap — then convert one interface
   polar residue to valine.
3. `percent_interface_cdr` on the RFantibody `s0/s1/s2` lineage should be attacked with new generations/poses,
   not with conservative mutation (best conservative result here: %CDR 0.40 vs the 0.5 gate).
4. If extra reward throughput becomes available, the unsubmitted wave-2b S54A doubles and additional
   30/56/60/97/103 combinations could be filled in to complete the pair/triple matrix; they are not expected to
   pass (`S54A` pairs collapse) and would only serve as tolerance-map data.
