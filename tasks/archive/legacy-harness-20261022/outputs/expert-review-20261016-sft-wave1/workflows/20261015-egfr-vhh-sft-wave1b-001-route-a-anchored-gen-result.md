# result.md — route A (anchored-gen), run `20261015-egfr-vhh-sft-wave1b-001`

Status: **final** (written per task-01 / task-02 / task-03; closes the lane).
All outputs live under `workers/route-a-anchored-gen/`. Owner: route-A subagent (no sub-delegation).
Authoritative machine-readable file: **`scores.tsv`** (223 scored ids).

> **Screening disclaimer.** Every number here is an **AF3 + PyRosetta structural screening score**
> (`/data/fenyiliu/kangti/src/biology/reward.json`, 15 boolean thresholds). **None of it is
> experimental binding evidence. This lane produced no experimental binding data.**
> "15/15" means "passes 15 structural thresholds", nothing more.

---

## 1. Headline numbers

| metric | value |
|---|---|
| candidates scored (unique ids) | **223** |
| `pass` (15/15) | **19** — 15 new + 4 lane-reuse |
| `fail_geometry` (all 15 rules measured, ≥1 fails) = true 14/15 | 13 |
| `fail_stage_i` (AF3 short-circuit; 9 geometry rules **never evaluated**) | 181 |
| `error` (pipeline could not measure) | 10 |

Failure frequency over all 223 rows: `ipsae` **181** · `external_iptm` 105 · `pdockq2` 85 ·
`external_ptm` 76 · `external_pae` 75 · `external_plddt` 18 · `interface_hydrophobicity` 10 ·
`interface_shape_comp` 7. (`clashes`, `surface_hydrophobicity`, `interface_hbonds`,
`binder_near_hotspot`, `cdr3_hotspot_contacts`, `percent_interface_cdr` never fail.)

**Scoring caveat (changed the round-1 count).** The reward tool **short-circuits at Stage I** the
moment an AF3 rule fails: such rows carry only the 6 AF3 metrics and the 9 geometry rules are
**never evaluated**, so "14/15" for them is an *upper bound*, not a measured value.
`scores.tsv` separates `fail_stage_i` (geometry unmeasured) from `fail_geometry` (all 15 measured).
An early collector in this lane wrongly treated missing geometry as "pass" and reported phantom
15/15s; the current collector (`scripts/build_scores.py`) does not. `ra-s042-103W`,
`ra-s042-109F`, `ra-s042-112F` are **not** 15/15 — they are `Sequence numbering failed` errors
that were never measured.

---

## 2. The 19 × 15/15 (id, sc_rmsd, ipsae, interface_hydrophobicity, new/reuse)

| id | sc_rmsd | ipsae | iface_hydro | shape_comp | iptm | pdockq2 | new/reuse |
|---|---|---|---|---|---|---|---|
| `gw100-16` | 5.08 | 0.68264 | 45.45 | 0.60 | 0.84 | 0.7292 | **new — pure generative** |
| `gw100-45` | 4.65 | 0.628311 | 50.0 | 0.67 | 0.83 | 0.6883 | **new — pure generative** |
| `gw100-55` | 5.04 | 0.661746 | 50.0 | 0.71 | 0.85 | 0.7270 | **new — pure generative** |
| `gw100-57` | 4.80 | 0.668024 | 47.06 | 0.66 | 0.84 | 0.7148 | **new — pure generative** |
| `gf-16-110Y` | 5.11 | 0.67095 | 50.0 | 0.73 | 0.84 | 0.7191 | new — repair (`gw100-16`+D110Y) |
| `gf-16-110F` | 4.87 | 0.698554 | 50.0 | 0.68 | 0.85 | 0.7141 | new — repair (`gw100-16`+D110F) |
| `gf-18-103G` | 4.81 | 0.606672 | 52.94 | 0.61 | 0.82 | 0.6406 | new — repair (`gw100-18`+N103G) |
| `g3-00` | 5.15 | 0.626186 | 55.56 | 0.71 | 0.81 | 0.6608 | new — repair (`gw100-00`+D103G) |
| `g3-45` | 5.10 | 0.651286 | 52.94 | 0.69 | 0.83 | 0.6764 | new — repair (`gw100-45`+D103G) |
| `g3-66` | 5.94 | 0.608480 | 47.06 | 0.64 | 0.83 | 0.7049 | new — repair (`gw100-66`+N103G) |
| `ra-s042-110E` | 2.27 | 0.724391 | 45.45 | 0.65 | 0.86 | 0.7526 | new — repair (S042+D110E) |
| `ra2-s042-102Y` | 3.15 | 0.701033 | 47.37 | 0.76 | 0.86 | 0.7757 | new — repair (S042+E102Y) |
| `ra2-s042-104W` | 2.18 | 0.715698 | 47.37 | 0.66 | 0.87 | 0.7528 | new — repair (S042+Y104W) |
| `ra5-s042-102Y-110E` | 2.92 | 0.627734 | 50.0 | 0.71 | 0.84 | 0.7092 | new — repair (S042+E102Y+D110E) |
| `ra9-s042-104W-102Y` | 3.62 | 0.750016 | 47.06 | 0.73 | 0.86 | 0.7855 | new — repair (S042+Y104W+E102Y) |
| `ra-s042-109Y` | 3.14 | 0.625217 | 47.62 | 0.65 | 0.81 | 0.5651 | REUSE — this lane, round-1 batch `reward-a1-b` |
| `ra-s042-109Y-110E` | 2.23 | 0.713626 | 47.37 | 0.66 | 0.86 | 0.7477 | REUSE — this lane, round-1 batch `reward-a1-1` |
| `ra-s042-109Y-110Y` | 3.25 | 0.611326 | 52.17 | 0.67 | 0.82 | 0.6528 | REUSE — this lane, round-1 batch `reward-a1-b` |
| `ra-s042-100Y-110Y` | 5.07 | 0.615048 | 50.0 | 0.62 | 0.82 | 0.6816 | REUSE — this lane, round-1 batch `reward-a1-b` |

