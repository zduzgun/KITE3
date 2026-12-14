# KITE3 v1.1.0-bfhc01: Budgeted Conformational Search and Pre-NMS Pose Selection for Protein-Ligand Docking

**Author:** Zekeriya Düzgün  
**Version:** `1.1.0-bfhc01`  
**Software License:** Apache License, Version 2.0 (`Apache-2.0`, local open-source release candidate)<br>
**Companion `F_Bench` Dataset License:** Creative Commons Attribution 4.0 International (`CC-BY-4.0`)  
**Repository:** `https://github.com/zduzgun/KITE3` *(dedicated KITE3 repository; distinct from `zduzgun/kite2` and `zduzgun/kite-judge`)*

---

## 1. Overview

**KITE3** (`v1.1.0-bfhc01`) is a dual-track torsion-manifold molecular docking engine written in Rust (`edition 2024`) with a pure-Python 3.9+ portable command-line launcher (`kite3` / `kite3.cmd` / `kite3.ps1`). It implements the controlled $2 \times 2$ factorial docking architecture evaluated across the post-2023 **`F_Bench`** benchmark (`1,512` frozen selected complexes / `976` MMseqs2 30% sequence-identity clusters; `1,478` primary complexes / `956` clusters; `1,396` runnable complexes × 3-seed protocol `seeds = [20261201, 20261202, 20261203]` = `4,188` docking runs and `4,083` symmetry-valid evaluated slots), the PDB-ID-disjoint **`External-60`** validation panel (`60` complexes × `3` seeds `seeds = [42, 142, 242]` = `180` unique complex-seed tasks; `720` KITE3 `2×2` method-task evaluation slots = `360` Stage-1 native docking executions + `360` Stage-2 GNINA `--score_only` pool rescores, plus `3` historical baseline column groups `VINA`, `QVINA2`, `KITE3_R8B` = `540` baseline cells; `1,260` total method-task cells in wide `EXTERNAL60_PER_TASK_TABLE.csv`), and the **`CASF271_SEEN_DEV` (`C22`)** mechanism/calibration panel (`271` complexes × `3` seeds `seeds = [2026, 2027, 2028]` = `813` blocks across **`4` strict connected-component outer GroupKFold folds** with validation block counts `768 / 15 / 15 / 15` in `c22_fold_manifest.json`):

1. **Conformational Search Axis (Stage-1 Fast Grid Solver under Equal `[52, 27]` Evaluation Ceiling):**
   - **Arm `C1` (`kite3_c1`):** Fixed-step `[52, 27]` diagonal ADADELTA local optimizer (`133` grid evaluations per walker across `walkers=192`, `steps=50`, `cycles=3` multi-temperature basin-hopping Monte Carlo).
   - **Arm `A` (`kite3_arm_a`):** Budget-matched `[52, 27]` internal-coordinate two-loop L-BFGS optimizer ($m_{\text{hist}} = 5$ curvature pairs on $\mathbb{R}^3 \times SO(3) \times \mathbb{T}^m$, $d = 6 + m$, with 4-trial Armijo backtracking and early stopping).
   - Both arms share identical **Strategy-B** dual-conformer-frame seeding (**Track-1** input conformer frame + **Track-2** Morgan/Weisfeiler-Lehman canonical all-trans/PCA frame + conditional groove and $m \ge 6$ ring-bridge branches), identical all-atom pairwise refinement (`E_detail`), and identical 7-condition internal geometry validity checks (`V_phys`, including the `4.18 Å` single-rotor/planar-trans 1–5 distance-geometry guard).
