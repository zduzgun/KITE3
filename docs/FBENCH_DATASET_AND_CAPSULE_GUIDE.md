# F_Bench Benchmark Dataset, Denominator Accounting, and V9 Reproducibility Capsule Guide

> **Private archive · 13 December 2026.** No standalone KITE3 release or deposit is authorized. Historical build records, reproduction instructions and archive descriptions do not authorize distribution. See [LICENSE](../LICENSE).

> [!TIP]
> **Master Reproduction Entrypoints:** For end-to-end instructions covering **Path 1** (regenerating all manuscript tables, statistical contrasts, and figures from archived measured data with zero GPU/docking runs) and **Path 2** (re-running docking and baseline evaluations from prepared inputs), see top-level [`REPRODUCE.md`](../REPRODUCE.md), [`docs/BENCHMARK_REPRODUCTION.md`](BENCHMARK_REPRODUCTION.md), and [`DATA_AND_RESULT_REPRODUCTION_MAP.md`](../DATA_AND_RESULT_REPRODUCTION_MAP.md) / [`DATA_AND_RESULT_REPRODUCTION_MAP.json`](../DATA_AND_RESULT_REPRODUCTION_MAP.json).

## 1. Clear Product Separation: Three-Record Zenodo Architecture (Software vs. `F_Bench` Dataset vs. Complete Manuscript Reproducibility Bundle)

To avoid any ambiguity between runnable software, benchmark structure coordinates, and complete manuscript measurement/table-replay artifacts, the KITE3 release ecosystem is organized into **three cross-linked Zenodo deposit records**:

| Deliverable | Archive Name(s) & License | Size & File Count | What It Contains | What It Does NOT Contain |
| :--- | :--- | :--- | :--- | :--- |
| **1. KITE3 v1.1.0-bfhc01 Software Release** (`zenodo/ZENODO_SOFTWARE_DEPOSIT_DRAFT.json`) | `kite3-v1.1.0-bfhc01-windows-x86_64.zip`<br>`kite3-v1.1.0-bfhc01-linux-x86_64.tar.gz`<br>`kite3-v1.1.0-bfhc01-source.zip`<br>(private, no deposit) | Precompiled Windows `PE32+` & Linux `ELF64` binaries (`C1`, `A`, `bfhc01_rust_nms_helper`), frozen weights, portable Python CLI, and `1A30` fixture | Runnable docking engines (`C1`, `A`, `C1+CNN`, `A+CNN`), frozen Rust source (`engines/`), calibrated weights (`weights/`), CLI wrappers, and single-complex `1A30` verification fixture | External `GNINA 1.3.3` binary (`gnina.cuda12.8.static`) or full `F_Bench` 1,396-complex structure coordinates |
| **2. Zenodo `F_Bench` v1.0.0-bfhc01 Dataset Deposit** (`zenodo/ZENODO_FBENCH_DATASET_DEPOSIT_DRAFT.json`) | `fbench-v1.0.0-bfhc01-manifests-curation-and-reconstruction.zip` (`2,704,742` B, `SHA256: 0fc4194c1382cb64d59d35224f1361fcb39e027064e9cdcb21d5ba820ef9e273`)<br>`fbench-v1.0.0-bfhc01-prepared-inputs-1396.tar.gz` (`119,141,710` B, `SHA256: fc587bbda74ccd06b88ec2cae1972cb4a2523ad582557434665d09b872b630b9`)<br>(`CC-BY-4.0`) | `45` manifest/audit files (`2.58 MB`) + `5,587` prepared input archive members (`113.62 MB` compressed / `523.53 MB` uncompressed) | Frozen `1,512`-complex manifests, `F0/F1/F2` curation freezes, `116` non-runnable failure records, `P4` stereochemical audits, AND all `1,396` runnable prepared complex inputs (`<PDB_ID>/{receptor.pdb,query.sdf,box.json,kristal_ligand.sdf}`) | Compiled docking executables (`PE32+`/`ELF64`) or raw upstream RCSB mmCIF mirror (`3.69 GB`). Note on `Boltz-2` MSAs: Original frozen MSA archive supplied and SHA-256 verified in `MANUSCRIPT_REPRODUCIBILITY/kite_benchf_msas.tar.gz` (`1,635,360,166 B, SHA-256 fcbe8e37a0c8b0cff78d6b86a92f68cc57a50a23cd8083e7916f41900afda523, 2,503 members across 1,251 unique sequences, MSA_MANIFEST_SHA256.json 3454f65fed14abe3c381c96f8e357f557ced58a6faaea277edc4a51d19d1f5a2`) alongside `boltz_colab_package.tar.gz` (`1,057,582` B, `9ce684d4a2f04dcfcb9b77b3be9e9321773425bdd060ccaf37b5182621d02763`) and all Boltz-2 predicted 3D `.cif`/`.sdf` structures in Record 3 (Complete Manuscript Reproducibility Bundle) |
| **3. Complete Manuscript Reproducibility Bundle & Sealed V9 Capsule** (`zenodo/ZENODO_MANUSCRIPT_REPRODUCIBILITY_DEPOSIT_DRAFT.json`) | `KITE3_BFHC01_V9_Reproducibility_Capsule.zip` (`5,743,329` B, `SHA256: a7bd53f36981a4236ca842434f2e6357cad553a084f849bbd60b8b2de6cd20f6`) + companion measured pose/MSA/telemetry/figure archives in `zenodo_uploads/MANUSCRIPT_REPRODUCIBILITY/` | Sealed `190`-file capsule (`5.48 MB`) + full 7-layer reproducibility archives (`External-60` inputs/poses, `9VMC` Fig 6 ChimeraX overlays/sessions, `R06` speed logs, `DEV-271` OOF/ablation tables, `F_Bench` 8-arm poses/scores, original frozen Boltz-2 MSA archive `kite_benchf_msas.tar.gz`, and V9 figure/R sources) | Frozen Rust source snapshots, per-task RMSD/PoseBusters/runtime CSV & JSON ledgers, `P4` audit CSVs, `10GW` worked arithmetic replay, `R_V6` statistical scripts, frozen Boltz-2 MSAs (`kite_benchf_msas.tar.gz`), and measured 3D pose/score archives across all manuscript cohorts | **The sealed V9 capsule contains ZERO compiled PE/ELF binaries** (`compiled_binary_members = []`); external `Boltz-2 v2.2.1` package/CUDA GPU runtime + external checkpoint weights (`boltz2_conf.ckpt`, etc.) remain pinned downloadable prerequisites (not bundled inside git/software archives), and full Boltz-2 fresh GPU inference was not re-executed during release packaging (`supplied_and_hash_verified` for inputs/MSAs vs `tested` for archived-prediction evaluation vs `not_independently_rerun` for fresh full-panel GPU inference) |

