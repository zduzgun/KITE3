# Reproducing the KITE3 (BFHC-01 / V9) Manuscript: Data, Tables, Figures, Statistics, and Benchmarks

This guide (`REPRODUCE.md`) provides the complete, step-by-step instructions to reproduce every table, figure, statistical contrast, LaTeX manuscript source, and benchmark experiment reported in the KITE3 (BFHC-01) V9 manuscript.

---

## 1. Executive Summary: What Can Be Reproduced and How

All manuscript deliverables are organized along **two explicit reproducibility paths** and **four honest verification states** (`available`, `supplied`, `tested`, `not_independently_rerun`):

### Path 1: `archived_data_to_tables_and_figures` (100% Offline, Tested & Verified)
- **What it reproduces:**
  - All **5 Main Tables** (`Table 1`–`Table 5`) and **13 Supplementary Tables** (`Table S1`–`Table S13`).
  - All **9 canonical R statistical output files** (`7,805` total CSV/JSON leaf cells including CSV header cells, or `7,709` data cells excluding CSV headers; `B = 10,000` complex-cluster bootstrap replicates at `set.seed(20260412)`, paired McNemar/Holm contrasts, rotatable-bond quartiles, and stage funnel metrics) recomputed byte-identically from scratch in an isolated directory via `R 4.6.2` (`analyse_v6.R`).
  - All **573 quantitative manuscript token lineage bindings** in `V9_CONTENT_FINAL.json` (`573/573` verified via whitelisted AST arithmetic evaluation with zero `eval()`).
  - All **11 visual deliverables**: **10 Matplotlib data & schematic figures** (`Figure 1`–`Figure 5`, `Figure S1`–`Figure S4`, and `TOC`) with `100%` exact `PLOTTED_VALUES_V9.json` parity (`difference_count = 0`), plus **Figure 6 (`FIGURE_6_9VMC_BEST_OF_THREE`)** freshly composed from the 6 archived UCSF ChimeraX 1.12 3D overlay PNGs and `Fig6G/H` JSON tables.
- **Hardware & time required:** Standard CPU laptop/workstation (`~25 seconds` for Python + isolated `R 4.6.2` table/statistical regeneration; `~25 seconds` for all 11 figures). **Zero GPU hardware and zero scientific docking executions required.**

### Path 2: `raw_inputs_to_fresh_computation` (Upstream/Prepared Inputs + Frozen Binaries/Weights -> Fresh Execution)
- **What is supplied and verified by cold SHA-256:**
  - **Frozen KITE3 Rust Source & Binaries:** `kite3_c1`, `kite3_arm_a`, and `bfhc01_rust_nms_helper` for Windows (`windows-x86_64/`) and Linux (`linux-x86_64/`), plus calibrated weight manifests (`weights/src/calibrated_weights.json` `5c4df40f...`, `weights/src/track2/calibrated_weights.json` `ebc7e71a...`).
  - **Layer-1 Upstream Public RCSB PDB / wwPDB CCD Raw Downloads Snapshot:** Study-specific public CC0-1.0 RCSB PDB biological assembly and CCD ligand downloads with per-file URL and SHA-256 provenance manifests.
  - **All Prepared Structural Inputs for `F_Bench` (`1,396` complexes) and `External-60` (`60` complexes):** `fbench-v1.0.0-bfhc01-prepared-inputs-1396.tar.gz` (`119,141,710` B, SHA-256 `fc587bbda74ccd06b88ec2cae1972cb4a2523ad582557434665d09b872b630b9`) and `external60-v1.0.0-bfhc01-prepared-inputs-60.tar.gz` (`10,165,702` B, SHA-256 `9fafa70a0436ccad0d71630ab2651a8f578b1c1916b94b869a6015053f47c6ff`).
  - **Complete Pre-NMS Union Candidate Pose Pools (`absent = 0` across all cohorts):**
    - `F_Bench` Arm A (`4,188` tasks across seeds `20261201, 20261202, 20261203`): `fbench-v1.0.0-bfhc01-kite3-arm-a-3seed-prenms-pools.tar.gz` (`1,492,680,140` B, SHA-256 `231755a6fa87642bbc799b73b43a20cd4a1b1dd989f5922d241a501be9c9986a`, `4,188` `pre_nms_trace.json` + `4,188` `pool_poses.sdf`, `absent=0`).
    - `F_Bench` Arm C1 (`4,188` tasks across seeds `20261201, 20261202, 20261203`): `fbench-v1.0.0-bfhc01-kite3-c1-3seed-prenms-pools.tar.gz` (`1,496,709,438` B, SHA-256 `592aff843f525396e5be90d4e858718ed32581c25ab2691f526d0905b6b896fa`, `4,188` `pre_nms_trace.json` + `4,188` `pool_poses.sdf`, `absent=0`).
    - `External-60` (`360` Stage-1 runs across seeds `42, 142, 242`): `external60-v1.0.0-bfhc01-prenms-traces.tar.gz` (`141,733,209` B, SHA-256 `7c56643905729f959a30d1c1a307a2583c1251e7312db9850389be3c248ab7a7`, `360` `pre_nms_trace.json` + `360` `pool_poses.sdf`, `absent=0`).
    - `R06` Speed-96 (`96` complexes at seed `20261201`): `r06-speed96-v1.0.0-bfhc01-prenms-traces.tar.gz` (`153,035,973` B, SHA-256 `14be4f2f75f3d0a7e9b9c0a945e38a5a3d3ed0e43dd4c3e5f2797960282afcd3`, `480` `pre_nms_trace.json` + `384` `pool_poses.sdf`, `absent=0`).
  - **Original Frozen Boltz-2 MSA Archive (`1,251` unique receptor sequences, `2,503` members):** `kite_benchf_msas.tar.gz` (`1,635,360,166` B, SHA-256 `fcbe8e37a0c8b0cff78d6b86a92f68cc57a50a23cd8083e7916f41900afda523`, internal `msas/MSA_MANIFEST_SHA256.json` `3454f65fed14abe3c381c96f8e357f557ced58a6faaea277edc4a51d19d1f5a2`) + `boltz_colab_package.tar.gz` (`1,057,582` B, SHA-256 `9ce684d4a2f04dcfcb9b77b3be9e9321773425bdd060ccaf37b5182621d02763`).