2. **Pre-NMS Pose Selection Axis (Stage-2 Ranking of the Full Pre-NMS Union Pool $U_{\text{union}}$):**
   - **Native `S_R8` (`C1` and `A`):** Ranks the Stage-1 active pre-NMS union candidate pool $U_{\text{union}}$ (`pre_nms_trace.json`) using the frozen native `S_R8` physical/geometric selector (`S_B0 - 3 U_tor* + 6 [v_max* - 1]+`), followed by Stage-2 symmetry-aware `0.25 Å` deduplication ($K_{\text{dedup}}$) and `1.50 Å` greedy heavy-atom symmetry NMS ($K_{\text{NMS}}$, $\le 10$ poses).
   - **Pre-NMS Frozen 3D CNN (`C1+CNN` and `A+CNN`):** Exports the **entire pre-NMS union pool $U_{\text{union}}$** (`pool_poses.sdf`, ~107–108 candidates/task) via `bfhc01_rust_nms_helper prepare-and-verify`, evaluates every candidate with **external frozen `GNINA v1.3.3` (`--score_only --cpu 1`, built-in `default_ensemble`, zero coordinate modification and zero local parameter training)**, and ranks $U_{\text{union}}$ by $-\text{CNNscore}$ followed by the identical `0.25 Å` deduplication + `1.50 Å` greedy symmetry NMS via `bfhc01_rust_nms_helper select-b3`. *(Rescoring only post-NMS top-10 poses does not implement the KITE3 `+CNN` protocol and is prohibited.)*

---

## 2. Support Matrix & Honest Platform Boundaries

| Mode | Preset | Windows 10/11 (`x86_64`) | Linux (`x86_64`, `glibc >= 2.34`) | External Tools Required at Runtime |
| :--- | :--- | :--- | :--- | :--- |
| **`C1`** | `presets/c1.json` | Native `PE32+` (`kite3_c1.exe`) | Native `ELF64` (`kite3_c1`) | None (Python 3.9+ standard library only) |
| **`A`** | `presets/a.json` | Native `PE32+` (`kite3_arm_a.exe`) | Native `ELF64` (`kite3_arm_a`) | None (Python 3.9+ standard library only) |
| **`C1+CNN`** | `presets/c1_cnn.json` | **Hybrid:** Native `PE32+` Stage-1 + **WSL2 Linux Stage-2** (`GNINA 1.3.3` + `bfhc01_rust_nms_helper`) | Native `ELF64` Stage-1 + Linux Stage-2 (`GNINA 1.3.3` + `bfhc01_rust_nms_helper`) | External `GNINA v1.3.3` (`gnina.cuda12.8.static`), CUDA 12.8 / cuDNN 9 (`libcudnn.so.9`), and WSL2 on Windows |
| **`A+CNN`** | `presets/a_cnn.json` | **Hybrid:** Native `PE32+` Stage-1 + **WSL2 Linux Stage-2** (`GNINA 1.3.3` + `bfhc01_rust_nms_helper`) | Native `ELF64` Stage-1 + Linux Stage-2 (`GNINA 1.3.3` + `bfhc01_rust_nms_helper`) | External `GNINA v1.3.3` (`gnina.cuda12.8.static`), CUDA 12.8 / cuDNN 9 (`libcudnn.so.9`), and WSL2 on Windows |

- **Linux `GLIBC_2.34` Symbol Floor:** Precompiled Linux ELF64 binaries (`kite3_c1`, `kite3_arm_a`, `bfhc01_rust_nms_helper`) link dynamically against `libc.so.6` and `libm.so.6` with `GLIBC_2.34` symbol versions (Ubuntu 22.04+, Debian 12+, RHEL 9+). Users on older Linux distributions can compile directly from `engines/` via `cargo build --release --locked` and pass `--allow-custom-binaries`.
- **External `GNINA v1.3.3` Asset Pin:** Official GitHub release `v1.3.3` sole asset `gnina.cuda12.8.static` (`https://github.com/gnina/gnina/releases/download/v1.3.3/gnina.cuda12.8.static`, `2,056,131,000` bytes, `SHA-256: 3340c1f49cd3c7c84d8699182a1c6af13c7fa2a22448d1204640446106f72172`). Despite the `.static` suffix, it dynamically requires CUDA 12.8 / cuDNN 9 (`libcudnn.so.9`) shared libraries at runtime (configurable via `--gnina-env-json` / `KITE3_GNINA_ENV_JSON`).
- **Structure Preparation Boundary:** KITE3 native engines read prepared `receptor.pdb`, `query.sdf`, and `box.json` directly without RDKit at runtime. Upstream preparation from raw crystallographic mmCIF/PDB files and 2D SMILES requires host chemistry tools (`RDKit`, `Gemmi`, `OpenMM`, `PDBFixer`).

---

## 3. Quick Start (`fixtures/1a30/`)

