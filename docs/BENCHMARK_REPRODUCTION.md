# KITE3 Benchmark & Manuscript Reproduction Guide (`docs/BENCHMARK_REPRODUCTION.md`)

> **Private archive · 13 December 2026.** No standalone KITE3 release or deposit is authorized. Historical build records, reproduction instructions and archive descriptions do not authorize distribution. See [LICENSE](../LICENSE).

> [!IMPORTANT]
> **Top-Level Reproduction Entrypoints:** For the complete step-by-step master reproduction manual across the entire V9 manuscript, see top-level [`REPRODUCE.md`](../REPRODUCE.md), the machine-readable [`DATA_AND_RESULT_REPRODUCTION_MAP.json`](../DATA_AND_RESULT_REPRODUCTION_MAP.json) and [`DATA_AND_RESULT_REPRODUCTION_MAP.md`](../DATA_AND_RESULT_REPRODUCTION_MAP.md), and the third-party environment/model lock [`reproducibility/THIRD_PARTY_MODELS_AND_DATASETS_LOCK.json`](../reproducibility/THIRD_PARTY_MODELS_AND_DATASETS_LOCK.json) / [`reproducibility/THIRD_PARTY_MODELS_AND_DATASETS_LOCK.md`](../reproducibility/THIRD_PARTY_MODELS_AND_DATASETS_LOCK.md). For detailed `F_Bench` curation funnel rules and denominator tables, see [`docs/FBENCH_DATASET_AND_CAPSULE_GUIDE.md`](FBENCH_DATASET_AND_CAPSULE_GUIDE.md).

---

## 1. Two Explicit Reproduction Paths: Path 1 (Archived Measured Data) vs. Path 2 (Fresh Computational Runs)

KITE3 separates **exact regeneration of manuscript tables, statistical tests, and figures from archived measured data (Path 1)** from **re-executing computational docking and baseline runs from prepared structural inputs (Path 2)**:

| Dimension | Path 1: Archived Measured Data -> All Tables, Statistics & Figures | Path 2: Prepared Inputs + Frozen Code/Binaries -> Fresh Computational Runs |
| :--- | :--- | :--- |
| **Primary Goal** | Deterministically regenerate every manuscript table, cluster-bootstrap 95% CI, exact McNemar contrast, `K06/P4` stereochemical audit table, `10GW` worked arithmetic trace, and all `11` manuscript visual deliverables (`Fig 1–5`, `Supp Fig S1–S4`, `TOC` + `Fig 6` composite freshly composed from the 6 archived ChimeraX overlay PNGs + `Fig6G/H` JSONs, with `three_d_molecular_views_rerendered_in_chimerax = false` unless re-rendered in UCSF ChimeraX) from archived measured predictions and per-task metrics | Re-run Stage-1 conformational search (`C1`, `A`), Stage-2 pre-NMS `GNINA 1.3.3` CNN rescoring + `select-b3` NMS (`C1+CNN`, `A+CNN`), or external comparators (`Vina`, `QuickVina 2`, `GNINA 1.3.3`, `Boltz-2`) from prepared `receptor.pdb`, `query.sdf`, and `box.json` inputs |
| **Driver Scripts (`reproducibility/scripts/`)** | `verify_reproducibility_bundle.py`<br>`reproduce_archived_tables_and_stats.py` (`--rscript <path> --require-r --require-lineage` for full `R 4.6.2` + lineage recomputation, or `--python-verify-only` subset mode)<br>`reproduce_manuscript_figures.py` (`--require-full` verifies exact `PLOTTED_VALUES_V9.json` match and fresh composition of all `11` visuals) | `run_fresh_benchmark_recipes.py` (`--dry-run` validation and full execution modes) + `./kite3` / `.\kite3.cmd` (`run` and `batch`) |
| **Hardware & GPU Requirement** | Standard CPU workstation (Python 3.9+ standard library for table/statistical verifiers; `Rscript` [`R 4.6.2 (2026-10-29 ucrt)`, `data.table 1.18.6.1`, `jsonlite 2.0.0`] for full isolated `R_V6/analyse_v6.R` statistical replay; `matplotlib`/`numpy`/`scipy` for figures; optional UCSF ChimeraX only if re-rendering 3D molecular surfaces for Fig 6 from `.cxs` sessions) | CPU for native KITE3 `C1`/`A`, `AutoDock Vina`, and `QuickVina 2`; CUDA 12.8 + cuDNN 9 (`libcudnn.so.9`) GPU for `GNINA v1.3.3` (`C1+CNN`, `A+CNN`, standalone `GNINA`) and `Boltz-2` |
| **Numerical Determinism & Caveats** | **Bit-for-bit / exact tabular & statistical match** to all V9 manuscript numbers (`V9_CONTENT_FINAL.json`, `SHA-256: 76be2029ed10c5684435a392ac59d255e11772416656faeb52bd9fa08265f45d`, `333,926` B; `R 4.6.2` isolated regeneration matches all `9` archived R output files across `7,805` leaf cells with `0` mismatches at `1e-9` abs / `1e-10` rel tolerance). Note: if Windows Arial fonts are unavailable on Linux/macOS, `reproduce_manuscript_figures.py` falls back to open-source fonts (`DejaVu Sans` / `Liberation Sans`), preserving identical plotted values with minor glyph-width/kerning differences. | Fixed-seed KITE3 native CPU search (`C1` and `A`) is deterministic for a given binary/seed; however, **wall-clock runtimes (`R06`, `R07`) depend on host CPU/GPU hardware**, and **GPU atomic reductions in external `GNINA` / `Boltz-2` diffusion sampling or fresh RDKit conformer generation on different OS/library builds can introduce stochastic trajectory variation**. |