**reuse provenance (checked, not assumed).** The 4 `REUSE` ids were first measured 15/15 in *this
lane's own round-1* batches (`reward-a1-1`, `reward-a1-b`) and are re-listed so the file is
self-contained. **None of the 19 sequences matches `workers/coordination/registry-15of15.tsv`**
(49 historical sequences from run `20261015-egfr-vhh-sft-wave1-002`) — verified both by exact
string equality of the full binder sequence and by sha256[:12]. So nothing here is a re-submission
of a historical design; "REUSE" = intra-lane carry-over of an already-scored sequence, kept honest.
All 19 are sequence-novel versus the historical registry.

---

## 3. Pure generative vs targeted repair

### 3a. Pure generative (`BoltzGen` anchored inverse folding, no repair)
**4 × 15/15**: `gw100-16` (0.683), `gw100-57` (0.668), `gw100-55` (0.662), `gw100-45` (0.628) —
all from the **same run** `gen-w100a` (design window **100..113** on the 042-lineage generative
scaffold, `--only_inverse_fold`, 96 samples → 48 unique sequences). All 48 were scored:
**4/48 = 8.3 % pass outright.** Pool `ipsae`: max 0.683, mean 0.451, median 0.494.

**This overturns the prior belief that the pure-generative ceiling is 14/15 (ipsae-blocked).**
On this scaffold the ceiling was a sampling artefact, not a hard limit.

### 3b. Targeted repair (1–2 residue changes on a validated parent)
**15 × 15/15** — 6 on the generative `gw100` scaffold, 9 on the anchored D29S/042 (S042) scaffold.

| parent class | repair | # 15/15 | ids |
|---|---|---|---|
| generative `gw100` | `D110Y` / `D110F` on `gw100-16` | 2 | `gf-16-110Y`, `gf-16-110F` |
| generative `gw100` | `103 → G` | 4 | `gf-18-103G`, `g3-00`, `g3-45`, `g3-66` |
| S042 anchored | single subs (`D110E`,`E102Y`,`Y104W`) | 3 | `ra-s042-110E`, `ra2-s042-102Y`, `ra2-s042-104W` |
| S042 anchored | double subs | 2 | `ra5-s042-102Y-110E`, `ra9-s042-104W-102Y` |
| S042 anchored | `S109Y` / `S109Y+D110E` / `S109Y+D110Y` / `A100Y+D110Y` | 4 | REUSE group (§2) |

**Proven single/double substitutions on S042** (`GLAAGEDYYGTTSDYDY`, CDR3 97–113):
passing singles `D110E`, `E102Y`, `S109Y`, `Y104W`; passing pairs `S109Y+D110E`,
`S109Y+D110Y`, `A100Y+D110Y`, `E102Y+D110E`, `Y104W+E102Y`.
**Toxic singles:** `112 → Y/W/F`, `103 → Y/F/W`; and most double-aromatic combinations collapse
`iptm` to 0.70–0.77 / `ipsae` to 0.37–0.45 — matching task-01's warning ("盲目补疏水打崩 ipTM").

---

## 4. `gw100-16` — the key single point (task-02 §2)

