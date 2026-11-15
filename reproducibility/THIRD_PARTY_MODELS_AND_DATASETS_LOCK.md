# Third-Party Models, Engines, Toolchains, and Datasets Lock (`KITE3` v1.0.0-bfhc01)

## 1. Redistribution Policy & Offline Completeness Classification

Every computational dependency and dataset used in the KITE3 / BFHC-01 study is classified under one of three explicit reproducibility tiers:

- **`fully_offline_with_zenodo_bundle`**: All required inputs, code/binaries, weights, or archived measured outputs are included inside the KITE3 Software Release + Zenodo `F_Bench` Dataset + Zenodo `MANUSCRIPT_REPRODUCIBILITY` bundle.
- **`requires_pinned_external_download`**: Requires downloading a publicly available third-party executable or model checkpoint verified by its exact cold-disk SHA-256 digest below (`GNINA v1.3.3`, `AutoDock Vina v1.2.7`, `QuickVina 2.1`, `Boltz-2 v2.2.1` + `boltz2_conf.ckpt`, `UCSF ChimeraX`).
- **`requires_licensed_dataset_registration`**: Applies specifically to **Path 2 fresh docking on `CASF-2016` (`seen-DEV 271`) 3D coordinates**, which must be obtained by registering at `http://www.pdbbind-plus.org.cn/casf` and verified against the 813-job SHA-256 pins in `NORMALIZED_C1_EXPORT_INPUTS_813.json`. Path 1 OOF calibration and ablation table verification is `fully_offline_with_zenodo_bundle`.

---

## 2. First-Party KITE3 Weights & Compiled Binaries (Bundled, Apache-2.0)

| Artifact Relative Path | Role | Size (Bytes) | Cold-Verified SHA-256 | Classification |
| :--- | :--- | ---: | :--- | :--- |
| `weights/src/calibrated_weights.json` | Track-1 linear/physics weights | `2,608` | `5c4df40f36528ada67d18efbd5a5d89c12bb1fdf5842f260ef96d2a136a7666c` | `fully_offline_with_zenodo_bundle` |
| `weights/src/track2/calibrated_weights.json` | Track-2 linear/physics weights | `2,783` | `ebc7e71a317bbc7359c4a562d6576fc21e8a9389101ddea420e97b5e2e92b69b` | `fully_offline_with_zenodo_bundle` |
| `bin/windows-x86_64/kite3_c1.exe` | KITE3 C1 Windows PE32+ | `3,382,784` | `f18b63cbc71895ede5c3e7f93dbbb308460f12de7b9114a8f29f0d0f0e14811e` | `fully_offline_with_zenodo_bundle` |
| `bin/windows-x86_64/kite3_arm_a.exe` | KITE3 Arm A Windows PE32+ | `3,422,208` | `b7707554b80047e771da255f915a7e539ad5ee557ebb597361d06e9e6c2d4c7f` | `fully_offline_with_zenodo_bundle` |
| `bin/linux-x86_64/kite3_c1` | KITE3 C1 Linux ELF64 (`GLIBC_2.34+`) | `3,467,288` | `69c4f484bf52b961a0209d80feb7cd8c0bf90b5bb569e7c3eadeb7912b6e47eb` | `fully_offline_with_zenodo_bundle` |
| `bin/linux-x86_64/kite3_arm_a` | KITE3 Arm A Linux ELF64 (`GLIBC_2.34+`) | `3,506,480` | `316aa8ee3c7ab8ee9d5b6c51e5fc9b90e481d8e6724a1c7836d91dc6af330694` | `fully_offline_with_zenodo_bundle` |
| `bin/linux-x86_64/bfhc01_rust_nms_helper` | Stage-2 B1/B2/B3 NMS helper ELF64 | `1,412,592` | `5967b12f549e9c41b126a737937cf1b37cff95fa38303d706712ecfe507b9a16` | `fully_offline_with_zenodo_bundle` |

---

## 3. External Third-Party Engines & Model Checkpoints (Not Redistributed)