---

## 2. Three-Record Local Zenodo Deposit Architecture & Per-Cohort Frozen Seeds

To keep software distributions, benchmark structure inputs, and complete manuscript measurement/pose archives cleanly organized and modular, local Zenodo deposits are structured into **three cross-linked records**:

| Zenodo Record | Deposit Draft JSON (`zenodo/`) | Version & License | Staged Archives & Contents |
| :--- | :--- | :--- | :--- |
| **1. KITE3 Software Record** | [`zenodo/ZENODO_SOFTWARE_DEPOSIT_DRAFT.json`](../zenodo/ZENODO_SOFTWARE_DEPOSIT_DRAFT.json) | `1.1.0-bfhc01`<br>Private, no deposit | `kite3-v1.1.0-bfhc01-windows-x86_64.zip` (Windows `PE32+` `C1`/`A` + WSL2 Stage-2 `bfhc01_rust_nms_helper`), `kite3-v1.1.0-bfhc01-linux-x86_64.tar.gz` (Linux `ELF64` `GLIBC_2.34`), and `kite3-v1.1.0-bfhc01-source.zip` (clean source tree; technical `fixtures/1a30` CLI smoke check default `seed = 20261201`) |
| **2. `F_Bench` Dataset Record** | [`zenodo/ZENODO_FBENCH_DATASET_DEPOSIT_DRAFT.json`](../zenodo/ZENODO_FBENCH_DATASET_DEPOSIT_DRAFT.json) | `1.0.0-bfhc01`<br>`CC-BY-4.0` | Staged in `KITE3_RELEASE_CANDIDATE_20261115/zenodo_uploads/fbench_dataset/` (`F_Bench` 3-seed protocol **`seeds = [20261201, 20261202, 20261203]`**):<br>1) `fbench-v1.0.0-bfhc01-manifests-curation-and-reconstruction.zip` (`2,704,742` B, `SHA-256: 0fc4194c1382cb64d59d35224f1361fcb39e027064e9cdcb21d5ba820ef9e273`)<br>2) `fbench-v1.0.0-bfhc01-prepared-inputs-1396.tar.gz` (`119,141,710` B, `SHA-256: fc587bbda74ccd06b88ec2cae1972cb4a2523ad582557434665d09b872b630b9`, all `1,396` runnable complexes × `4` files = `5,584` prepared complex files) |
| **3. Complete Manuscript Reproducibility Bundle** | [`zenodo/ZENODO_MANUSCRIPT_REPRODUCIBILITY_DEPOSIT_DRAFT.json`](../zenodo/ZENODO_MANUSCRIPT_REPRODUCIBILITY_DEPOSIT_DRAFT.json) | `1.0.0-bfhc01`<br>`CC-BY-4.0` (data) / `Apache-2.0` (code) | Staged in `KITE3_RELEASE_CANDIDATE_20261115/zenodo_uploads/MANUSCRIPT_REPRODUCIBILITY/` (`27` files, `11,609,361,566` B):<br>- Sealed V9 Reproducibility Capsule `KITE3_BFHC01_V9_Reproducibility_Capsule.zip` (`5,743,329` B, `SHA-256: a7bd53f36981a4236ca842434f2e6357cad553a084f849bbd60b8b2de6cd20f6`)<br>- Layer-1 (`upstream_raw_public_downloads`) read-only snapshot of study-specific public `RCSB PDB` / `wwPDB CCD` upstream downloads `fbench-v1.0.0-bfhc01-upstream-rcsb-raw-downloads.tar.gz` (`3,793,776,930` B, `SHA-256: 8131fc5c82a0847e0dfb7c54847cd5a1e68ea8645447db91064bf6dfc8cc444c`, `15,913` files / `3,942,233,612` B uncompressed: all `15,520` `data/bench_f/raw/*` `.cif.gz` files [`3,868,866,722` B, verified `15,520/15,520` against `files.jsonl` with `0` mismatches] + `6` `data/bench_f/` selection manifests + `External-60` `141` wwPDB CCD `.cif` files, `132` R12 raw RCSB files + `5` ledgers, and `109` R9 raw RCSB files)<br>- `External-60` prepared inputs (`60` complexes × `3` seeds **`[42, 142, 242]`** = `180` unique complex-seed tasks / `180` rows in wide `EXTERNAL60_PER_TASK_TABLE.csv`) + measured 2×2 output poses (`720` KITE3 `2×2` method-task evaluation slots = `360` Stage-1 native docking executions [`180 C1 + 180 A`] + `360` Stage-2 GNINA `--score_only` pool rescores [`180 C1+CNN + 180 A+CNN`], plus `3` selected historical baseline column groups `VINA`, `QVINA2`, `KITE3_R8B` = `540` baseline cells; `7` total method column groups = `1,260` method-task cells in the wide CSV)<br>- Figure 6 (`9VMC`) ChimeraX overlay PNGs (`*_overlay.png`), `.cxs` sessions, receptor/crystal/top-1 pose SDFs, and `Fig6G/H` JSONs<br>- `R06` 96-task controlled speed telemetry (single fixed `seed = 20261201`) and `R07` stage-wise QPC timing logs<br>- `DEV-271` (`CASF-2016` seen-DEV `C22`) input hash pins (`n_complexes = 271` × `3` seeds **`[2026, 2027, 2028]`** = `n_blocks = 813` across `n_connected_components = 4`, **`n_folds = 4` actual outer GroupKFold folds** with validation block counts `768 / 15 / 15 / 15` in `c22_fold_manifest.json`) and OOF/ablation tables (zero restricted CASF/PDBbind coordinate redistribution)<br>- `F_Bench` 8-arm measured docked poses (`poses_bench_f_1396_all_engines.tar.gz`, `18,562,471` B, `SHA-256: 25e6acccfad678dfb4cb5b07f6af68512d95b3af464cd0f8fdadf7648e447065`, plus full 3-seed **`[20261201, 20261202, 20261203]`** docked ligands, per-task logs, and `4,188`-task pre-NMS pool archives)<br>- Original frozen `Boltz-2` MSA archive `MANUSCRIPT_REPRODUCIBILITY/kite_benchf_msas.tar.gz` (`1,635,360,166` B, `SHA-256: fcbe8e37a0c8b0cff78d6b86a92f68cc57a50a23cd8083e7916f41900afda523`, `2,503` members across `1,251` unique sequences, `MSA_MANIFEST_SHA256.json` `3454f65fed14abe3c381c96f8e357f557ced58a6faaea277edc4a51d19d1f5a2`) and `boltz_colab_package.tar.gz` (`1,057,582` B, `SHA-256: 9ce684d4a2f04dcfcb9b77b3be9e9321773425bdd060ccaf37b5182621d02763`)<br>- V9 analysis/figure subset (`v9-manuscript-analysis-and-figure-sources.zip`, `24,889,884` B, `SHA-256: 03adfb47871844918579b206c0621dd6c20012ce294afe36bd7511caf3994a40`, `138` members) AND complete `.tex`/`.bib`/R manuscript source (`KITE3_BFHC01_V9_LaTeX_ve_R_Kaynak.zip`, `38,173,275` B, `SHA-256: 9cc192ea5b844b936550f89439ea8e3e798975a88e16e7c1e8e00766d55ec1e7`, `186` members) + accepted manuscript deliverables `KITE3_BFHC01_Turkce_Makale_V9.pdf` (`3,655,491` B, `SHA-256: 1f577788539799f7a10f0d59024c13ead13c8aa631e7f03a040bb6b57f635082`) and `KITE3_BFHC01_Turkce_Makale_V9.docx` (`3,580,180` B, `SHA-256: cccba0325a67543ed84b5eb58526fd681633f5b76ac77cf2740cb2a6cdba4ab7`) |