---

## 2. `F_Bench` Provenance, Frozen `F0` Selection Thresholds, and Curation Funnel (`F0 -> F1 -> F2`)

`F_Bench` is a time-split, crystallographic quality-gated protein-ligand redocking benchmark curated from Protein Data Bank (RCSB PDB) structures under the exact frozen `F0` selection protocol (`02_prep_and_evaluators/f0_protocol/protocol_freeze.json` and `selector_final_frozen.py`):

1. **Exact Frozen `F0` Selection Thresholds (`protocol_freeze.json` & `selector_final_frozen.py`):**
   - **Temporal Release Window:** `release_from = "2023-06-01"` to `release_to = "2026-09-30"` (empirical selected structure release dates span `2023-06-07` to `2026-09-30`).
   - **Experimental & Crystallographic Thresholds:** `method = "X-RAY DIFFRACTION"`, `resolution_max = 2.5` Å, `r_free_max = 0.3` (empirical max $R_{\text{free}} = 0.2998$), `rscc_min = 0.9`, `completeness = 1.0`.
   - **Ligand Formula Weight, Heavy-Atom, PLINDER & Element Thresholds:** `formula_weight_min = 200`, `formula_weight_max = 800`, `heavy_max = 85`, `plinder_min_heavy = 5`, `plinder_min_c = 2`, `plinder_max_charge = 6`, `plinder_max_linker = 12`, `elements = ["C", "H", "N", "O", "S", "P", "F", "Cl", "Br", "I"]`, plus `selector_final_frozen.py` PLINDER static filters (`ligand_utils.py` and `artifacts_badlist.csv` at commit `a59a88668bdede857fc51ef5d3606eb0b0f25504`). *(Note: Only these exact `F0` thresholds were applied during selection; no rotatable-bond selection cap exists in `F0`, whereas macrocyclic rings `max_ring_size > 8` are gated downstream in `F2` as `E_QUERY_MACROCYCLE_SCOPE`.)*
   - **Pocket Contact, Sequence Clustering & Diversity Thresholds:** `distance = 4.0` Å, `cluster_cap = 3`, `sequence_identity = 0.3`, `coverage = 0.5`, `cov_mode = 0`, `ligand_tanimoto = 0.7` (`fingerprint_bits = 2048`, `fingerprint_radius = 2`), `total_min = 1000`, `new_target_min = 200`.