| Tool / Checkpoint | Exact Version | License | Size (Bytes) | Cold-Verified SHA-256 | Path 1 (Archived Data) | Path 2 (Fresh Execution) |
| :--- | :--- | :--- | ---: | :--- | :--- | :--- |
| `gnina.cuda12.8.static` | `1.3.3` (`master:6fe1ce2+`, Oct 22 2025) | Apache-2.0 / GPL-2.0 | `2,056,131,000` | `3340c1f49cd3c7c84d8699182a1c6af13c7fa2a22448d1204640446106f72172` | `fully_offline_with_zenodo_bundle` | `requires_pinned_external_download` |
| `vina_1.2.7_win.exe` | `1.2.7` (Windows AMD64 PE) | Apache-2.0 | `1,233,920` | `e0c4b2715e0c1a74f6e92d0f3be0328ac97542eafbc111e6b1efad897a73cce5` | `fully_offline_with_zenodo_bundle` | `requires_pinned_external_download` |
| `vina_1.2.7_linux_x86_64` | `1.2.7` (Linux x86_64 ELF) | Apache-2.0 | `4,056,088` | `f31f774f723bba7bbe6e9d1c47577020eea9a8da16424284c043d22593570644` | `fully_offline_with_zenodo_bundle` | `requires_pinned_external_download` |
| `qvina2.1` | `2.1` (Linux x86_64 ELF) | Apache-2.0 | `4,277,120` | `bc1f908869181d17b48c9a9b4c2a28cce5264ccf3053e15bce32bb5baf83b43d` | `fully_offline_with_zenodo_bundle` | `requires_pinned_external_download` |
| `boltz2_conf.ckpt` | `Boltz-2 v2.2.1` | MIT | `2,286,561,469` | `090e82ac8c92f5e943fa1b39e7410a44027bea7243c0bbb3caa67a77fc1428e1` | `fully_offline_with_zenodo_bundle` | `requires_pinned_external_download` |
| `boltz2_aff.ckpt` | `Boltz-2 v2.2.1` | MIT | `2,062,139,170` | `dcc5cd3722b1c9eaa34267e4ae32f55cbbf1963f4c19319381ccfa30fdd2ca9e` | `fully_offline_with_zenodo_bundle` | `requires_pinned_external_download` |

### Boltz-2 Input Bundle & Original Frozen MSA Archive Verification
- **Bundled Sealed Input Package (`boltz_colab_package.tar.gz`)**: `1,057,582` B, SHA-256 `9ce684d4a2f04dcfcb9b77b3be9e9321773425bdd060ccaf37b5182621d02763` (`supplied_and_hash_verified` in `zenodo_uploads/MANUSCRIPT_REPRODUCIBILITY/boltz_colab_package.tar.gz`; contains `cases/*.yaml`, `sequences_unique.fasta` [1,251 unique sequences], `chain_sequences.json`, `tasks.json`, `protocol.json`, `fetch_msas_wsl.sh`, `boltz_runtime.py`, `Boltz_Colab.ipynb`, `MANIFEST_SHA256.json`).
- **Bundled Original Frozen MSA Archive (`kite_benchf_msas.tar.gz`)**: Original frozen MSA archive supplied and SHA-256 verified in `MANUSCRIPT_REPRODUCIBILITY/kite_benchf_msas.tar.gz` (`1,635,360,166` B, SHA-256 `fcbe8e37a0c8b0cff78d6b86a92f68cc57a50a23cd8083e7916f41900afda523`, `2,503` members across `1,251` unique sequences, `MSA_MANIFEST_SHA256.json` `3454f65fed14abe3c381c96f8e357f557ced58a6faaea277edc4a51d19d1f5a2`).
- **Verification & Execution Boundary**:
  - Inputs and original MSAs (`boltz_colab_package.tar.gz` and `kite_benchf_msas.tar.gz`): **`supplied_and_hash_verified`**.
  - Archived Boltz-2 3D predicted structures (`05_HAM_CIKTILAR/<PDB>/<seed>/BOLTZ2/<PDB>_model_0.cif` + `confidence_<PDB>_model_0.json`, `01_DOCKED_LIGANDLAR/<PDB>/<PDB>_boltz2_<seed>.sdf`, and `derived_boltz2_k24/`), Kabsch pocket alignment, P4 stereochemical rescue (`691` tasks), PoseBusters checks, and all manuscript tables/figures (Path 1): **`tested` and `fully_offline_with_zenodo_bundle`**.
  - Fresh full-panel Boltz-2 GPU inference (Path 2): **`not_independently_rerun`** (full Boltz-2 fresh GPU inference was not re-executed during release packaging; requires external `Boltz-2 v2.2.1` CUDA GPU runtime and external checkpoint weights `boltz2_conf.ckpt` [`090e82ac8c92f5e943fa1b39e7410a44027bea7243c0bbb3caa67a77fc1428e1`]).