---

## 3. Seven-Layer Reproducibility Data Taxonomy

Both `MANUSCRIPT_REPRODUCIBILITY_INDEX.{json,md}` and top-level `DATA_AND_RESULT_REPRODUCTION_MAP.{json,md}` classify every artifact across **7 explicit layers**:

1. **`upstream_raw_public_downloads`**: Study-specific public `RCSB PDB` and `wwPDB CCD` upstream download snapshot bundled in `MANUSCRIPT_REPRODUCIBILITY/fbench-v1.0.0-bfhc01-upstream-rcsb-raw-downloads.tar.gz` (`3,793,776,930` B, `SHA-256: 8131fc5c82a0847e0dfb7c54847cd5a1e68ea8645447db91064bf6dfc8cc444c`, `15,913` files / `3,942,233,612` B uncompressed: all `15,520` `data/bench_f/raw/*` `.cif.gz` files [`3,868,866,722` B, `15,520/15,520` verified against `data/bench_f/files.jsonl` with `0` mismatches] + `6` `data/bench_f/` selection manifests [where `manifest.jsonl`, `selected.jsonl`, and `selected_ids.txt` each contain `1,515` historical upstream selector rows/IDs prior to the frozen `BFHC-01` `1,512`-complex panel in `BFHC01_FROZEN_PANEL_MANIFEST_PORTABLE.json`] + `External-60` `141` wwPDB CCD `.cif` files, `132` R12 raw RCSB files + `5` ledgers, and `109` R9 raw RCSB files), plus user-licensed academic `CASF-2016` / `PDBbind` archives (`http://www.pdbbind-plus.org.cn/`, not redistributed).
2. **`prepared_inputs`**: Standardized `receptor.pdb`, reference-free 2D-derived `query.sdf` (`ETKDGv3` + `MMFF94`), and pocket `box.json` for `F_Bench` (`1,396` runnable complexes in `fbench-v1.0.0-bfhc01-prepared-inputs-1396.tar.gz` extracted as `<PDB_ID>/{receptor.pdb, query.sdf, box.json, kristal_ligand.sdf}`), `External-60` (`60` complexes in `external60-v1.0.0-bfhc01-prepared-inputs-60.tar.gz` extracted as `prepared_cases/<CASE_ID>/{receptor.pdb, query.sdf, box.json, receptor.pdbqt, ligand.pdbqt, pb22_receptor.pdb}`), and the bundled `fixtures/1a30/` smoke-test complex, ready for execution via `python launcher/kite3_cli.py` (`run` and `batch`).
3. **`model_weights`**: Bundled KITE3 calibrated scoring weights (`weights/src/calibrated_weights.json` [`5c4df40f36528ada67d18efbd5a5d89c12bb1fdf5842f260ef96d2a136a7666c`, `2,608` B] and `weights/src/track2/calibrated_weights.json` [`ebc7e71a317bbc7359c4a562d6576fc21e8a9389101ddea420e97b5e2e92b69b`, `2,783` B]), plus external pinned third-party weights (`GNINA v1.3.3` built-in `default_ensemble` inside `gnina.cuda12.8.static` [`3340c1f49cd3c7c84d8699182a1c6af13c7fa2a22448d1204640446106f72172`, `2,056,131,000` B] and external `Boltz-2` checkpoints `boltz2_conf.ckpt` / `boltz2_aff.ckpt`).
4. **`model_input_intermediates`**:
   - **Full Pre-NMS Union Candidate Pools $U_{\text{union}}$ (`pre_nms_trace.json` / `pool_poses.sdf`):** Required to reproduce pre-NMS pool recall ($R_{\text{pool}}$), four-stage funnel metrics (`four_stage_funnel_v5.csv`, `oracle_and_topk_per_task_4188.csv`), and Stage-2 full-pool `GNINA v1.3.3 --score_only` rescoring (`prepare-and-verify` $\to$ `gnina --score_only` $\to$ `select-b3`). Bundled in `MANUSCRIPT_REPRODUCIBILITY/external60-v1.0.0-bfhc01-prenms-traces.tar.gz` (`141,733,209` B, `SHA-256: 7c56643905729f959a30d1c1a307a2583c1251e7312db9850389be3c248ab7a7`, `180` tasks/arm across seeds `[42, 142, 242]`; `present=360, absent=0`), `MANUSCRIPT_REPRODUCIBILITY/r06-speed96-v1.0.0-bfhc01-prenms-traces.tar.gz` (`153,035,973` B, `SHA-256: 14be4f2f75f3d0a7e9b9c0a945e38a5a3d3ed0e43dd4c3e5f2797960282afcd3`, `96` tasks at seed `20261201`; `absent=0`), and the complete `F_Bench` 3-seed (`[20261201, 20261202, 20261203]`) pre-NMS candidate pool archives in `MANUSCRIPT_REPRODUCIBILITY/` (`fbench-v1.0.0-bfhc01-kite3-arm-a-3seed-prenms-pools.tar.gz` [`1,492,680,140` B, `SHA-256: 231755a6fa87642bbc799b73b43a20cd4a1b1dd989f5922d241a501be9c9986a`, `present=4,188, absent=0`], `fbench-v1.0.0-bfhc01-kite3-c1-3seed-prenms-pools.tar.gz` [`1,496,709,438` B, `SHA-256: 592aff843f525396e5be90d4e858718ed32581c25ab2691f526d0905b6b896fa`, `present=4,188, absent=0`], and `truba_runs_4188_poses_and_telemetry.tar.gz` [`1,160,208,577` B, `SHA-256: 6a34b5978d24b7b9b95d806ab48f4814531c1842d36b79b71ca66b04b4be4055`]).
   - **`Boltz-2` Input YAMLs & Frozen MSA Archive:** `boltz_girdi.yaml`, `boltz_colab_package.tar.gz` (`1,057,582` B, `SHA-256: 9ce684d4a2f04dcfcb9b77b3be9e9321773425bdd060ccaf37b5182621d02763`), and the original frozen `Boltz-2` MSA archive (`MANUSCRIPT_REPRODUCIBILITY/kite_benchf_msas.tar.gz`, `1,635,360,166` B, `SHA-256: fcbe8e37a0c8b0cff78d6b86a92f68cc57a50a23cd8083e7916f41900afda523`, `2,503` members across `1,251` unique sequences, `MSA_MANIFEST_SHA256.json` `3454f65fed14abe3c381c96f8e357f557ced58a6faaea277edc4a51d19d1f5a2`).