CDR3 97–113 = `GLAYGTGYYSTTSDYDY`. Full binder:
`QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNAKNTVDLQMNSLKPEDTAIYYCGLAYGTGYYSTTSDYDYWGEGTQVTV`
(sha256[:12] `ed334c93d837`).

**Versus its window-100 siblings.** Best of 48 measured: `ipsae` 0.683 vs pool median 0.494
(top ≈2 %). Its closest relatives and their outcomes:

| design | difference | ipsae | status |
|---|---|---|---|
| `gw100-16` | — | 0.683 | 15/15 |
| `gw100-21` | `G103N` | 0.622 | 14/15 (fails `iface_hydro` 42.86) |
| `gw100-18` | `T102N + G103N` | 0.556 | 14/15-upper |
| `gw100-09` | `G103N + D110Y` | 0.560 | 14/15-upper |
| `gf-16-110Y` | `+D110Y` | 0.671 | **15/15** |
| `gf-16-110F` | `+D110F` | 0.699 | **15/15** |
| `gf-18-103G` | `gw100-18 + N103G` | 0.607 | **15/15** |

**`103G` is a causal ipsae switch, not a correlation:** `gw100-18` (0.556) → `+N103G` = `gf-18-103G`
(0.607, 15/15); `gw100-09` (0.560) → `+N103G` = `gf-16-110Y` (0.671, 15/15); `gw100-16` itself
carries `G103` and has the pool's top `ipsae`. Residue-effect summary over the pool:
**103 = G** (mean 0.60 over the designs that carry it, vs 0.41–0.48 for N/D) ≫ 110 D ≳ Y > E;
102 T ≳ N.

**Is `gw100-16` reproducible, or statistical luck?** Margin over threshold = **+0.083**.
Two further independent BoltzGen runs on the **same window** (no fixed seed exists in `boltzgen`,
so sampling is stochastic): `gen-w100r2` (96 samples → 59 unique CDR3) and `gen-w100r3`
(96 samples) — `gw100-16` **absent from both**; the nearest neighbours are the `G103D` and `G103N`
single-substitution variants, which recur in every run. Cross-run overlap is large (e.g. 25/59 of
`w100r2` unique sequences also occur in `w100a`), i.e. the inverse-folding distribution is
**strongly concentrated** and the exact `GLAYGTGYYSTTSDYDY` draw appeared **once in ≈150–200
samples**. Conclusion: **not reproducible on demand, but not a one-off fluke** — the `ipsae`
margin (+0.083) is real and sits at the extreme upper tail of the generative distribution; the
`103G` repair reliably pushes good relatives across the line.

New windows/samples used for the replication attempts: `gen-w100r2`, `gen-w100r3` (window
100..113), `gen-w99b`, `gen-w99c` (window 99..113). Novel designs from those pools were scored as
the `gn-*` (19) and `g3-*` (16) batches.

(Bookkeeping: `gen-w100rep/` and `gen-w99a/` are the first launcher attempt, abandoned before
running because of a config-path bug — renamed to `gen-*.stale-aborted`. `gen-w99c` was queued but
never obtained a GPU before the 15:35 cut-off, so it produced 0 designs and is recorded as
aborted; no designs from it were scored.)

---

## 5. Near-pass candidates — margin table

Full machine-readable table: **`near-miss-margins.tsv`** (194 rows, one per non-pass candidate).
Columns: the measured value and the **signed slack** for `ipsae` ≥0.6,
`interface_hydrophobicity` ≥45, `sc_rmsd` <6, `interface_shape_comp` ≥0.6, plus `iptm`, `pdockq2`,
and `worst_slack`. Signed slack is defined so it is comparable across rules and directions:
negative = the rule fails, positive = it passes; rows are sorted from closest-to-passing down.
**`sc_rmsd` is nowhere the binding constraint** — every true 14/15 passes it by ≥1.0
(`sc_rmsd` 3.80–5.94 against the `< 6` threshold), which is expected for a pose-anchored scaffold.

**True 14/15 (all 15 rules measured, exactly the listed rule(s) fail):**