---

## 4. Datasets & Cohort Selection / Task-Slot Specifications

- **`F_Bench` (`1,512` full / `1,478` primary / `1,396` runnable complexes, CC-BY-4.0)**:
  - **Frozen `F0` Selection Thresholds (`protocol_freeze.json` & `selector_final_frozen.py`)**: Derived from public RCSB PDB entries with `release_from = "2023-06-01"` and `release_to = "2026-09-30"`, `method = "X-RAY DIFFRACTION"`, `resolution_max = 2.5` Å, `r_free_max = 0.3`, `rscc_min = 0.9`, `completeness = 1.0`, `formula_weight_min = 200`, `formula_weight_max = 800`, `heavy_max = 85`, `plinder_min_heavy = 5`, `plinder_min_c = 2`, `plinder_max_charge = 6`, `plinder_max_linker = 12`, `elements = ["C", "H", "N", "O", "S", "P", "F", "Cl", "Br", "I"]`, `distance = 4.0` Å, `cluster_cap = 3`, `sequence_identity = 0.3`, `coverage = 0.5`, `cov_mode = 0`, `ligand_tanimoto = 0.7` (`fingerprint_bits = 2048`, `fingerprint_radius = 2`), `total_min = 1000`, `new_target_min = 200`, and PLINDER `ligand_utils.py` / `artifacts_badlist.csv` commit `a59a88668bdede857fc51ef5d3606eb0b0f25504`.
  - All prepared docking inputs (`fbench-v1.0.0-bfhc01-prepared-inputs-1396.tar.gz`), Boltz-2 inputs & MSAs (`boltz_colab_package.tar.gz`, `kite_benchf_msas.tar.gz`), and all 8 benchmark arms' measured poses, scores, and task tables across `3` seeds (`20261201, 20261202, 20261203`; `4,188` runnable tasks) are bundled (`fully_offline_with_zenodo_bundle`).
- **`External-60` (`60` disjoint complexes, CC-BY-4.0)**:
  - Derived from public RCSB PDB entries (`0/60` overlap with `seen-DEV 271` and `F_Bench 1,512`; `30` `R9_BLIND30` + `30` `R12_EXTERNAL_MEDIUM30`).
  - **Task & Method-Slot Accounting**: `60` complexes × `3` seeds (`42, 142, 242`) = **`180` unique complex-seed tasks** (`180` rows in wide `EXTERNAL60_PER_TASK_TABLE.csv`). The KITE3 `2×2` factorial (`C1`, `A`, `C1+CNN`, `A+CNN`) comprises **`720` method-task evaluation slots** (`360` Stage-1 native docking executions = `180 C1 + 180 A`, plus `360` Stage-2 GNINA `--score_only` pool rescores = `180 C1+CNN + 180 A+CNN`). Separately, wide `EXTERNAL60_PER_TASK_TABLE.csv` includes `3` selected historical baseline column groups (`VINA`, `QVINA2`, `KITE3_R8B` = `540` baseline method-task cells; `7` total method column groups = `1,260` method-task cells in the wide CSV).
- **`CASF-2016 / PDBbind` (`seen-DEV 271` / `C22` cohort, `813` blocks across `4` Group-OOF folds)**:
  - Receptor and ligand 3D coordinate files are governed by the restricted CASF-2016 / PDBbind license (`http://www.pdbbind-plus.org.cn/casf`) and are **never redistributed** (`requires_licensed_dataset_registration` for Path 2 redocking).
  - **Group-OOF Fold Accounting (`c22_fold_manifest.json`)**: `n_complexes = 271`, seeds **`2026, 2027, 2028`** (`n_blocks = 813`), `n_connected_components = 4`, **`n_folds = 4`** (`n_outer_folds = min(5, len(components)) = 4`, validation block counts `768 / 15 / 15 / 15`). Input file SHA-256 digests (`NORMALIZED_C1_EXPORT_INPUTS_813.json`), 4-fold group assignments (`FOLD_MANIFEST.json` / `c22_fold_manifest.json`), and all OOF calibration and ablation tables are bundled in `dev271-v1.0.0-bfhc01-oof-ablation-and-input-pins.tar.gz` (`fully_offline_with_zenodo_bundle` for Path 1).