5. **`predictions`**: Selected post-NMS top-10 3D predicted ligand poses (`.sdf`, `.pdbqt`, `.cif`) and raw engine score outputs (`docking_result.json`, `gnina_scores.json` / `.csv`, Boltz-2 confidence JSONs) in `poses_bench_f_1396_all_engines.tar.gz` (`18,562,471` B, `SHA-256: 25e6acccfad678dfb4cb5b07f6af68512d95b3af464cd0f8fdadf7648e447065`), `fbench-v1.0.0-bfhc01-kite3-arm-a-and-c1-3seed-poses-and-scores.tar.gz`, `fbench-v1.0.0-bfhc01-docked-ligands-and-sonuclar-3seed.tar.gz`, and `external60-v1.0.0-bfhc01-measured-poses-and-scores.tar.gz`, enabling independent symmetry-corrected RMSD and PoseBusters (`PB-dock22`) re-evaluation of selected poses (distinct from the full pre-NMS candidate pools in Layer 4).
6. **`task_metrics`**: Per-task RMSD, PoseBusters (`PB-dock22`), runtime, and stereochemical audit tables (`per_task_rmsd_and_pb_v5.csv`, `tum_gorevler.tsv`, `EXTERNAL60_PER_TASK_TABLE.csv`, `P4_BOLTZ691_TASK_AUDIT.csv`, `P4_BOLTZ691_UNIQUE_LIGAND_AUDIT.csv`, and `116`-case prep-gate failure ledgers).
7. **`plotted_aggregates`**: Cluster-bootstrap confidence intervals, exact McNemar contrasts, flexibility-quartile summaries, `PLOTTED_VALUES_V9.json`, `R_ANALYSIS_SUMMARY_V6.json`, and canonical V9 tables (`V9_CONTENT_FINAL.json`).