| id | failing rule | measured | margin |
|---|---|---|---|
| `gre-37-110E` | `iface_hydro` + `shape_comp` | 40.0 / 0.59 | −5.0 / −0.01 |
| `gf-09-110E` | `iface_hydro` | 41.67 | −3.33 |
| `gw100-21` | `iface_hydro` | 42.86 | −2.14 |
| `gw100-66` | `iface_hydro` | 43.48 | −1.52 |
| `ra-s042-100Y` | `iface_hydro` | 43.48 | −1.52 |
| `ra2-s042-100W` | `iface_hydro` + `shape_comp` | 34.78 / 0.51 | −10.2 / −0.09 |
| `ra-s042-100Y-110E` | `iface_hydro` + `shape_comp` | 40.91 / 0.59 | −4.1 / −0.01 |
| `ra2-s042-100Y-110E` | `iface_hydro` + `shape_comp` | 40.91 / 0.59 | −4.1 / −0.01 |
| `ra9-s042-104W-110E` | `iface_hydro` | 44.44 | **−0.56** |
| `gf-16-110W` | `iface_hydro` | 44.44 | **−0.56** |
| `gr-07-109Y` | `shape_comp` | 0.55 | **−0.05** |
| `ra3-s042-100W-110Y` | `shape_comp` | 0.57 | **−0.03** |
| `ra6-s042-100F-110Y-102Y` | `shape_comp` | 0.57 | **−0.03** |

All 13 pass `ipsae`, `sc_rmsd`, `pdockq2`, `iptm`, `ptm`, `pae`, `plddt` and all six hard geometry
rules; they fail only on the two softest interface-composition rules. The three cheapest
near-misses are within **0.03 shape-units** (`ra3-s042-100W-110Y`, `ra6-s042-100F-110Y-102Y`) or
**0.56 hydrophobicity units** (`ra9-s042-104W-110E`, `gf-16-110W`).

**Closest `fail_stage_i` (ipsae-only, geometry unmeasured — NOT 14/15):**

| id | ipsae | margin vs 0.6 |
|---|---|---|
| `gre-16-110E` | 0.5987 | −0.0013 |
| `ra9-s042-100Y-104W` | 0.5970 | −0.0030 |
| `gn-b-06` | 0.5863 | −0.0137 |
| `gn-r2-41` (`G103D`) | 0.5855 | −0.0145 |
| `gn-r2-39` | 0.5848 | −0.0152 |
| `gre-19-109Y110E` | 0.5792 | −0.0208 |
| `gw100-48` | 0.5748 | −0.0252 |
| `gn-r2-86` | 0.5698 | −0.0302 |
| `gre-19-110E` | 0.5679 | −0.0321 |
| `gw100-09` | 0.5603 | −0.0397 |

`interface_hydrophobicity` near-misses cluster at the quantised value **43.48** (multiple
independent designs) — one residue of interface composition is worth ≈2 units here.

---

## 6. Where the lane is stuck, and why

* **`ipsae` is the wall (181/223 rows).** It is the interface-pAE-derived Stage-I rule and the
  only rule that alone blocks a large cluster. On the generative branch it is **not smoothly
  tunable**: 24 `gre-*` aromatic repairs (base + `109Y`/`110E`/both) all stayed in `ipsae`
  0.44–0.60, and single substitutions routinely swing `ipsae` by ±0.5
  (`gw100-19` 0.016 → `gre-19-110E` 0.568) because one change re-folds the pose rather than
  nudging a score. The productive lever was instead **sampling + a decisive feature** (`103G`,
  `110Y/F`), which produced 10 of the 15 new 15/15s.
* **`interface_hydrophobicity` (≥45) fights `ipsae`.** 10 of the 13 true 14/15s fail here
  (40–44.4): adding interface aromatic surface to save `ipsae` usually drags `iface_hydro`
  (and sometimes `shape_comp`) below threshold, and vice versa. This is the single most promising
  frontier — three candidates are within 0.03 / 0.56 units of passing.
* **`fail_stage_i` rows cannot be ranked as 14/15** — geometry is never measured once an AF3 rule
  fails, so "85 rows at 14/15" would be wrong; only the 13 `fail_geometry` rows are true 14/15.
* **`103G` is helpful but not universal.** Sweeping `103G` over 16 `gw100-*` parents with `103 ≠ G`:
  **3 passed** (`g3-00`, `g3-45`, `g3-66`), 8 landed in 0.45–0.59 (still short), and **5 collapsed
  to `ipsae` 0.00–0.014** (`g3-08`, `g3-10`, `g3-43`, `g3-54`, `g3-55`). Same lesson as above:
  1-residue changes re-fold the interface, so every candidate must be measured.

**Tool-side errors (10 rows, all unfixable from this lane):**
* `Sequence numbering failed` (**9**): `anarcii` 2.0.8 could not number the sequence, so AF3 never
  ran — `gf-19-110F`, `gn3-29`, `gr-27-109Y`, `gre-49-110E`, `gw100-70`, `ra-s042-103W`,
  `ra3-s042-100F-110Y`, `ra9-s042-104W-109Y`, `rb-109W-100Y`. Heavy `W/F` near positions 107–112
  appears to break the numberer.
