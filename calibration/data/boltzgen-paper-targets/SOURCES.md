# BoltzGen paper targets — staging area

Source paper: Stark et al., "BoltzGen: Toward Universal Binder Design",
bioRxiv 2025.11.20.689494 (v2, 2026-06-16). All files retrieved 2026-10-12.

## 1. Main data drop (sequences + kinetics + sensograms + design complex structures)

**HF dataset `boltzgen/adaptyv_data1`** (revision `912e8f1449134d9834ad490789ee1b473249311a`):
- URL: https://hf-mirror.com/datasets/boltzgen/adaptyv_data1/resolve/main/adaptyv_data.zip
  (mirror of https://huggingface.co/datasets/boltzgen/adaptyv_data1/resolve/main/adaptyv_data.zip)
- Local: `adaptyv_data.zip`, 335,711,714 bytes, md5 `20f369b45f0491be66c582196cf73acb`
- Extracted to `adaptyv_data/`:
  - `<TARGET>_(B|b)inders_data_package.zip` ×14 — each contains `<TARGET>_summary.csv`
    (per-design: name, replicate, expression, binding, kd/kon/koff, **sequence**,
    binding_strength, confidence, method) + `package/kinetics/*.png` sensogram plots
    + `package/raw_data/*.csv` raw SPR/BLI traces + `package/aux/replicate_info.csv`.
  - `generated_structures/<target>/qualityrankXXXXX_<design>.cif` — BoltzGen-predicted
    **binder–target complex structures** for the top-ranked designs (chain A = target,
    chain B = designed binder). Covers all 15 campaign targets except METTL16 (see §5).
  - `sensograms/sensograms_{novel,benchmark}_{nano,prot}.pdf` — compiled sensogram PDFs.
  - All per-target summary CSVs also mirrored to `adaptyv_data/summaries/` for convenience.

**HF dataset `boltzgen/update_sensograms`** (revision `b48523ab483f5152e14c67a568db247921eafd88`,
2026-07-06; these are the files linked in the paper's Supplementary F.2):
- `sensograms/nanobody_sensograms.xlsx` — md5 `1087581e004bc5b700e2d18fdf45c821`.
  38 selected nanobody sensograms (design IDs BLZ1-25…62) with Adaptyv SPR/BLI +
  Sino Biological follow-up columns and a "Confirmed (Y/N)" flag.
- `sensograms/protein_sensograms.xlsx` — md5 `84534b92307ea499476fd3370f1f3d80`.
- (`references.zip`, 60 MB, same repo — NOT downloaded; reference-channel sensograms only.)
- Paper link uses `update_sensorgrams` (typo in PDF); actual repo id is `update_sensograms`.

## 2. Campaign input structures (from the BoltzGen GitHub repo)

Repo: https://github.com/HannesStark/boltzgen , `main` @ tree `a07fea1153111ef453aaea7a15697ee05de9291f`
(fetched 2026-10-12 via `https://raw.githubusercontent.com/HannesStark/boltzgen/main/...`).

`inputs/` — hard-target inputs from `example/hard_targets/` (PDB crystal structures of the
targets themselves; campaign used chain A only, no binding-site specification):

| target | input file (md5) | source path | PDB entry |
|---|---|---|---|
| GM2A   | 1g13.cif `524c8de5…` | example/hard_targets/1g13.cif | human GM2 activator |
| HNMT   | 1jqd.cif `3c886022…` | example/hard_targets/1jqd.cif | human histamine N-methyltransferase |
| RFK    | 1nb0.cif `46ae08b8…` | example/hard_targets/1nb0.cif | human riboflavin kinase |
| PHYH   | 2a1x.cif `440b903f…` | example/hard_targets/2a1x.cif | human phytanoyl-CoA 2-hydroxylase |
| IDI2   | 2pny.cif `210e80b9…` | example/hard_targets/2pny.cif | human isopentenyl-PP isomerase 2 |
| ORM    | 3apu.cif `3647272b…` | example/hard_targets/3apu.cif | human alpha1-acid glycoprotein A |
| PMVK   | 3ch4.cif `25f5e967…` | example/hard_targets/3ch4.cif | human phosphomevalonate kinase |
| AMBP   | 3qkg.cif `9348e957…` | example/hard_targets/3qkg.cif | alpha-1-microglobulin (AMBP) |
| METTL16| 6m1u.cif `6ea91d9c…` | example/hard_targets/6m1u.cif | human METTL16 VCR |
| MZB1   | 7aah.cif `02d6603b…` | example/hard_targets/7aah.cif | human pERp1/MZB1 |

`inputs/<pdb>nano.yaml` — the actual design-spec YAMLs (target chain A + nanobody scaffold
pool). `inputs/scaffold_{7eow,7xl0,8coh,8z8v}.yaml` — the 4 nanobody scaffold specs
(CDR design ranges; their `.cif` files live in the repo under `example/nanobody_scaffolds/`
and were NOT downloaded — only needed to re-run BoltzGen, not to use the designs).

PD-L1 (easy/benchmark target): `inputs/7uxq_pdl1.cif` (`0bdd6edd…`) + `inputs/pdl1.yaml`
(`c288643a…`) from `example/fab_targets/` — PD-L1 chain A of PDB 7UXQ was the campaign input.
For IL-7RA / INSR ("Insulin") / PDGFRβ / TNFα no input cif is shipped in the repo; the
target chain as used is embedded as chain A in every `generated_structures/<target>/*.cif`.

## 3. Staged validated nanobody hits (`designs/`)

For every target with ≥1 nanobody hit: a FASTA of hit sequences (header carries best kd,
strength, confidence, assay) and the BoltzGen complex CIFs of exactly those hit designs
(copied out of `generated_structures/`). FASTA md5s in section 6.

Nano hit counts / best kd (from `*_summary.csv`, Adaptyv data freeze 2025-10-27;
replicate-collapsed, best kd per design):

| target | nano tested | nano hits | best nano hit | kd (nM) |
|---|---|---|---|---|
| PMVK (3ch4)   | 15 | 8 | 3ch4nano_17324 | 5.79 |
| PHYH (2a1x)   | 5  | 1 | 2a1xnano_13473 | 6.48 |
| RFK (1nb0)    | 15 | 2 | 1nb0nano_41939 | 8.65 |
| MZB1 (7aah)   | 15 | 1 | 7aahnano_53545 | 88.8 |
| HNMT (1jqd)   | 15 | 1 | 1jqdnano_26701 | 99.0 |
| IDI2 (2pny)   | 15 | 1 | 2pnynano_38813 | 524 |
| AMBP (3qkg)   | 15 | 0 | — (protein binders only, best 3qkgprot_42447 47.3 nM) | — |
| GM2A / ORM2 / METTL16 | 15/15/– | 0 | — | — |
| IL-7RA        | 15 | 7 | il7ranano_53399 | 1.37 |
| PD-L1         | 15 | 6 | pdl1nano_59775 | 13.25 |
| PDGFRβ        | 10 | 6 | pdgfrnano_20481 | 24.9 |
| INSR ("Insulin") | 15 | 4 | insulinnano_14054 | 609 |
| TNFα          | 15 | 0 | — | — |

Cross-check vs `nanobody_sensograms.xlsx` (2026-07 update, 38 entries BLZ1-25…62): same
hit set; adds Sino Biological follow-up confirmation flags (e.g. 2pnynano_38813 IDI2 = Y,
il7ranano_53385/27748/08947 = Y, pdgfrnano_25856 = Y, insulinnano_14054/50288/46849 = Y).

## 4. Target list (paper Table 11, Supplementary F)

10 hard: AMBP, GM2A, HNMT, IDI2, METTL16, MZB1, ORM2, PHYH, PMVK, RFK.
5 easy (Chai-2 benchmark): TNFα, PD-L1, IL-7RA, INSR (insulin receptor, UniProt P06213;
design prefix "insulin"), PDGFRβ. All easy inputs = monomer ectodomains; assay valency,
catalog numbers, tags, UniProt IDs in paper Table 11.

## 5. Known gaps

### Promotion status (which of these became runnable targets)

Promoted, one wave at a time, by `targets/_prep/prepare_boltzgen_paper.py` (`WAVES` in that file):

- wave 1 (2026-10-12): PMVK, RFK, IDI2 — `targets/_validation/boltzgen-paper-validation-20261012.json`.
- wave 2 (2026-10-13): HNMT (1JQD, one declared internal gap 9→12), MZB1 (7AAH, continuous) —
  `targets/_validation/boltzgen-paper-validation-2-20261013.json`, own frozen MSA batch.
- wave 3 (2026-10-13): PHYH (2A1X) — six unobserved gaps (43 missing residues) plus one leading
  residue with no modelled N; `construct_continuity()` now accepts a declared list of breaks, and
  the leading residue is declared and omitted on both the crystal and the predicted complex.
  Kept open as seven modelled segments; never filled or re-joined.
- still promotable (nano hits exist, no input cif shipped — fetch the antigen from the PDB):
  IL-7RA (7 hits, best 1.37 nM), PDGFRβ (6), INSR/insulin (4).
- not promotable: TNFα, GM2A, ORM2 (0 nano hits), AMBP (protein binders only), METTL16 (no release).

- METTL16 (6m1u): present in repo inputs and paper Table 11, but NO data package and no
  `generated_structures/6m1u/` in adaptyv_data.zip → its designs/data not (yet) released.
- `boltzgen/adaptyv_data` (no "1") is an empty stub; use `adaptyv_data1`.
- Affinities quoted in press ("AMBP 1.9 nM") refer to later Sino confirmation rounds and/or
  mini-protein (not nanobody) binders; the released CSVs are the authoritative source.
- Full SPR/BLI raw traces per design: inside each target's `*_data_package.zip`
  (`package/raw_data/`), only extracted here for AMBP/PMVK/IDI2
  (`adaptyv_data/extracted/<TARGET>/`).

## 6. Checksums

See `/tmp` transcript; key md5s: §1 zip/xlsx above, §2 inputs above. FASTA md5s:
ce04b1e3… 1jqd_HNMT, c380affa… 1nb0_RFK, 18efb582… 2a1x_PHYH, 1ed6c468… 2pny_IDI2,
82e4ddb4… 3ch4_PMVK, 4e80758f… 7aah_MZB1, b3f9a234… il7ra_IL-7RA, 24c2d711… insulin_INSR,
a139575c… pdgfr_PDGFR, ddd4e217… pdl1_PDL1 (full md5s in git-ignored md5 manifest below).

md5 manifest (all inputs + fastas + archives):

```
20f369b45f0491be66c582196cf73acb  adaptyv_data.zip
1087581e004bc5b700e2d18fdf45c821  sensograms/nanobody_sensograms.xlsx
84534b92307ea499476fd3370f1f3d80  sensograms/protein_sensograms.xlsx
524c8de51af954ecf6e350797f4bca53  inputs/1g13.cif
3c88602280f251dd12e45b94c0a03046  inputs/1jqd.cif
07ef9c7d99ceea976b9fea8eefa430d2  inputs/1jqdnano.yaml
46ae08b805b1b688b668c4bd6f34bbf7  inputs/1nb0.cif
f14cf397f12f7c9a8308570aae35b76d  inputs/1nb0nano.yaml
440b903f264a5ec7bd1f1d7e211b5afa  inputs/2a1x.cif
a21d99f000988f484647dd8c60bf3523  inputs/2a1xnano.yaml
210e80b9714b0f8ae1b3ed83ce3c9935  inputs/2pny.cif
e3d7c210ef9bd3964b23e63d15755414  inputs/2pnynano.yaml
3647272ba99f91f25821adab78255f0f  inputs/3apu.cif
25f5e967860978e71e5707ebef5087e1  inputs/3ch4.cif
f1cb2c5d10b8e11505f8b0581640036a  inputs/3ch4nano.yaml
9348e957d7ebbd01ade77f33188c1cce  inputs/3qkg.cif
c080d4e679fb9508c45f4026ed3c5ff4  inputs/3qkgnano.yaml
6ea91d9ce95356b9c642b472c124327d  inputs/6m1u.cif
02d6603b2cfc65581d719f708ac4f62d  inputs/7aah.cif
7e1057d762269004d41104f4abbec8ce  inputs/7aahnano.yaml
0bdd6edd1e7bf2c0ef604b34ba2436f8  inputs/7uxq_pdl1.cif
c288643aab33a5165dd6d285f225f62b  inputs/pdl1.yaml
c127691cee78750db650dbe123b339f7  inputs/scaffold_7eow.yaml
934a1657e6f02fc29b0ae66f91e6a64f  inputs/scaffold_7xl0.yaml
9af3fc9f04c54e2a6b60caf1326649e5  inputs/scaffold_8coh.yaml
041536798aeaa8224e6fd35ace214c03  inputs/scaffold_8z8v.yaml
ce04b1e3136ec6f261b585295aa7e4d5  designs/1jqd_HNMT_nano_hits.fasta
c380affa746c52b39e5481f96a256301  designs/1nb0_RFK_nano_hits.fasta
18efb58219e801332f48f85a825820bd  designs/2a1x_PHYH_nano_hits.fasta
1ed6c46847aab6529c7a0190b7aa893b  designs/2pny_IDI2_nano_hits.fasta
82e4ddb4bfdb0be47bcd26f9c7d7fdc0  designs/3ch4_PMVK_nano_hits.fasta
4e80758fede2969dac9e151f799921e0  designs/7aah_MZB1_nano_hits.fasta
b3f9a234ce5b15087a61c874fcc542a5  designs/il7ra_IL-7RA_nano_hits.fasta
24c2d711036e2b0e7bf981c12ecf96b3  designs/insulin_Insulin_nano_hits.fasta
a139575cd53b9fda8571bd90a3063b3e  designs/pdgfr_PDGFR_nano_hits.fasta
ddd4e217477726b0e5e299b1963a7e19  designs/pdl1_PDL1_nano_hits.fasta
```