2. **Stepwise Selection Funnel:**
   - **Initial RCSB Candidate Pool:** `22,318` candidate entries (`search_ids.txt`).
   - **Metadata & Coordinate Download Pass:** `7,760` structures (`download.jsonl`).
   - **Covalent Adduct, Multi-Ligand Clash & Missing-Atom Filter Pass:** `5,371` protein-ligand complexes (`geom.jsonl`).
   - **MMseqs2 Sequence Identity Clustering:** Clustered at `30%` sequence identity (`mmseqs_search_command.json`, `cluster_map.json`) into `1,572` protein sequence clusters.
   - **Stratified Cluster Sampling (`selected.jsonl`):** `1,515` complexes across `977` clusters (`SHA-256: a05acdd879bf2dd5587f0fc17524a2ebf47a66094b3b8b525b136fd2bcb58a34`).
   - **Pre-Freeze Exclusion of 3 Entries (`8YX5`, `9AWX`, `9BKQ`):** Yields the frozen `F_Bench` full panel of **`1,512` complexes across `976` MMseqs2 30% sequence-identity clusters** (`BFHC01_FROZEN_PANEL_MANIFEST.json`, `SHA-256: 865804073fbcd85832453847bec5247203398547aa2c723ef36e88dec99f206c`).
3. **Reference-Free Structure Preparation (`F1/F2`):**
   - All fixed-receptor methods (`KITE3 C1`, `KITE3 A`, `KITE3 C1+CNN`, `KITE3 A+CNN`, `KITE3 A [TRUBA cpu1]`, `AutoDock Vina 1.2.7`, and `GNINA 1.3.3`) share the identical prepared receptor (`reseptor_hazirlanmis.pdb` / `receptor.pdb`), cubic pocket box (`box.json`), and reference-free 2D-derived starting ligand conformer (`query.sdf`).
   - Each `query.sdf` conformer was generated from the ligand's 2D covalent graph and preserved stereocenters via **RDKit `ETKDGv3` + `MMFF94`** optimization with zero crystallographic 3D coordinate leakage.

---

## 3. Exact V9 Cohort Denominators, Preparation Gate (`116` Cases), and Chemical/Protein Multiplicity

All success rates in the V9 manuscript retain preparation-gate rejections (`116` complexes = `348` three-seed task slots) as failures in the full (`4,536` tasks) and primary (`4,434` tasks) denominators (`INDEPENDENT_DATASET_UNITS_AND_DENOMINATORS.json`, `SHA-256: 85d6865c881b0b8727a087ec25160469d683ace95b3b4d8e810028b574f8acaf`):

### 3.1 Cohort & Task-Slot Denominator Table (Seeds `20261201`, `20261202`, `20261203`)

| Cohort Scope | Complexes | MMseqs2 30% Clusters | 3-Seed Task Slots | Runnable Complexes (Clusters) | Runnable 3-Seed Tasks | Prep-Gate Excluded Complexes (Tasks) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Full Panel (`full_1512`)** | `1,512` | `976` | `4,536` | `1,396` (`923`) | `4,188` | `116` (`348`) |
| **Primary Panel (`primary_1478`, `tokens_B <= 1,200`)** | `1,478` | `956` | `4,434` | `1,362` (`903`) | `4,086`* | `116` (`348`) |
| **Primary `common94`-Excluded Sensitivity (`unseen_1447`)** | `1,447` | `941` | `4,341` | `1,331` (`888`) | `3,993` | `116` (`348`) |
| **Boltz-2 `>1,200`-Token Exclusion (`BIG_34`)** | `34` | `20` (net) | `102` | `34` (`20` net) | `102` | `0` (`0`) |

*\*Note on `9GIC`: Within the `1,362` runnable primary complexes (`4,086` tasks), a single complex (`PDB 9GIC`, `3` seed tasks) fails closed (`RMSD_UNMAPPED`) during post-docking chiral graph isomorphism evaluation across all 7 fixed-receptor arms (`21/21` runs pass PoseBusters `PB-dock22 = 1`) because its protonated cyclic sulfur atom carries `S7 CHI_TETRAHEDRAL_CW` in `query.sdf` vs `S17 CHI_UNSPECIFIED` in `kristal_ligand.sdf`, leaving `4,083` symmetry-mapped primary tasks (`1,361` complexes) and `4,185` symmetry-mapped full tasks (`1,395` complexes).*