---

## 4. Quick-Reference Commands for Path 1 and Path 2

### 4.1 Bundle Integrity & Metadata Validation (0 Scientific Engine Calls)
```bash
# Validate CITATION.cff, .zenodo.json, all 3 Zenodo deposit drafts, and cold SHA-256 pins
python zenodo/validate_zenodo_and_cff.py

# Validate reproducibility bundle presence & SHA-256 digests (use --scope source-only or --scope source-and-data without compiled binaries)
python reproducibility/scripts/verify_reproducibility_bundle.py \
  --scope full \
  --repo-root . \
  --bin-root <path-to-bin> \
  --fbench-dir <path-to-fbench_dataset> \
  --repro-root <path-to-MANUSCRIPT_REPRODUCIBILITY>

# Check KITE3 runtime environment & binary/weight SHA-256s
./kite3 doctor --mode A
```

### 4.2 Path 1: Regenerate All Manuscript Tables, Full R Statistical Replay & Figures from Archived Data
```bash
# Full Path-1 statistical & lineage recomputation (runs isolated Rscript --vanilla analyse_v6.R
# and compares all 9 regenerated R output files against archived R_V6/results/ before reconstructing all 18 tables)
python reproducibility/scripts/reproduce_archived_tables_and_stats.py \
  --rscript Rscript \
  --require-r \
  --require-lineage \
  --out-dir ./repro_out/tables_and_stats

# Optional Python-only subset mode (when R is not installed; marks overall_status = PARTIAL and R stage = NOT_RUN)
python reproducibility/scripts/reproduce_archived_tables_and_stats.py \
  --python-verify-only \
  --out-dir ./repro_out/tables_and_stats_py_only

# Regenerate all 11 manuscript visual deliverables (10 data/schematic plots: Fig 1-5, Supp Fig S1-S4, TOC
# + 1 freshly composed Fig 6 from the 6 archived ChimeraX overlay PNGs + Fig6G/H JSONs)
# and enforce exact scientific plotted-values match against PLOTTED_VALUES_V9.json
python reproducibility/scripts/reproduce_manuscript_figures.py \
  --require-full \
  --out-dir ./repro_out/figures
```