- **`R06` Controlled Workstation Speed Benchmark (`96` stratified `F_Bench` complexes, `32` per stratum)**:
  - Evaluated at single fixed seed **`20261201`** (`96` tasks per arm). All raw poses, telemetry, logs, and pre-NMS traces are bundled in `r06-speed96-v1.0.0-bfhc01-raw-telemetry-and-logs.tar.gz` and `r06-speed96-v1.0.0-bfhc01-prenms-traces.tar.gz`.
- **Technical `1A30` Release CLI Smoke Fixture (`fixtures/1a30/`, `presets/*.json`)**:
  - Uses separate release CLI smoke default **`seed = 20261201`**.
- **`figures4papers` R Helper (`third_party/LICENSE.figures4papers.txt`)**: Licensed under **CC BY-NC 4.0** (Attribution-NonCommercial 4.0 International) inside `v9-manuscript-analysis-and-figure-sources.zip`.

---

## 5. Toolchain & Environment Version Reconciliation (`historical_claimed_in_capsule_text` vs `actual_probed_and_replay_verified`)

| Toolchain Component | `historical_claimed_in_capsule_text` | `actual_probed_and_replay_verified` | Reconciliation Note |
| :--- | :--- | :--- | :--- |
| **R Statistical & Grid Figure Runtime** | `R 4.5.2 (2025-10-31 ucrt, x86_64-w64-mingw32)` (`data.table`, `jsonlite`, `grid`, `grDevices`, `stats`, `graphics`) | **`R version 4.6.2 (2026-10-29 ucrt)`** with **`data.table 1.18.6.1`**, **`jsonlite 2.0.0`**, `grid`, `grDevices`, `stats`, `graphics` | Capsule `ENVIRONMENT_AND_TOOL_VERSIONS.json` contained a clerical text string `"R 4.5.2 (2025-10-31 ucrt)"`; the actual R runtime used in V6/V9 standalone out-of-tree verification and verified live today is `R 4.6.2 (2026-10-29 ucrt)` (`data.table 1.18.6.1`, `jsonlite 2.0.0`). |
| **Windows Python Analysis & Plotting** | `Python 3.13.5` (`numpy 2.3.1`, `scipy 1.16.0`, `pandas 2.3.1`, `matplotlib 3.10.3`) | **`Python 3.13.5`** (`numpy 2.3.1`, `scipy 1.16.0`, `pandas 2.3.1`, `matplotlib 3.10.3`) | Exact match between capsule metadata and live probed Windows Python environment. |
| **Rust Engine Compiler & Linker** | `rustc 1.99.1 (58cf8f9c3 2026-10-13)`, `cargo 1.99.1 (f50f82742 2026-09-29)`, `LLVM 23.1.1`, `ziglang 0.15.2` *(earlier V6 `ENVIRONMENT_LOCK.json` had a clerical text string citing `rustc 1.93.0` / `msvc`)* | **`rustc 1.99.1 (58cf8f9c3 2026-10-13)`**, `cargo 1.99.1`, `LLVM 23.1.1`, `x86_64-pc-windows-gnu` (`zig cc 0.15.2`) & `x86_64-unknown-linux-gnu` (`GCC 13.3.0`, `GLIBC_2.34`) | Verified in `BUILD_PROVENANCE.json` and via static PE/ELF binary header inspection. |
| **WSL2 Chemoinformatics & PoseBusters** | `Ubuntu 24.04 LTS`, `Python 3.12.3`, `RDKit 2025.09.4`, `PoseBusters 0.6.5`, `Meeko 0.8.0` | **`Ubuntu 24.04 LTS` (`Linux 6.6.87.2-microsoft-standard-WSL2`)**, `Python 3.12.3`, `RDKit 2025.09.4`, `PoseBusters 0.6.5`, `Meeko 0.8.0` | Exact match between capsule metadata and live probed WSL2 environment. |
| **GNINA Stage-2 & Standalone Engine** | `GNINA 1.3.3 (master:6fe1ce2+, built Oct 22 2025)`, SHA-256 `3340c1f49cd3c7c84d8699182a1c6af13c7fa2a22448d1204640446106f72172` | **`gnina.cuda12.8.static` `v1.3.3` (`master:6fe1ce2+`, Oct 22 2025)**, `2,056,131,000` B, SHA-256 `3340c1f49cd3c7c84d8699182a1c6af13c7fa2a22448d1204640446106f72172` | Verified on cold disk and via `kite3 doctor --require-cnn` and 8-mode cross-platform validation. |
| **Boltz-2 Co-Folding Baseline & Assets** | `Boltz-2 2.2.1` (historical inference on TUBITAK ULAKBIM TRUBA ARF-ACC NVIDIA H100 80 GB VRAM) | **`Boltz-2 v2.2.1`** cold-verified checkpoints (`boltz2_conf.ckpt` `090e82ac...`, `boltz2_aff.ckpt` `dcc5cd37...`), input package (`boltz_colab_package.tar.gz` `9ce684d4...`), and original frozen MSA archive (`kite_benchf_msas.tar.gz` `fcbe8e37...`, `2,503` members) | All input packages, original MSAs, and archived 3D predictions are cold-hash-verified; fresh full-panel GPU inference was not re-executed during release packaging. |