### 3.2 Deterministic Breakdown of the `116` Non-Runnable Preparation-Gate Complexes
All `116` complexes (`348` task slots across `101` MMseqs2 clusters) rejected during upstream F1/F2 preparation belong to the `tokens_B <= 1,200` primary mask and are categorized into 8 deterministic status codes (`FAILURE_116_AND_METHOD_STATUS_ACCOUNTING_V6.json`):

| Upstream Status Code | Complex Count | 3-Seed Task Slots | Description |
| :--- | :---: | :---: | :--- |
| `E_QUERY_MACROCYCLE_SCOPE` | `37` | `111` | Macrocyclic ligands with largest ring size $\ge 9$ atoms (`max_ring_size > 8`, empirical range `9–33` ring atoms), outside the frozen torsion-tree ring scope |
| `E_ENGINE_REJECTED` | `25` | `75` | Upstream preparation/engine pre-check rejection |
| `E_PDB_FORMAT` | `23` | `69` | Receptor/complex PDB formatting or coordinate record incompatibility |
| `E_PREP_RECEPTOR_TYPING` | `21` | `63` | Receptor atom/residue typing failure during standardization |
| `E_STEREO` | `5` | `15` | Upstream ligand stereochemical assignment conflict |
| `E_PREP_RECEPTOR_SELECTION` | `3` | `9` | Receptor chain/pocket selection gate failure |
| `E_PREP_PDBFIXER` | `1` | `3` | `PDBFixer` heavy-atom/hydrogen repair failure |
| `E_PREP_QUERY` | `1` | `3` | `ETKDGv3`/`MMFF94` query conformer generation failure |
| **Total Non-Runnable** | **`116`** | **`348`** | Retained as failures in `4,434` (primary) and `4,536` (full) denominators |

### 3.3 Unique Chemical & Protein Unit Multiplicity (`INDEPENDENT_DATASET_UNITS_AND_DENOMINATORS.json`)
Because multiple PDB entries can share the same ligand or homologous binding pocket, exact identifier multiplicity across `F_Bench` sub-cohorts is reported below:

| Unit / Identifier | `full_1512` (`1,512`) | `primary_1478` (`1,478`) | `runnable_full` (`1,396`) | `runnable_primary` (`1,362`) | `nonrunnable` (`116`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Distinct 4-char `pdb_id`** | `1,512` | `1,478` | `1,396` | `1,362` | `116` |
| **Distinct Full `InChIKey`** | `1,015` | `998` | `936` | `919` | `101` |
| **Distinct `InChIKey` Connectivity Block (14-char)** | `1,004` | `988` | `925` | `909` | `101` |
| **Distinct `SMILES_stereo`** | `1,015` | `998` | `936` | `919` | `101` |
| **Distinct Achiral `SMILES`** | `1,005` | `989` | `926` | `910` | `101` |
| **Distinct CCD `component_id`** | `1,016` | `999` | `937` | `920` | `101` |
| **Distinct `pocket_chain_sequence`** | `1,273` | `1,244` | `1,184` | `1,155` | `109` |
| **Distinct MMseqs2 30% `cluster_id`** | `976` | `956` | `923` | `903` | `101` |
| **Stratum: `new_target`** | `640` | `624` | `595` | `579` | `45` |
| **Stratum: `known_target_new_ligand`** | `590` | `576` | `548` | `534` | `42` |
| **Stratum: `similar`** | `282` | `278` | `253` | `249` | `29` |

---

## 4. Historical Exposure Lineage, `CASF-2016` (`C22`) 4-Fold OOF, and `External-60` Task/Slot Accounting

In accordance with strict benchmark hygiene and leakage-audit standards (`PARAMETER_AND_EXPOSURE_LINEAGE_V6.json`, `c22_fold_manifest.json`, `EXTERNAL60_PER_TASK_TABLE.csv`, and `FROZEN_EXTERNAL60_2X2_MANIFEST.json`):

1. **Calibration Set vs. `F_Bench` Overlap (`tune_ids` vs. `seen_dev_common94`):**
   - The pre-2021 `tune_ids` (`N = 124`) calibration set has **`0 / 124` 4-character PDB ID overlap** with `F_Bench` (`1,512`).
   - The historical `seen_dev_common94` set has **`32` 4-character PDB ID overlaps** in `full_1512` (`31` in `primary_1478` plus `8B6K` in `BIG_34`). Removing these `31` complexes yields the `1,447`-complex (`941`-cluster, `4,341`-task) Unseen-ID sensitivity cohort.
   - During the R12 research cycle, intermediate single-seed (`20261201`) candidate evaluations were conducted on `F_Bench` prior to freezing the 3-seed (`20261201`, `20261202`, `20261203`) factorial protocol.
2. **`CASF-2016` `seen-DEV` (`C22`) Group-OOF Fold Accounting (`c22_fold_manifest.json`):**
   - Evaluated across `n_complexes = 271` complexes × `3` seeds (**`seeds = [2026, 2027, 2028]`** = `n_blocks = 813` complex-seed blocks).
   - Strict connected components (`sequence_identity >= 0.30` OR `ecfp4_tanimoto >= 0.50`) yield `n_connected_components = 4` and **`n_folds = 4` actual outer folds** (`n_outer_folds = min(5, len(components)) = 4`), with validation block counts of **`768 / 15 / 15 / 15`** (`256 / 5 / 5 / 5` validation complexes per fold) and all seeds/poses of a complex held in the same fold (`all_seeds_and_poses_of_complex_in_same_fold = true`).
3. **`External-60` Holo Validation Panel (`EXTERNAL60_PER_TASK_TABLE.csv` & `FROZEN_EXTERNAL60_2X2_MANIFEST.json`):**
   - Composed of `R9_BLIND30` (`30` complexes) + `R12_EXTERNAL_MEDIUM30` (`30` complexes):
     - **`60` complexes × `3` seeds (`seeds = [42, 142, 242]`) = `180` unique complex-seed tasks** (`180` rows in wide `EXTERNAL60_PER_TASK_TABLE.csv`).
     - **KITE3 `2×2` factorial (`C1`, `A`, `C1+CNN`, `A+CNN`) = `720` method-task evaluation slots**, consisting of **`360` Stage-1 native docking executions** (`180 C1 + 180 A`) plus **`360` Stage-2 GNINA `--score_only` pool rescores** (`180 C1+CNN + 180 A+CNN`).
     - **Wide CSV Baseline Column Accounting:** Separately, wide `EXTERNAL60_PER_TASK_TABLE.csv` (`180` rows) includes `3` selected historical baseline column groups (`VINA`, `QVINA2`, `KITE3_R8B` = `540` baseline method-task cells; `7` total method column groups = `1,260` method-task cells in the wide CSV).
   - Exhibits **`0 / 60` 4-character PDB ID overlap** with `F_Bench` (`1,512`) and `CASF271_SEEN_DEV` (`271`), and `0 / 30` overlap between `R9_BLIND30` and `R12_EXTERNAL_MEDIUM30`.
   - **Honest Prior-Exposure & Homology Boundary:** `R12_EXTERNAL_MEDIUM30` had prior Linux `C1` baseline comparison exposure during R12, and `R9_BLIND30` was used in earlier R8B/C1 evaluations. Furthermore, 4-character PDB ID disjointness (`0/60`) does **not** guarantee zero protein sequence homology, zero binding-pocket family similarity, zero ligand scaffold overlap, or zero pre-training exposure within the external frozen `GNINA 1.3.3` CNN weights (trained upstream on CrossDocked2020).
4. **Capsule Environment Version Reconciliation (`R 4.6.2` vs. Clerical `"R 4.5.2"` String):**
   - While `04_environment_and_reproduction/ENVIRONMENT_AND_TOOL_VERSIONS.json` inside the sealed V9 capsule contained a clerical text string `"R 4.5.2 (2025-10-31 ucrt)"`, the actual R runtime used in V6/V9 (`verify_standalone_out_of_tree_v6.py`) and live-verified by isolated `Rscript --vanilla analyse_v6.R` (`9` result files regenerated across `7,805` leaf cells with `0` numerical mismatches) is **`R 4.6.2 (2026-10-29 ucrt)`** with **`data.table 1.18.6.1`** and **`jsonlite 2.0.0`** (alongside `rustc 1.99.1`, WSL2 `Python 3.12.3` / `RDKit 2025.09.4` / `PoseBusters 0.6.5`, `GNINA 1.3.3`, and `Boltz-2 2.2.1`; see [`docs/BENCHMARK_REPRODUCTION.md`](BENCHMARK_REPRODUCTION.md) Section 6).

---

## 5. Complete `F_Bench` Disk Inventory & Local Upload-Ready Zenodo Dataset Archives

A full read-only audit of the workspace (`zenodo/FBENCH_DISK_AND_DEPOSIT_INVENTORY.json` and `KITE3_RELEASE_CANDIDATE_20261115/zenodo_uploads/fbench_dataset/FBENCH_ZENODO_UPLOAD_MANIFEST.json`) measured the following exact file counts and byte sizes:

### 5.1 Read-Only Workspace Inventory

| Relative Research Path | File Count | Total Bytes | Size (MB) | Role & Disposition |
| :--- | :---: | :---: | :---: | :--- |
| `KITE/BENCH_F_KOMPLEKSLER` (Total) | `122,831` | `6,124,796,668` | `5,841.06 MB` | Master `F_Bench` workspace |
| ├── `00_HAM_GIRDILER` | `14,331` | `2,306,162,985` | `2,199.33 MB` | Contains the `5,584` canonical prepared complex files (`548,958,764` B — **100% bundled** in `fbench-v1.0.0-bfhc01-prepared-inputs-1396.tar.gz`) plus `1,757,204,221` B of unstandardized crystal protein/PDBQT/Boltz YAML intermediates |
| ├── `01_DOCKED_LIGANDLAR` | `16,630` | `66,275,303` | `63.21 MB` | Historical baseline top-1 docked ligand SDFs (**100% bundled** in `MANUSCRIPT_REPRODUCIBILITY/fbench-v1.0.0-bfhc01-docked-ligands-and-sonuclar-3seed.tar.gz`, `55,213,341` B, `SHA-256: b74d6b74a6e5b8b4d7d5e1e7471a54ba4f9fc14ce524804f6e073f0f5b98279d`) |
| ├── `02_KOMPLEKSLER` | `16,630` | `1,309,106,699` | `1,248.46 MB` | Derived visualization concatenations (`.pdb.gz`) of `receptor.pdb` + docked ligand |
| ├── `03_SONUCLAR` | `24` | `10,198,341` | `9.73 MB` | Frozen task tables (`tum_gorevler.tsv`, Record-24 Boltz-2 P4 rescue tables — **100% bundled**) |
| ├── `04_ANALIZ` | `148` | `48,588,560` | `46.34 MB` | Earlier stage analysis figures and reports (**100% bundled**) |
| └── `05_HAM_CIKTILAR` | `75,060` | `2,384,431,091` | `2,273.97 MB` | All `75,060` raw comparator output files (**100% bundled** in `MANUSCRIPT_REPRODUCIBILITY/fbench-v1.0.0-bfhc01-comparator-raw-outputs-05-ham-ciktilar.tar.gz`, `659,007,173` B, `SHA-256: 428464410103f33687101e94a8ec907cbdf7411dc9031cdca097142ec46915bf`) |
| `KITE/data/bench_f` (Total) | `15,526` | `3,881,302,199` | `3,701.50 MB` | `selected.jsonl` (`3,143,610` B — **bundled** in `fbench_dataset/`) + all `15,520` raw `.cif.gz` files in `raw/` (`3,868,866,722` B, verified `15,520/15,520` against `files.jsonl` with `0` mismatches) + `6` selection manifests (`12,435,477` B, where `manifest.jsonl`, `selected.jsonl`, and `selected_ids.txt` each contain **`1,515` historical upstream selector rows/IDs** prior to the frozen `BFHC-01` `1,512`-complex panel in `BFHC01_FROZEN_PANEL_MANIFEST_PORTABLE.json`) **100% bundled** under Layer 1 (`upstream_raw_public_downloads`) in `MANUSCRIPT_REPRODUCIBILITY/fbench-v1.0.0-bfhc01-upstream-rcsb-raw-downloads.tar.gz` (`3,793,776,930` B, `SHA-256: 8131fc5c82a0847e0dfb7c54847cd5a1e68ea8645447db91064bf6dfc8cc444c`, `15,913` total files / `3,942,233,612` B uncompressed including `External-60` raw RCSB/CCD files) |
| `KITE/artifacts/20261010T093951Z_bench_f_select` | `24,342` | `317,694,487` | `302.98 MB` | `F0` selection workflow (`protocol_freeze.json`, `selector_final_frozen.py`, `cluster_map.json` — **bundled**) |
| `KITE/artifacts/20261010T152726Z_bench_f1` | `6,994` | `475,975,154` | `453.93 MB` | `F1` parsing workflow (`summary.json`, `boltz_stats_summary.json` — **bundled**) |
| `KITE/artifacts/20261010T190500Z_bench_f2_prep` | `4,655` | `1,205,263,698` | `1,149.43 MB` | `F2` preparation workflow (`preparation_summary.json`, `failure_details_scope_v2.json`, `f1.py`, `f2_prep.py` — **bundled**) |
| `KITE/artifacts/20261010T231659Z_bench_f2_gnina_boltz` | `2,458` | `385,088,840` | `367.25 MB` | `F2` GNINA/Boltz protocol freeze (`protocol_freeze.json` — **bundled**) |
| `02_p4_scope_audit` (V9) | `6` | `3,221,597` | `3.07 MB` | Complete `K06`/`P4` stereochemical audit CSVs & scripts (**100% bundled**) |
| `03_reproducibility_capsule` (V9) | `198` | `52,726,415` | `50.28 MB` | Sealed V9 Reproducibility Capsule (`KITE3_BFHC01_V9_Reproducibility_Capsule.zip`, `5,743,329` B, `190` files) |

### 5.2 Local Upload-Ready Zenodo `F_Bench` Dataset Archives (`zenodo_uploads/fbench_dataset/`)

Both upload-ready dataset archives have been built and verified in `KITE3_RELEASE_CANDIDATE_20261115/zenodo_uploads/fbench_dataset/`:

1. **`fbench-v1.0.0-bfhc01-manifests-curation-and-reconstruction.zip`**
   - **Compressed Size:** `2,704,742` bytes (`2.58 MB`; `27,303,412` bytes uncompressed across `45` files)
   - **SHA-256:** `0fc4194c1382cb64d59d35224f1361fcb39e027064e9cdcb21d5ba820ef9e273`
   - **Contents:** All frozen `1,512`-complex panel manifests (`BFHC01_FROZEN_PANEL_MANIFEST.json`, `BFHC01_FROZEN_PANEL_MANIFEST_PORTABLE.json`, `BFHC01_FROZEN_PANEL_MANIFEST_RELATIVE_1512.json`, `PANEL_PDB_MANIFEST.csv`), the `1,515`-row historical upstream selector ledger (`selected.jsonl` prior to the final `BFHC-01` `1,512`-complex freeze), `F0/F1/F2` protocol freezes and `selector_final_frozen.py`, `116`-case prep-failure accounting (`FAILURE_116_AND_METHOD_STATUS_ACCOUNTING_V6.json`), denominator/multiplicity tables (`INDEPENDENT_DATASET_UNITS_AND_DENOMINATORS.json`, `CLUSTER_977_VS_956_RECONCILIATION_V6.json`), `P4` stereochemical audit CSVs (`P4_BOLTZ691_TASK_AUDIT.csv`, `P4_BOLTZ691_UNIQUE_LIGAND_AUDIT.csv`), reconstruction/evaluation scripts (`f1.py`, `f2_prep.py`, `f3_record24.py`, `bfhc01_rmsd_core.py`), and standalone verifier `verify_fbench_dataset_package.py`.
2. **`fbench-v1.0.0-bfhc01-prepared-inputs-1396.tar.gz`**
   - **Compressed Size:** `119,141,710` bytes (`113.62 MB`; `548,958,764` bytes uncompressed across `5,584` complex files + `3` root metadata files = `5,587` members)
   - **SHA-256:** `fc587bbda74ccd06b88ec2cae1972cb4a2523ad582557434665d09b872b630b9`
   - **Contents:** Clean relative `<PDB_ID>/{receptor.pdb, query.sdf, box.json, kristal_ligand.sdf}` (`kristal_ligand.sdf` is for post-docking evaluation reference only, never passed as `--ligand` to the portable CLI `python launcher/kite3_cli.py`) plus `PREPARED_INPUTS_1396_MANIFEST.json` for all `1,396` runnable `F_Bench` complexes, 100% SHA-256 verified against `BFHC01_FROZEN_PANEL_MANIFEST.json`, making the Zenodo `F_Bench` dataset deposit completely self-contained for running docking benchmarks via `python launcher/kite3_cli.py` (`run` and `batch`)!