* `AF3 cancelled` (**1** remaining: `rb-107Y-100Y**). Seven earlier `AF3 cancelled` rows were
  successfully re-run in a fresh output directory (`reward-b13`) and are now scored.

---

## 7. Environment / concurrency record

* **GPU waiting.** Both `tools.py reward` and `generate.py boltzgen` lease a GPU via
  `assets/locks/gpu-<host>-<n>.lock` and require a `minimum_free_mb`. With 3 concurrent route-A
  reward invocations plus route-B jobs, `boltzgen` generation steps sat in `waiting_gpu` for
  10–20 min at a time and reward candidates queued heavily. Mitigations: broad GPU candidate lists
  (`--gpus 1,3,5,6`) and a bounded background launcher (`scripts/queue_retry.sh`, hard-stops new
  launches at 15:35 UTC). Concurrency never exceeded the cap of 3 route-A reward calls.
* **`context-local.json`.** Every reward call used
  `--context workers/route-a-anchored-gen/context-local.json` — a copy of the run `context.json`
  with **only `host` changed** (`GPU-node002` → `egfr-wave1b-ra`), the sanctioned mitigation for
  GPU stalls. Verified at end of run: the `reward` / `target` / `calculator` sections hash
  **identically** to the original (`sha256[:16]` = `2572f4780b89cb8d` / `c7f8e9b3a3747efa` /
  `082ba07c5e1bb158`); the two files differ in exactly one key (`host`) and are otherwise
  byte-identical. No threshold, protocol, antigen or credential was altered; `context.json` and all
  history runs were left read-only.
* **Process-cleanup incident (honest note).** During the previous session a bulk `pkill` aimed at
  stale route-A launchers matched processes whose command line contained `route-b-conservative`
  and terminated some of route-B's in-flight reward calls. That was an unintended over-reach into
  another lane's work. No route-B files were modified.
* **Resume semantics.** Re-invoking the same `--output` with the same candidate file resumes only
  `pending_candidates`; it does **not** retry rows already recorded as `error`. The 7
  `AF3 cancelled` rows therefore needed a fresh output directory (`reward-b13`).
* Final state: **all `pending_candidates` lists are empty** (verified across every
  `reward-*/metrics.json`); no route-A background processes remain.

---

## 8. Evidence paths

* `scores.tsv` — one row per candidate: `id, status, npass, reuse, failed_rules, error`, all 15 raw metrics.
* `near-miss-margins.tsv` — measured value and margin-to-threshold (`ipsae`, `iface_hydro`, `sc_rmsd`, `shape_comp`, +iptm, pdockq2, worst margin) for every non-pass row.
* `summary.json` — machine-readable roll-up (counts, 15/15 ids, fail frequency).
* `candidates-*.json` + `structures-*/<id>/design.pdb` — validated: single model, chains A/B, chain A == antigen, chain B == candidate sequence verbatim, no `(0,0,0)` atoms.
* `reward-*/metrics.json` — raw reward output per batch (incl. `pending_candidates`, now empty).
* Generation: `gen-w100a/`, `gen-w100r2/`, `gen-w100r3/`, `gen-w99b/`, `gen-w99c/`, `generation-configs/*.yaml`, `scripts/launch_gen.sh`.
* Scripts: `scripts/build_scores.py` (honest classifier), `scripts/margins.py`, `scripts/summary.py`, `scripts/build_designs.py`, `scripts/validate_designs.py`, `scripts/queue_retry.sh`.
* Specs: `batch*-spec.json`, `batch7/9b/11/12-spec.json`, `gen-w100a-spec.json`, `gen-w97a-spec.json`.

## 9. Suggested next steps (not done here)

1. **Close the `iface_hydro` gap.** `ra9-s042-104W-110E` (44.44, −0.56) and `gf-16-110W`
   (44.44, −0.56) need one polar residue at the interface; `ra3-s042-100W-110Y` and
   `ra6-s042-100F-110Y-102Y` (shape 0.57, −0.03) need one pack/fill residue. These four are the
   cheapest 15/15 conversions available.
2. **Industrialise the `103G` lever, with measurement.** Apply `103G` to the remaining `gw100-*`
   parents with `103 ≠ G` one at a time (5 of 16 collapsed, so it must be screened, not assumed).
3. **More pure generative sampling** — ≈8 % of window-100..113 designs pass outright; widening to
   other windows/scaffolds is the highest-yield path to novel 15/15s.
4. **Numberer fix** — re-run the 9 `Sequence numbering failed` sequences with a different
   numberer/version; they are currently unscoreable, not failures.