### 4.3 Path 2: Dry-Run Validation & Fresh Benchmark Execution from Prepared Inputs
```bash
# Generate DRY_RUN_RECIPE_PLAN.json + 10 batch manifests in generated_manifests/ (0 scientific engine calls;
# replace <OUT_DIR> in emitted argv with ./repro_out/fresh_dry_run before running kite3_cli.py batch)
python reproducibility/scripts/run_fresh_benchmark_recipes.py \
  --suite all \
  --repo-root . \
  --repro-root <path-to-MANUSCRIPT_REPRODUCIBILITY> \
  --fbench-inputs-tar <path-to-fbench-v1.0.0-bfhc01-prepared-inputs-1396.tar.gz> \
  --external60-inputs-tar <path-to-external60-v1.0.0-bfhc01-prepared-inputs-60.tar.gz> \
  --capsule-zip <path-to-KITE3_BFHC01_V9_Reproducibility_Capsule.zip> \
  --inputs-root <absolute-extracted-FBench-folder> \
  --external60-inputs-root <absolute-extracted-External60-folder> \
  --out-dir ./repro_out/fresh_dry_run \
  --dry-run
```
See [`REPRODUCE.md`](../REPRODUCE.md) for full Path-2 execution commands across `F_Bench` (`1,396` runnable complexes, `seeds = [20261201, 20261202, 20261203]`), `External-60` (`60` complexes, `seeds = [42, 142, 242]`), `DEV-271` (`271` complexes, `seeds = [2026, 2027, 2028]`), and `R06` (`96` speed tasks, `seed = 20261201`).

### 4.4 Compiling the V9 LaTeX Manuscript Source (`KITE3_BFHC01_V9_LaTeX_ve_R_Kaynak.zip`)

In `MANUSCRIPT_REPRODUCIBILITY/`, `v9-manuscript-analysis-and-figure-sources.zip` (`24,889,884` B, `SHA-256: 03adfb47871844918579b206c0621dd6c20012ce294afe36bd7511caf3994a40`, `138` members) provides the focused analysis/figure generation subset (`make_v9_figures_all.py`, `R_V9/`, `PLOTTED_VALUES_V9.json`), whereas **`KITE3_BFHC01_V9_LaTeX_ve_R_Kaynak.zip`** (`38,173,275` B, `SHA-256: 9cc192ea5b844b936550f89439ea8e3e798975a88e16e7c1e8e00766d55ec1e7`, `186` members) provides the complete `.tex`/`.bib`/R manuscript source tree alongside the pre-compiled accepted deliverables `KITE3_BFHC01_Turkce_Makale_V9.pdf` (`3,655,491` B, `SHA-256: 1f577788539799f7a10f0d59024c13ead13c8aa631e7f03a040bb6b57f635082`) and `KITE3_BFHC01_Turkce_Makale_V9.docx` (`3,580,180` B, `SHA-256: cccba0325a67543ed84b5eb58526fd681633f5b76ac77cf2740cb2a6cdba4ab7`).

To compile `main.tex` from `KITE3_BFHC01_V9_LaTeX_ve_R_Kaynak.zip`:
```bash
# Extract KITE3_BFHC01_V9_LaTeX_ve_R_Kaynak.zip and compile from relative subdir V9_LaTeX/
cd V9_LaTeX && tectonic -X compile main.tex
```
- **Prerequisites:** Tectonic v2 CLI (`-X compile`, executing the XeTeX + BibTeX + `xdvipdfmx` pipeline; or an equivalent XeLaTeX + BibTeX TeX Live toolchain providing `fontspec`, `babel[turkish]`, `amsmath`, `amssymb`, `graphicx`, `booktabs`, `longtable`, `microtype`, `natbib`/`unsrtnat`, `hyperref`), bundled `references.bib` (`36` bibliography entries), and bundled `images/*.pdf` (`11` vector figures).
- **Cross-Platform Font Note:** `V9_LaTeX/main.tex` uses `\IfFontExistsTF{Times New Roman}{\setmainfont{Times New Roman}}{\setmainfont{TeX Gyre Termes}}`, falling back cleanly to `TeX Gyre Termes` on Linux/non-Windows hosts where Windows `Times New Roman` (`times*.ttf`) is absent (producing identical text/equations/tables with minor font-metric/PDF byte differences as noted in `tectonic_compile_final.log`).