---

## 6. Layer-1 Upstream Raw Public RCSB PDB / wwPDB CCD Snapshot & Complete V9 Manuscript Sources

- **Layer-1 (`upstream_raw_public_downloads`) Frozen Snapshot (`fbench-v1.0.0-bfhc01-upstream-rcsb-raw-downloads.tar.gz`)**:
  - **Bundled Path**: `zenodo_uploads/MANUSCRIPT_REPRODUCIBILITY/fbench-v1.0.0-bfhc01-upstream-rcsb-raw-downloads.tar.gz`
  - **Size & Digest**: `3,793,776,930` B (`3.533` GiB), SHA-256 `8131fc5c82a0847e0dfb7c54847cd5a1e68ea8645447db91064bf6dfc8cc444c`
  - **Contents (`15,913` files, `3,942,233,612` B uncompressed, CC0-1.0 upstream)**:
    - `data/bench_f/raw/*`: all `15,520` raw `.cif.gz` files (`<PDB>.cif.gz` + `<PDB>-assembly1.cif.gz`, `3,868,866,722` B), 100% cross-verified (`0` mismatches) against `data/bench_f/files.jsonl`.
    - `data/bench_f/{files.jsonl, manifest.jsonl, selected.jsonl, selected_ids.txt, missing_reference_fp_matches.jsonl, missing_reference_fp_matches_ids.txt}`: `6` curation/selection files (`12,435,477` B; `manifest.jsonl`, `selected.jsonl`, and `selected_ids.txt` contain `1,515` historical upstream selector rows/IDs prior to the frozen BFHC-01 `1,512`-complex panel in `BFHC01_FROZEN_PANEL_MANIFEST_PORTABLE.json`).
    - `external60/ccd_cache/*.cif`: `141` wwPDB Chemical Component Dictionary `.cif` files (`1,085,241` B).
    - `external60/r12_medium30_raw_rcsb/*` + `external60/r12_medium30_ledgers/*`: `132` raw RCSB `.pdb` and `_ideal.sdf` files (`40,976,213` B, cross-verified against `SOURCE_DOWNLOAD_AND_QUALITY_LEDGER.jsonl` with `0` mismatches) plus `5` curation ledgers.
    - `external60/r9_blind30_raw_rcsb_structures/*`: `109` raw RCSB `.pdb`, `_ideal.sdf`, and metadata JSON files (`17,853,786` B).
- **Complete V9 Manuscript `.tex`/`.bib`/R Sources & Compiled Deliverables (staged in `zenodo_uploads/MANUSCRIPT_REPRODUCIBILITY/`)**:
  - `KITE3_BFHC01_V9_LaTeX_ve_R_Kaynak.zip`: `38,173,275` B, SHA-256 `9cc192ea5b844b936550f89439ea8e3e798975a88e16e7c1e8e00766d55ec1e7` (`186` members including `V9_LaTeX/main.tex`, `V9_LaTeX/references.bib`, `V9_LaTeX/images/*.pdf`, and `R_V9/*`; distinct from the `138`-member analysis/figure subset `v9-manuscript-analysis-and-figure-sources.zip`; compiles via `cd V9_LaTeX && tectonic -X compile main.tex`).
  - `KITE3_BFHC01_Turkce_Makale_V9.pdf`: `3,655,491` B, SHA-256 `1f577788539799f7a10f0d59024c13ead13c8aa631e7f03a040bb6b57f635082`.
  - `KITE3_BFHC01_Turkce_Makale_V9.docx`: `3,580,180` B, SHA-256 `cccba0325a67543ed84b5eb58526fd681633f5b76ac77cf2740cb2a6cdba4ab7`.