- **External Prerequisites & Honest Boundaries:**
  1. **`CASF-2016` (`DEV-271`) Coordinates:** Due to PDBbind/CASF license terms, raw receptor/ligand coordinate files for the 271 `CASF-2016` complexes are not redistributed; users obtain them via free academic registration at `http://www.pdbbind.org.cn/casf.php` and verify them against the 813 input SHA-256 pins in `dev271-v1.0.0-bfhc01-oof-ablation-and-input-pins.tar.gz` (`d89e1492...`). All normalized OOF export tables (`NORMALIZED_C1_EXPORT_INPUTS_813.json`) ARE bundled so the 4-fold Group-OOF calibration and R08–R10 mechanism ablations replay offline without restricted coordinate files.
  2. **Fresh Campaign Execution Boundary:** During release packaging, `run_fresh_benchmark_recipes.py --dry-run` was executed and verified (`scientific_calls_launched = 0`); full multi-thousand-task fresh docking campaigns and fresh Boltz-2 GPU cofolding inference were `not_independently_rerun` during release packaging.
  3. **Figure 6 ChimeraX 3D Rendering vs Composite Assembly:** In `reproduce_manuscript_figures.py --require-full`, Step 6B (the 6-panel Figure 6 composite with vector residue labels and `Fig6G/H` badges) is **freshly regenerated** (`freshly_composed = true`) from the 6 archived UCSF ChimeraX 1.12 overlay PNGs in `9vmc-v1.0.0-bfhc01-eight-arms-poses-and-fig6-assets.tar.gz` (`66a2a882...`), whereas Step 6A (`three_d_molecular_views_rerendered_in_chimerax = false`) requires an external `UCSF ChimeraX >= 1.12` installation if a user wishes to re-render the 3D views from `receptor.pdb` + `*_top1.sdf`.

---

## 2. Step-by-Step Commands