Run `./kite3` (Linux/WSL2), `.\kite3.cmd` / `.\kite3.ps1` (Windows), or `python launcher/kite3_cli.py` directly from the extracted platform release archive (`kite3-v1.1.0-bfhc01-windows-x86_64.zip` on Windows; `kite3-v1.1.0-bfhc01-linux-x86_64.tar.gz` on Linux).

> **Distribution & Binary Packaging Note:** A Git clone or `kite3-v1.1.0-bfhc01-source.zip` is a **clean source-only tree (`0` compiled `.exe`/ELF executables)** containing the Rust crates (`engines/`), calibrated weights (`weights/`), Python CLI (`launcher/`), presets, `1A30` fixture, and reproducibility drivers (`reproducibility/`). Ordinary platform-specific native or `+CNN` docking requires **only** your host's matching platform archive (`windows-x86_64.zip` includes the 2 Windows PE32+ engines + the WSL2 Linux `bfhc01_rust_nms_helper`; `linux-x86_64.tar.gz` includes all 3 Linux ELF64 binaries with `0755` executable permissions) — or local compilation via `build_scripts/`. KITE3 can be invoked from **any working directory (`CWD`)**; all user input/output paths are resolved to absolute paths before the native engine runs inside `<install_root>/weights`.

> **Python Packaging Note:** If you wish to install the `kite3` console script into a Python environment, use **editable mode** (`pip install --no-build-isolation --no-deps -e .`) so `launcher/` stays bound to the sibling `presets/`, `weights/`, and `bin/` directories, or pass `--install-root <bundle_dir>` / set `KITE3_INSTALL_ROOT=<bundle_dir>` (an ordinary non-editable `pip install .` copies only `launcher/` into `site-packages/` without the sibling bundle assets).

### 3.1 Verify Environment (`doctor`)
```bash
# Linux / WSL2
./kite3 doctor --mode A

# Windows PowerShell / CMD
.\kite3.cmd doctor --mode A
```

### 3.2 Run Native Docking (`A` or `C1`) on the Bundled `1A30` Fixture
```bash
# Linux / WSL2
./kite3 run \
  --mode A \
  --receptor fixtures/1a30/receptor.pdb \
  --ligand fixtures/1a30/query.sdf \
  --box fixtures/1a30/box.json \
  --out-dir ./out_1a30_a \
  --seed 20261201 \
  --threads 2
```
```powershell
# Windows PowerShell / CMD
.\kite3.cmd run `
  --mode A `
  --receptor fixtures\1a30\receptor.pdb `
  --ligand fixtures\1a30\query.sdf `
  --box fixtures\1a30\box.json `
  --out-dir .\out_1a30_a `
  --seed 20261201 `
  --threads 2
```

### 3.3 Run Two-Stage CNN Rescoring (`A+CNN` or `C1+CNN`)
```bash
# End-to-end Stage 1 + Stage 2 (or pass --reuse-stage1-dir ./out_1a30_a to reuse a verified Stage-1 pool)
./kite3 run \
  --mode A+CNN \
  --receptor fixtures/1a30/receptor.pdb \
  --ligand fixtures/1a30/query.sdf \
  --box fixtures/1a30/box.json \
  --reuse-stage1-dir ./out_1a30_a \
  --out-dir ./out_1a30_a_cnn \
  --gnina-bin /path/to/gnina \
  --gnina-env-json /path/to/env.json