---

## 5. Honest Classification of `Boltz-2` Reproducibility (Bundled Frozen MSAs, Archived Predictions, and External Prerequisites)

To ensure 100% transparency regarding the external `Boltz-2` (`v2.2.1`, lockfile `boltz_2.2.1.lock`) comparison baseline on `F_Bench`:

1. **100% Offline Reproducible Today (`tested` — Path 1 Predicted 3D Structures, RMSD/PoseBusters/P4 Evaluations & Tables):**
   - **All archived Boltz-2 predicted 3D structures** (`05_HAM_CIKTILAR/<PDB>/<seed>/BOLTZ2/<PDB>_model_0.cif` + `confidence_<PDB>_model_0.json` and `01_DOCKED_LIGANDLAR/<PDB>/<PDB>_boltz2_<seed>.sdf`) are preserved on disk and packaged in the Complete Manuscript Reproducibility Bundle.
   - **All coordinate RMSD, `K06/P4` stereochemical rescue (`691` tasks), and PoseBusters (`PB-dock22`) evaluations** (`f3_rows_boltz.py`, `f3_record24.py`, `audit_k06_p4_boltz691.py`), as well as all manuscript tables and figures, are **100% reproducible offline today (`tested`)** from the bundled predictions and manifests without running `Boltz-2`.
2. **Bundled Frozen MSA Archive & `Boltz-2` Input Package (`supplied_and_hash_verified`):**
   - **Original frozen MSA archive supplied and SHA-256 verified in `MANUSCRIPT_REPRODUCIBILITY/kite_benchf_msas.tar.gz` (`1,635,360,166 B, SHA-256 fcbe8e37a0c8b0cff78d6b86a92f68cc57a50a23cd8083e7916f41900afda523, 2,503 members across 1,251 unique sequences, MSA_MANIFEST_SHA256.json 3454f65fed14abe3c381c96f8e357f557ced58a6faaea277edc4a51d19d1f5a2`)**.
   - Alongside `kite_benchf_msas.tar.gz`, the reproducibility bundle includes `boltz_colab_package.tar.gz` (`1,057,582` bytes, `SHA-256: 9ce684d4a2f04dcfcb9b77b3be9e9321773425bdd060ccaf37b5182621d02763`), which contains all `1,396` runnable case YAMLs (`cases/*.yaml`), `sequences_unique.fasta` (`1,251` unique protein sequences), `chain_sequences.json`, `tasks.json` (`4,188` tasks), `protocol.json`, `fetch_msas_wsl.sh`, `boltz_runtime.py`, `Boltz_Colab.ipynb`, `MANIFEST_SHA256.json`, plus `build_receipt.json`, `members.txt` (`2,503` MSA archive members), and `kite_benchf_msas.tar.gz.sha256`.
3. **External Prerequisites & Release Packaging Execution Boundary (`not_independently_rerun` for Fresh GPU Inference):**
   - **External Prerequisites:** External `Boltz-2 v2.2.1` package/CUDA GPU runtime + external checkpoint weights (`boltz2_conf.ckpt`, etc.) are pinned downloadable prerequisites (not bundled inside git/software archives).
   - **Explicit Execution Boundary:** Explicitly note that **full Boltz-2 fresh GPU inference was not re-executed during release packaging** (distinguishing `supplied_and_hash_verified` for inputs/MSAs vs `tested` for archived-prediction evaluation vs `not_independently_rerun` for fresh full-panel GPU inference).
   - **Two Path-2 Routes for Fresh `Boltz-2` Inference:**
     - **Route A (Exact Historical MSA Route — `supplied_and_hash_verified`):** Use the bundled `MANUSCRIPT_REPRODUCIBILITY/kite_benchf_msas.tar.gz` (`1,635,360,166` B, `SHA-256: fcbe8e37a0c8b0cff78d6b86a92f68cc57a50a23cd8083e7916f41900afda523`, `2,503` members across `1,251` unique sequences, `MSA_MANIFEST_SHA256.json` `3454f65fed14abe3c381c96f8e357f557ced58a6faaea277edc4a51d19d1f5a2`) and `boltz_colab_package.tar.gz` (`9ce684d4a2f04dcfcb9b77b3be9e9321773425bdd060ccaf37b5182621d02763`) with an external `Boltz-2 v2.2.1` CUDA GPU environment and external `boltz2_conf.ckpt` weights.
     - **Route B (Live Server MSA Recreation Route):** Run the bundled `fetch_msas_wsl.sh` script on `sequences_unique.fasta` (`1,251` unique sequences) against the ColabFold MMseqs2 MSA server, noting explicit sequence-database/server version drift uncertainty relative to `2026-10-12`.