### Step 1: Verify All Repository & Zenodo Archives (Cold SHA-256, 52 Engine Manifest Files, 5 Historical R06 Scripts & Scientific Invariants)
```bash
# Full release verification (52 tracked source/weight/build files + 5 historical R06 scripts + 5 binaries + 2 F_Bench + 27 MANUSCRIPT_REPRODUCIBILITY files):
python reproducibility/scripts/verify_reproducibility_bundle.py \
  --scope full \
  --repo-root . \
  --bin-root <path-to-bin> \
  --fbench-dir <path-to-fbench_dataset> \
  --repro-root <path-to-MANUSCRIPT_REPRODUCIBILITY> \
  --out-json <out-dir>/bundle_verification_report.json

# Source-and-data verification (without compiled binaries — e.g. from kite3-v1.1.0-bfhc01-source.zip + Zenodo data archives for Path 1):
python reproducibility/scripts/verify_reproducibility_bundle.py \
  --scope source-and-data \
  --repo-root . \
  --fbench-dir <path-to-fbench_dataset> \
  --repro-root <path-to-MANUSCRIPT_REPRODUCIBILITY>

# Standalone source-archive verification (52 files in ENGINE_ARTIFACT_MANIFEST.json + 5 historical R06 scripts + weights + 1A30 fixture):
python reproducibility/scripts/verify_reproducibility_bundle.py --scope source-only --repo-root .
```
This checks:
- All **52 tracked files** across the 4 inventory lists in `ENGINE_ARTIFACT_MANIFEST.json` (`41` Rust crate source files across `c1_windows_port`, `arm_a_windows_port`, and `bfhc01_rust_nms_helper`, `3` weight files, `2` binary payload specs, and `6` build/provenance files), all **5 historical WP3 R06 scripts** in `reproducibility/historical_r06/HISTORICAL_R06_MANIFEST.json`, the `1A30` smoke fixture (confirming `kristal_ligand.sdf` is absent), and (under `--scope full`) all 5 Windows/Linux binaries (`kite3-v1.1.0-bfhc01-source.zip` intentionally contains zero compiled binaries, and all Path 1 drivers run without compiled binaries).
- All 190 entries inside `KITE3_BFHC01_V9_Reproducibility_Capsule.zip` (`a7bd53f36981a4236ca842434f2e6357cad553a084f849bbd60b8b2de6cd20f6`), in-stream `protocol_freeze.json` `F0` thresholds (`release_from == "2023-06-01"`, `release_to == "2026-09-30"`, `heavy_max == 85`), `c22_fold_manifest.json` (`n_folds == 4`, validation blocks `[768, 15, 15, 15]`), and `EXTERNAL60_PER_TASK_TABLE.csv` (`180` rows, seeds `[42, 142, 242]`).
- All **27 files** in `MANUSCRIPT_REPRODUCIBILITY/` (`11,609,361,566` B) and both archives in `fbench_dataset/` (`121,846,452` B), plus `absent_count == 0` across all 4 pre-NMS candidate pool archives.

### Step 2: Path 1 — Regenerate All 18 Manuscript Tables, R 4.6.2 Statistics & 573 Token Lineage Bindings
```bash
python reproducibility/scripts/reproduce_archived_tables_and_stats.py \
  --capsule-zip <path-to-MANUSCRIPT_REPRODUCIBILITY>/KITE3_BFHC01_V9_Reproducibility_Capsule.zip \
  --figures-source-zip <path-to-MANUSCRIPT_REPRODUCIBILITY>/v9-manuscript-analysis-and-figure-sources.zip \
  --rscript Rscript \
  --require-r \
  --require-lineage \
  --out-dir <out-dir>/path1_tables_and_stats
```
**Expected Output:** `[PASS]` with `4/4` capsule verifiers passing, `9/9` `R_V6/results/` files recomputed byte-identically from scratch in `<out-dir>/path1_tables_and_stats/r_v6_isolated_recomputation/` with `0` mismatches (`7,805` total CSV/JSON leaf cells including CSV header cells, or `7,709` data cells excluding CSV headers), all 18 manuscript tables reconstructed in `<out-dir>/path1_tables_and_stats/reconstructed_tables/`, and `573/573` `V9_CLAIM_TOKEN_LINEAGE_AUDIT.json` / `V9_CONTENT_FINAL.json` bindings matched.

### Step 3: Path 1 — Regenerate All 11 Manuscript Visual Items (`Figures 1–6`, `Supplementary Figures S1–S4`, `TOC`)
```bash
python reproducibility/scripts/reproduce_manuscript_figures.py \
  --repro-root <path-to-MANUSCRIPT_REPRODUCIBILITY> \
  --require-full \
  --out-dir <out-dir>/path1_figures
```
**Expected Output:** `[PASS]` with `10/10` Matplotlib figures regenerated in PDF/SVG/PNG/TIFF formats, `plotted_values_exact_match_to_v9_reference = true`, and `FIGURE_6_9VMC_BEST_OF_THREE.{pdf,png,tiff}` freshly composed (`freshly_composed = true`, `three_d_molecular_views_rerendered_in_chimerax = false`).