```

---

## 4. End-to-End Manuscript Reproducibility (Path 1 & Path 2) and 3-Record Zenodo Structure

Complete instructions for reproducing every result in the KITE3 V9 manuscript are provided in top-level [`REPRODUCE.md`](REPRODUCE.md), [`docs/BENCHMARK_REPRODUCTION.md`](docs/BENCHMARK_REPRODUCTION.md), and [`DATA_AND_RESULT_REPRODUCTION_MAP.md`](DATA_AND_RESULT_REPRODUCTION_MAP.md) / [`DATA_AND_RESULT_REPRODUCTION_MAP.json`](DATA_AND_RESULT_REPRODUCTION_MAP.json):

1. **Path 1 (Archived Measured Data -> Exact Tables, Full R Statistical Replay, Figures & LaTeX Manuscript — Zero Platform Binaries Required):** Regenerates all `18` manuscript tables, cluster-bootstrap CIs, exact McNemar p-values, `K06/P4` stereochemical audits, `573` lineage token checks, and all `11` manuscript visual deliverables (`Figures 1–5`, `Supplementary Figures S1–S4`, `TOC` + freshly composed `Figure 6` from the 6 archived ChimeraX overlay PNGs + `Fig6G/H` JSONs with exact `PLOTTED_VALUES_V9.json` match and `three_d_molecular_views_rerendered_in_chimerax = false`) directly from the clean source archive + archived `MANUSCRIPT_REPRODUCIBILITY` data (`reproducibility/scripts/reproduce_archived_tables_and_stats.py --rscript <Rscript> --require-r --require-lineage` and `reproducibility/scripts/reproduce_manuscript_figures.py --require-full`) without requiring a GPU or any compiled KITE3 platform binaries (`tested`). Full statistical recomputation executes `R_V6/analyse_v6.R` in an isolated directory (`R 4.6.2 (2026-10-29 ucrt)`, `data.table 1.18.6.1`, `jsonlite 2.0.0`, reconciling the clerical `"R 4.5.2"` text string in capsule `ENVIRONMENT_AND_TOOL_VERSIONS.json`; `9` output files verified with `0` mismatches across all `7,805` total CSV/JSON leaf cells including CSV header cells, corresponding to `7,709` data cells excluding CSV headers). Complete LaTeX manuscript compilation (`cd V9_LaTeX && tectonic -X compile main.tex`) is supplied via `KITE3_BFHC01_V9_LaTeX_ve_R_Kaynak.zip` (`38,173,275` B, `9cc192ea5b844b936550f89439ea8e3e798975a88e16e7c1e8e00766d55ec1e7`).
2. **Path 2 (Upstream Raw RCSB/CCD Snapshot + Prepared Inputs + Frozen Code/Binaries -> Fresh Computational Runs):** `reproducibility/scripts/run_fresh_benchmark_recipes.py` is a **relocatable Path-2 batch-manifest & CLI recipe generator and parser-validator** (`scientific_calls_launched = 0`): it inspects the supplied prepared-input archives, writes **only** `<out-dir>/DRY_RUN_RECIPE_PLAN.json` (containing `24` parser-validated `python launcher/kite3_cli.py run|batch|doctor` `argv` arrays, POSIX/PowerShell command strings, and comparator recipes) plus `10` ready-to-run `kite3_cli.py batch` JSON manifests under `<out-dir>/generated_manifests/` (passing `--inputs-root <extracted-FBench-dir>` and `--external60-inputs-root <extracted-External60-dir>` populates concrete extracted paths rather than symbolic `<FBENCH_INPUTS_ROOT>` / `<EXTERNAL60_INPUTS_ROOT>` placeholders; users then replace `<OUT_DIR>` in the emitted `argv` with the chosen `--out-dir` and execute `python launcher/kite3_cli.py batch ...`, with explicit hardware wall-clock timing and stochastic GPU/conformer trajectory caveats) across `F_Bench` (`1,396` runnable complexes, `<PDB_ID>/{receptor.pdb, query.sdf, box.json}`), `External-60` (`60` complexes, `prepared_cases/<CASE_ID>/{receptor.pdb, query.sdf, box.json}`), `DEV-271` (`271` complexes, requiring user-licensed `CASF-2016`/`PDBbind` academic registration), and `R06` (`96` speed tasks at `seed = 20261201`), backed by the archived upstream RCSB/CCD public download snapshot (`fbench-v1.0.0-bfhc01-upstream-rcsb-raw-downloads.tar.gz`, `3,793,776,930` B, `8131fc5c82a0847e0dfb7c54847cd5a1e68ea8645447db91064bf6dfc8cc444c`, containing all `15,520` `data/bench_f/raw/*.cif.gz` files + the `1,515`-row historical upstream selector snapshot in `data/bench_f/{manifest.jsonl,selected.jsonl,selected_ids.txt}` vs the `1,512`-complex frozen `BFHC-01` benchmark panel in `manifests/BFHC01_FROZEN_PANEL_MANIFEST_PORTABLE.json`, plus `External-60` raw RCSB/CCD snapshots). For `Boltz-2`, both the archived harness (`boltz_colab_package.tar.gz`, `9ce684d4a2f04dcfcb9b77b3be9e9321773425bdd060ccaf37b5182621d02763`) and **original frozen MSA archive (`kite_benchf_msas.tar.gz`, `1,635,360,166` B, SHA-256 `fcbe8e37a0c8b0cff78d6b86a92f68cc57a50a23cd8083e7916f41900afda523`, `2,503` members across `1,251` unique sequences, `MSA_MANIFEST_SHA256.json` `3454f65fed14abe3c381c96f8e357f557ced58a6faaea277edc4a51d19d1f5a2`)** are supplied and SHA-256 verified, while external `Boltz-2 v2.2.1` CUDA GPU runtime + checkpoint weights (`boltz2_conf.ckpt`, etc.) are pinned downloadable prerequisites and **full Boltz-2 fresh GPU inference was not re-executed during release packaging**.
3. **Three-Record Local Zenodo Deposit Architecture (`zenodo/` & `zenodo_uploads/`):**
   - **Software Record (`zenodo/ZENODO_SOFTWARE_DEPOSIT_DRAFT.json`):** Portable Windows `x86_64`, Linux `x86_64`, and source release archives (`v1.1.0-bfhc01`, historical staging only).
   - **`F_Bench` Dataset Record (`zenodo/ZENODO_FBENCH_DATASET_DEPOSIT_DRAFT.json`):** Frozen `1,512`-complex curation manifests + all `1,396` runnable prepared complex input sets (`v1.0.0-bfhc01`, `CC-BY-4.0`, in `zenodo_uploads/fbench_dataset/`).
   - **Complete Manuscript Reproducibility Bundle (`zenodo/ZENODO_MANUSCRIPT_REPRODUCIBILITY_DEPOSIT_DRAFT.json`):** `27`-file master directory (`11,609,361,566` B across `23` archives/deliverables + `4` manifests in `zenodo_uploads/MANUSCRIPT_REPRODUCIBILITY/`) spanning all 7 data layers (`upstream_raw_public_downloads`, `prepared_inputs`, `model_weights`, `model_input_intermediates` including full 3-seed pre-NMS candidate pools & original Boltz-2 MSAs, `predictions`, `task_metrics`, `plotted_aggregates`), the sealed V9 Reproducibility Capsule (`KITE3_BFHC01_V9_Reproducibility_Capsule.zip`, `5,743,329` B, `a7bd53f36981a4236ca842434f2e6357cad553a084f849bbd60b8b2de6cd20f6`), complete `.tex`/`.bib`/R manuscript sources (`KITE3_BFHC01_V9_LaTeX_ve_R_Kaynak.zip`), and accepted V9 PDF/DOCX deliverables.

---

## 5. Repository Layout & Documentation Index

- `ENGINE_ARTIFACT_MANIFEST.json`, `BUILD_MANIFEST.json`, & `PACKAGE_MANIFEST.json`: Machine-readable provenance manifests pinning all `52` tracked engine/weight/build source files (`41` Rust crate sources + `3` weight files + `2` payload specs + `6` build scripts), frozen PE32+/ELF64 binaries, portable CLI modules, and release archive distribution rules.
- `REPRODUCE.md`, `DATA_AND_RESULT_REPRODUCTION_MAP.{json,md}`, & `reproducibility/`: Top-level step-by-step reproduction manual, top-level 7-layer artifact map (`DATA_AND_RESULT_REPRODUCTION_MAP.json` and `DATA_AND_RESULT_REPRODUCTION_MAP.md`), third-party model/dataset lock (`reproducibility/THIRD_PARTY_MODELS_AND_DATASETS_LOCK.{json,md}`), relocatable verification/regeneration scripts (`reproducibility/scripts/`), and verbatim historical R06 workstation speed/E2E campaign scripts (`reproducibility/historical_r06/`).
- `launcher/` & `kite3`, `kite3.cmd`, `kite3.ps1`: Pure-Python 3.9+ portable CLI launcher and OS wrappers (using `wsl.exe -d <distro> --exec` on Windows for direct `argv` transport to WSL2 Stage-2, and pre-flight batch collision/containment guards).
- `presets/`: Frozen scientific configurations (`c1.json`, `a.json`, `c1_cnn.json`, `a_cnn.json`).
- `weights/`: Frozen calibrated linear/physics weights (`src/calibrated_weights.json` [`5c4df40f36528ada67d18efbd5a5d89c12bb1fdf5842f260ef96d2a136a7666c`] and `src/track2/calibrated_weights.json` [`ebc7e71a317bbc7359c4a562d6576fc21e8a9389101ddea420e97b5e2e92b69b`]).
- `engines/`: Frozen Rust crates (`c1_windows_port`, `arm_a_windows_port`, `bfhc01_rust_nms_helper`).
- `build_scripts/`: Portable build scripts for Linux (`ELF64`) and Windows (`PE32+` GNU / custom MSVC).
- `fixtures/1a30/`: Self-contained technical smoke-test fixture (`1A30`, `CASF271_SEEN_DEV`, `in_fbench=false`; zero `kristal_ligand.sdf` runtime leakage).
- `docs/`:
  - [`docs/INSTALLATION.md`](docs/INSTALLATION.md): Detailed OS/glibc/WSL2 `--exec` requirements, binary SHA-256 table, external `GNINA v1.3.3` installation, and source compilation guide.
  - [`docs/USER_MANUAL.md`](docs/USER_MANUAL.md): Complete CLI reference, `--reuse-stage1-dir` SHA-256 provenance verification, batch manifests (`<complex_id>_seed<seed>` default `job_id`), runtime flags, and output schemas.
  - [`docs/BENCHMARK_REPRODUCTION.md`](docs/BENCHMARK_REPRODUCTION.md): Path-1 vs Path-2 reproduction workflows, 7-layer data taxonomy, and 3-record Zenodo deposit overview.
  - [`docs/FBENCH_DATASET_AND_CAPSULE_GUIDE.md`](docs/FBENCH_DATASET_AND_CAPSULE_GUIDE.md): `F_Bench` curation rules, exact V9 denominators (`1,512` / `1,478` / `1,447` / `1,396` / `116` vs `1,515` historical upstream selector rows), chemical/cluster multiplicity, exposure history, and separation from the sealed V9 Reproducibility Capsule.
  - [`docs/RELEASE_GOVERNANCE_AND_PENDING_FIELDS.md`](docs/RELEASE_GOVERNANCE_AND_PENDING_FIELDS.md): Metadata synchronization (`CITATION.cff` & `.zenodo.json`) and pending author fields checklist.
- `zenodo/`: Local Zenodo REST API deposit drafts (`ZENODO_SOFTWARE_DEPOSIT_DRAFT.json`, `ZENODO_FBENCH_DATASET_DEPOSIT_DRAFT.json`, `ZENODO_MANUSCRIPT_REPRODUCIBILITY_DEPOSIT_DRAFT.json`), `PENDING_AUTHOR_FIELDS.json`, and automated validator `validate_zenodo_and_cff.py`.
- `LICENSE`, `NOTICE`, `THIRD_PARTY_NOTICES.md`, `CITATION.cff`, `.zenodo.json`.


---

## License, Commercial Use, Citation & Trademark

### License

KITE3 (`v1.1.0-bfhc01`) is prepared for release under the [Apache License, Version 2.0](LICENSE) (`SPDX-License-Identifier: Apache-2.0`). The license permits academic and commercial use, modification, and redistribution subject to its terms.

Third-party software, model weights, datasets, and other materials retain their respective upstream licenses. See [`NOTICE`](NOTICE) and [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) for component-level details.

> **Repository Status:** Prepared locally under `Apache-2.0` (`zduzgun/KITE3` is currently private pending institutional release confirmation; `0` bundled third-party weights or copyleft libraries).

### Citation

If you use KITE3 (`v1.1.0-bfhc01`) in scientific research, please cite the software release ([`CITATION.cff`](CITATION.cff)) and associated publication as good scientific practice.

### Commercial use

Commercial use of the Apache-2.0-licensed software does not require a separate commercial agreement.

Optional enterprise support, custom integrations, and managed deployment services may be offered separately under independent agreements.

### Trademark

The Apache-2.0 software license does not grant rights to use `KITE`, `KITE Studio`, `KITE Apex`, `KITE Affinity`, or `AssayHub` names, logos, or branding beyond reasonable nominative attribution permitted by applicable law and Section 6 of the license. See [`TRADEMARK_POLICY.md`](TRADEMARK_POLICY.md).