---

## 6. Environment & Tool Version Reconciliation (`historical_claimed_in_capsule_text` vs. `actual_probed_and_replay_verified`)

To ensure complete provenance transparency between the sealed V9 capsule text (`04_environment_and_reproduction/ENVIRONMENT_AND_TOOL_VERSIONS.json`) and the live-probed / replay-verified toolchains (`reproducibility/THIRD_PARTY_MODELS_AND_DATASETS_LOCK.{json,md}` and `reproducibility/env/`):

| Component / Runtime | `historical_claimed_in_capsule_text` | `actual_probed_and_replay_verified` | Reconciliation & Verification Note |
| :--- | :--- | :--- | :--- |
| **R Statistical & Bootstrap Runtime (`R_V6/analyse_v6.R`)** | `"R 4.5.2 (2025-10-31 ucrt, x86_64-w64-mingw32)"` (clerical string in `ENVIRONMENT_AND_TOOL_VERSIONS.json`) | **`R 4.6.2 (2026-10-29 ucrt)`** with **`data.table 1.18.6.1`** and **`jsonlite 2.0.0`** | The actual R runtime invoked in V6/V9 (`verify_standalone_out_of_tree_v6.py`) and live-verified via isolated `Rscript --vanilla analyse_v6.R` (`9` result files regenerated across `7,805` leaf cells with `0` numerical mismatches) is **`R 4.6.2 (2026-10-29 ucrt)`** |
| **Python Analysis & Reproduction Drivers** | `Python 3.13.5` (`numpy 2.3.1`, `scipy 1.16.0`, `pandas 2.3.1`, `matplotlib 3.10.3`); `F0` `protocol_freeze.json` recorded `Python 3.13.15` (`numpy 2.3.5`, `rdkit 2025.09.4`, `gemmi 0.7.5`) | Portable **Python 3.9+ standard library** for CLI & table/stat verifiers; verified on Windows Python 3.12 / 3.13 and WSL2 `Python 3.12.3` | All Path-1 table/stat verifiers use the Python standard library; figure regeneration uses `numpy`, `scipy`, and `matplotlib` |
| **Rust Engine Toolchain (`engines/*`)** | `rustc 1.99.1 (58cf8f9c3 2026-10-13)`, `cargo 1.99.1 (f50f82742 2026-09-29)`, `llvm 23.1.1`, `ziglang 0.15.2` (`x86_64-pc-windows-gnu`); earlier V6 summary text had a clerical string citing `rustc 1.93.0` | **`rustc 1.99.1 (58cf8f9c3 2026-10-13)`** / **`cargo 1.99.1 (f50f82742 2026-09-29)`** | Confirmed by `01_frozen_engine_source/build_and_patches/BUILD_PROVENANCE.json` and static `PE32+` / `ELF64` binary header inspection |
| **WSL2 Chemistry & PoseBusters Environment** | `Python 3.12.3`, `RDKit 2025.09.4`, `PoseBusters 0.6.5` (Ubuntu 24.04 LTS WSL2, Linux kernel `6.6.87.2-microsoft-standard-WSL2`) | **`Python 3.12.3`**, **`RDKit 2025.09.4`**, **`PoseBusters 0.6.5`**, **`Gemmi 0.7.5`** | Used for upstream receptor/ligand preparation (`F1/F2`) and post-docking symmetry-aware RMSD / PoseBusters (`PB-dock22`) evaluation |
| **External `GNINA` CNN Rescorer** | `GNINA 1.3.3 (master:6fe1ce2+, built Oct 22 2025)`, `SHA-256: 3340c1f49cd3c7c84d8699182a1c6af13c7fa2a22448d1204640446106f72172` | Official `gnina.cuda12.8.static` `v1.3.3` release asset (`2,056,131,000` B, `SHA-256: 3340c1f49cd3c7c84d8699182a1c6af13c7fa2a22448d1204640446106f72172`) | Invoked in Stage-2 rescoring via `--score_only --cpu 1` (`default_ensemble`) with zero coordinate modification |
| **External `Boltz-2` Baseline** | `Boltz-2 v2.2.1` (lockfile `boltz_2.2.1.lock`) | **`Boltz-2 v2.2.1`** (`tested` on archived predictions; `supplied_and_hash_verified` on frozen inputs/MSAs in `kite_benchf_msas.tar.gz`; `not_independently_rerun` for fresh full-panel GPU inference during release packaging) | External package/CUDA runtime and `boltz2_conf.ckpt` weights are pinned downloadable prerequisites |