### Step 4: Path 2 — Generate & Validate Relocatable Fresh Benchmark Recipes (`--dry-run`)
```bash
python reproducibility/scripts/run_fresh_benchmark_recipes.py \
  --suite all \
  --repo-root . \
  --repro-root <path-to-MANUSCRIPT_REPRODUCIBILITY> \
  --fbench-inputs-tar <path-to-fbench-v1.0.0-bfhc01-prepared-inputs-1396.tar.gz> \
  --external60-inputs-tar <path-to-external60-v1.0.0-bfhc01-prepared-inputs-60.tar.gz> \
  --capsule-zip <path-to-KITE3_BFHC01_V9_Reproducibility_Capsule.zip> \
  --inputs-root <absolute-extracted-FBench-folder> \
  --external60-inputs-root <absolute-extracted-External60-folder> \
  --out-dir <out-dir>/path2_dry_run \
  --dry-run
```
**Expected Output:** `[PASS]` with `scientific_calls_launched = 0`, writing **only** `<out-dir>/path2_dry_run/DRY_RUN_RECIPE_PLAN.json` and `10` validated batch manifest JSON files under `<out-dir>/path2_dry_run/generated_manifests/` (`fbench_stage1_4188_jobs.json`, `fbench_c1_cnn_4188_jobs.json`, `fbench_a_cnn_4188_jobs.json`, `external60_stage1_180_jobs.json`, `external60_c1_cnn_180_jobs.json`, `external60_a_cnn_180_jobs.json`, `r06_speed96_seed20261201_jobs.json`, `r06_speed96_c1_cnn_jobs.json`, `r06_speed96_a_cnn_jobs.json`, and `dev271_smoke_1a30_job.json`; all `10/10` validated via `load_batch_manifest`). All `24` parser-validated `python launcher/kite3_cli.py run|batch|doctor` `argv` arrays, their POSIX and PowerShell command strings, and the comparator command recipes are embedded directly inside `DRY_RUN_RECIPE_PLAN.json` (no separate `.sh`/`.ps1` script files or Markdown guide files are emitted) across `fbench` (seeds `20261201, 20261202, 20261203`), `external60` (seeds `42, 142, 242`), `dev271` (seeds `2026, 2027, 2028`), and `r06_speed96` (seed `20261201`).
- **Concrete Input & Output Path Binding:** Passing `--inputs-root <absolute-extracted-FBench-folder>` and `--external60-inputs-root <absolute-extracted-External60-folder>` populates concrete `receptor.pdb`, `query.sdf`, and `box.json` paths inside `<out-dir>/path2_dry_run/generated_manifests/*.json` (if omitted, they default to symbolic `<FBENCH_INPUTS_ROOT>` and `<EXTERNAL60_INPUTS_ROOT>` placeholders while still passing archive-layout and CLI parser checks). Before launching an emitted command from `DRY_RUN_RECIPE_PLAN.json`, replace `<OUT_DIR>` in its `argv` / command string with the same chosen `<out-dir>/path2_dry_run` base directory (and supply `--gnina-bin` / `--gnina-env-json` or `KITE3_GNINA_BIN` for `+CNN` modes) so `--manifest` and Stage-1 reuse paths resolve directly.
- **R06 (`HYBRID_1` / `HYBRID_2`) Honest Label & Historical Harness:** Portable `kite3_cli.py batch --mode C1+CNN|A+CNN` commands are labeled `separate_stage_functional_recipe` (their `batch_wall_seconds` must not be conflated with the manuscript's contiguous 4x2 P-core + 8-worker WSL2 GPU E2E makespan), while the original WP3 R06 harness (`5` verbatim scripts + `HISTORICAL_R06_MANIFEST.json`) is preserved in `reproducibility/historical_r06/` under status `historical_original_runner_supplied_requires_relocation_and_hardware_adaptation`.
- **Upstream Selector (`1,515`) vs Frozen Panel (`1,512`) Note:** The `3.79 GB` raw upstream archive `fbench-v1.0.0-bfhc01-upstream-rcsb-raw-downloads.tar.gz` contains `data/bench_f/{manifest.jsonl,selected.jsonl,selected_ids.txt}` (`1,515`-row historical upstream selector snapshot), while `fbench-v1.0.0-bfhc01-manifests-curation-and-reconstruction.zip` contains `manifests/{selected.jsonl,selected_ids.txt}` alongside `manifests/BFHC01_FROZEN_PANEL_MANIFEST_PORTABLE.json` (`1,512`-complex frozen `BFHC-01` benchmark panel: `1,478` primary / `1,396` runnable).

### Step 5: Optional — Compile the V9 Manuscript PDF from LaTeX & BibTeX Sources
The `MANUSCRIPT_REPRODUCIBILITY/` bundle includes both `v9-manuscript-analysis-and-figure-sources.zip` (`24,889,884` B, SHA-256 `03adfb47871844918579b206c0621dd6c20012ce294afe36bd7511caf3994a40`, `138`-member analysis/figure subset) and `KITE3_BFHC01_V9_LaTeX_ve_R_Kaynak.zip` (`38,173,275` B, SHA-256 `9cc192ea5b844b936550f89439ea8e3e798975a88e16e7c1e8e00766d55ec1e7`, `186`-member complete `.tex`/`.bib`/R manuscript source tree), alongside the compiled deliverables `KITE3_BFHC01_Turkce_Makale_V9.pdf` (`3,655,491` B, SHA-256 `1f577788539799f7a10f0d59024c13ead13c8aa631e7f03a040bb6b57f635082`) and `KITE3_BFHC01_Turkce_Makale_V9.docx` (`3,580,180` B, SHA-256 `cccba0325a67543ed84b5eb58526fd681633f5b76ac77cf2740cb2a6cdba4ab7`).

To recompile `main.pdf` from `KITE3_BFHC01_V9_LaTeX_ve_R_Kaynak.zip`:
```bash
unzip KITE3_BFHC01_V9_LaTeX_ve_R_Kaynak.zip -d v9_latex_work
cd v9_latex_work/V9_LaTeX && tectonic -X compile main.tex
```
- **Prerequisites:** Tectonic v2 CLI (`-X compile`, executing the XeTeX + BibTeX + `xdvipdfmx` pipeline) or an equivalent XeLaTeX + BibTeX TeX Live toolchain (`fontspec`, `babel[turkish]`, `amsmath`, `amssymb`, `graphicx`, `booktabs`, `longtable`, `microtype`, `natbib`/`unsrtnat`, `hyperref`), using bundled `references.bib` (36 bibliography entries) and `images/*.pdf` (11 vector figures).
- **Font Fallback Note:** `V9_LaTeX/main.tex` uses `\IfFontExistsTF{Times New Roman}{\setmainfont{Times New Roman}}{\setmainfont{TeX Gyre Termes}}`, falling back cleanly to `TeX Gyre Termes` on Linux/non-Windows hosts (though font metrics and PDF bytes will differ slightly from Windows `times*.ttf` as noted in `tectonic_compile_final.log`).

---

## 3. Frozen Per-Cohort Seeds & Scientific Invariants Summary

| Cohort | Unique Complexes | Frozen Seeds | Task / Evaluation Accounting |
| :--- | ---: | :--- | :--- |
| **`F_Bench`** | `1,512` selected / `1,478` primary / `1,396` runnable / `1,361` symmetry-valid | `20261201, 20261202, 20261203` | `4,188` runnable 3-seed tasks; `4,083` symmetry-valid evaluated tasks (`33,504` rows across 8 methods in `per_task_rmsd_and_pb_v5.csv`) |
| **`External-60`** | `60` (`30 R9_BLIND30 + 30 R12_EXTERNAL_MEDIUM30`) | `42, 142, 242` | `180` unique complex-seed tasks (`180` rows in wide CSV); `720` KITE3 `2x2` evaluation slots (`360` Stage-1 native + `360` Stage-2 CNN rescore) + `540` baseline cells = `1,260` total cells |
| **`DEV-271` (`CASF-2016` `C22`)** | `271` | `2026, 2027, 2028` | `813` complex-seed pools across **`4` connected homology/Tanimoto components and `4` actual Group-OOF folds** (`768 / 15 / 15 / 15` validation blocks) + `432` synthetic conformers |
| **`R06` Speed-96** | `96` (`32` per similarity stratum) | `20261201` | `96` tasks per arm across `8` directly measured arms + `2` derived hybrid stage-sum rows (`C1+CNN`, `A+CNN`) |
| **`1A30` Smoke Fixture** | `1` (`PDB 1A30`) | `20261201` | Single-complex CLI smoke fixture (`fixtures/1a30/{receptor.pdb,query.sdf,box.json}`) |

For the complete 34-item table/figure/algorithm lineage map and `MANUSCRIPT_REPRODUCIBILITY` archive inventory, see [`DATA_AND_RESULT_REPRODUCTION_MAP.md`](DATA_AND_RESULT_REPRODUCTION_MAP.md) and [`DATA_AND_RESULT_REPRODUCTION_MAP.json`](DATA_AND_RESULT_REPRODUCTION_MAP.json).
