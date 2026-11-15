# KITE3 (BFHC-01 / V9) Relocatable Reproducibility Drivers & Environment Manifests

This directory (`reproducibility/`) provides portable, zero-hardcoded-path CLI entrypoints and pinned environment specifications to verify and reproduce all data, tables, figures, statistical tests, and experimental benchmark recipes in the KITE3 (BFHC-01) V9 manuscript.

---

## 1. Directory Layout

```text
reproducibility/
├── README.md                                  # This guide
├── THIRD_PARTY_MODELS_AND_DATASETS_LOCK.json  # Machine-readable third-party dataset, weight, and archive lock
├── THIRD_PARTY_MODELS_AND_DATASETS_LOCK.md    # Human-readable third-party lock and redistribution guide
├── env/
│   ├── python_analysis_requirements.txt       # Pinned Python 3.13.5 / 3.12.3 packages for Path-1 & PoseBusters
│   ├── r_analysis_packages.R                  # R 4.6.2 (data.table 1.18.6.1, jsonlite 2.0.0) installer & version note
│   └── comparator_versions_pin.json           # Pinned versions, exact CLI flags, per-cohort seeds, and archive digests
├── historical_r06/
│   ├── HISTORICAL_R06_MANIFEST.json           # Byte/SHA-256 manifest for the 5 original WP3 R06 speed harness scripts
│   ├── README.md                              # Hardware/WSL2 adaptation guide & distinction vs separate-stage batch recipes
│   └── phase3b_*.py                           # 5 verbatim historical WP3 R06 speed/hybrid benchmark scripts
└── scripts/
    ├── verify_reproducibility_bundle.py       # Cold SHA-256 & scientific invariant verifier (--scope full|source-and-data|source-only)
    ├── reproduce_archived_tables_and_stats.py # Path-1 driver: isolated R 4.6.2 recomputation + all 18 tables + lineage
    ├── reproduce_manuscript_figures.py        # Path-1 driver: all 11 manuscript visual items (Figures 1-6, Supplementary Figures S1-S4, TOC)
    ├── run_fresh_benchmark_recipes.py         # Path-2 driver: relocatable fresh-run recipe generator & validator (--dry-run)
    └── test_reproducibility_drivers.py        # Pure offline unit tests for AST safety, path guards, parser checks, and manifests
```

---

## 2. Two Explicit Reproducibility Paths

1. **Path 1 (`archived_data_to_tables_and_figures`) — Instant Offline Reproduction of All Manuscript Tables, Figures, and Statistical Contrasts:**
   - Regenerates all **5 Main Tables (`Table 1`–`Table 5`)**, **13 Supplementary Tables (`Table S1`–`Table S13`)**, **6 Main Figures (`Figure 1`–`Figure 6`)**, **4 Supplementary Figures (`Figure S1`–`Figure S4`)**, **Graphical Abstract (`TOC`)**, and **146 canonical manuscript claims** directly from the archived task-level CSV/JSON tables in `KITE3_BFHC01_V9_Reproducibility_Capsule.zip` (`5,743,329` B, SHA-256 `a7bd53f36981a4236ca842434f2e6357cad553a084f849bbd60b8b2de6cd20f6`), `v9-manuscript-analysis-and-figure-sources.zip` (`24,889,884` B, SHA-256 `03adfb47871844918579b206c0621dd6c20012ce294afe36bd7511caf3994a40`), and `9vmc-v1.0.0-bfhc01-eight-arms-poses-and-fig6-assets.tar.gz` (`31,620,463` B, SHA-256 `66a2a8827ced8b77a44f6864114a4ccb9c1a8e3c8cbd43913e685ffadc1c930e`).
   - Requires zero GPU hardware and zero scientific docking executions.

2. **Path 2 (`raw_inputs_to_fresh_computation`) — Fresh Experimental Execution from Prepared Structural Inputs & Frozen Binaries:**
   - Generates and parser-validates relocatable benchmark batch manifests and CLI command recipes (`fbench`, `external60`, `dev271`, `r06_speed96`) using the frozen KITE3 Rust binaries (`kite3_c1`, `kite3_arm_a`, `bfhc01_rust_nms_helper`), calibrated weight manifests (`weights/src/calibrated_weights.json`, `weights/src/track2/calibrated_weights.json`), and comparator tools (`AutoDock Vina`, `QuickVina 2`, `GNINA v1.3.3`, `Boltz-2 v2.2.1`).
   - Supports `--dry-run` validation mode to emit `DRY_RUN_RECIPE_PLAN.json` (containing parser-validated `argv` arrays and POSIX/PowerShell command strings) plus `10` validated batch manifest JSON files under `generated_manifests/` without launching any scientific process.

---

## 3. Quick-Start CLI Commands

### 3.1 Verify Repository & Zenodo Bundle Integrity (`--scope full|source-and-data|source-only`)
```bash
# Full release verification (52 tracked source/weight/build files + 5 historical R06 scripts + 5 binaries + 2 F_Bench + 27 MANUSCRIPT_REPRODUCIBILITY files):
python reproducibility/scripts/verify_reproducibility_bundle.py \
  --scope full \
  --repo-root . \
  --bin-root <path-to-bin> \
  --fbench-dir <path-to-fbench_dataset> \
  --repro-root <path-to-MANUSCRIPT_REPRODUCIBILITY> \
  --out-json <output-dir>/bundle_verification_report.json

# Source-and-data verification (without compiled binaries — e.g. from kite3-v1.1.0-bfhc01-source.zip + Zenodo data archives for Path 1):
python reproducibility/scripts/verify_reproducibility_bundle.py \
  --scope source-and-data \
  --repo-root . \
  --fbench-dir <path-to-fbench_dataset> \
  --repro-root <path-to-MANUSCRIPT_REPRODUCIBILITY>

# Standalone source-archive verification (52 files in ENGINE_ARTIFACT_MANIFEST.json + 5 historical R06 scripts + weights + 1A30 fixture):
python reproducibility/scripts/verify_reproducibility_bundle.py --scope source-only --repo-root .
```
*Note on source vs binary archives:* `kite3-v1.1.0-bfhc01-source.zip` intentionally contains zero compiled binaries (`bin/` is distributed in `kite3-v1.1.0-bfhc01-windows-x86_64.zip` and `kite3-v1.1.0-bfhc01-linux-x86_64.tar.gz`). All **Path 1** drivers (`reproduce_archived_tables_and_stats.py` and `reproduce_manuscript_figures.py`) are pure Python/R analysis pipelines and require zero compiled KITE3 binaries.

### 3.2 Regenerate All 18 Manuscript Tables, R Statistical Contrasts & 146 Lineage Claims (Path 1)
```bash
python reproducibility/scripts/reproduce_archived_tables_and_stats.py \
  --capsule-zip <path-to-KITE3_BFHC01_V9_Reproducibility_Capsule.zip> \
  --v9-content-json <path-to-V9_CONTENT_FINAL.json> \
  --rscript Rscript \
  --require-r \
  --require-lineage \
  --out-dir <output-dir>/path1_tables_and_stats
```
*What this runs:*
1. Verifies the capsule SHA-256 (`a7bd53f36981a4236ca842434f2e6357cad553a084f849bbd60b8b2de6cd20f6`) and safely extracts all 190 archive members with strict path-traversal guards.
2. Executes the 4 standalone Python capsule verifiers (`verify_capsule_standalone.py`, `replay_capsule_checks.py`, `replay_capsule_tables_and_quartiles.py`, and `audit_k06_p4_boltz691.py`).
3. Copies `03_task_tables_and_ledgers/R_V6/data/` and `analyse_v6.R` into an isolated `<out-dir>/r_v6_isolated_recompute/` directory (with an empty `results/` folder), runs `Rscript --vanilla analyse_v6.R` from scratch (`B = 10,000` cluster bootstrap replicates, `set.seed(20260412)`), and verifies that all 9 regenerated JSON/CSV files match the archived capsule results with `0` numerical discrepancies (`7,805` total CSV/JSON leaf cells including CSV header cells, or `7,709` data cells excluding CSV headers).
4. Reconstructs all 18 manuscript tables (`Table 1`–`Table 5`, `Table S1`–`Table S13`) into `<out-dir>/regenerated_tables/` from the freshly recomputed R outputs.
5. Verifies all 146 quantitative claims in `V9_CONTENT_FINAL.json` using a pure whitelisted AST arithmetic evaluator (`safe_ast_eval`, zero `eval()`).

### 3.3 Regenerate All 11 Manuscript Visual Items (Path 1)
```bash
python reproducibility/scripts/reproduce_manuscript_figures.py \
  --repro-root <path-to-MANUSCRIPT_REPRODUCIBILITY> \
  --require-full \
  --out-dir <output-dir>/path1_figures
```
*What this runs:*
1. Stages all canonical CSV/JSON inputs from the capsule and `v9-manuscript-analysis-and-figure-sources.zip` into a temporary workspace and neutralizes all historical workstation path constants in `make_v9_figures_all.py`.
2. Regenerates all **10 Matplotlib data & schematic figures** (`FIGURE_1_ALGORITHM` through `FIGURE_5_RUNTIME_CONTEXT`, `SUPPLEMENT_1_STRATA` through `SUPPLEMENT_4_EXTERNAL60`, and `TOC_ALGORITHM`) in PDF, SVG, PNG (600 DPI), and LZW-compressed TIFF (600 DPI) formats.
3. Compares the regenerated `PLOTTED_VALUES_V9.json` dictionary against the reference `PLOTTED_VALUES_V9.json` in `v9-manuscript-analysis-and-figure-sources.zip` and fails closed if any plotted number differs.
4. Freshly composes **Figure 6 (`FIGURE_6_9VMC_BEST_OF_THREE.{pdf,png,tiff}`)** from the 6 archived UCSF ChimeraX 1.12 3D overlay PNGs (`crystal_overlay.png`, `native_overlay.png`, `cnn_overlay.png`, `vina_overlay.png`, `gnina_overlay.png`, `boltz2_overlay.png` inside `9vmc-v1.0.0-bfhc01-eight-arms-poses-and-fig6-assets.tar.gz`) plus `SUPPLEMENTARY_TABLE_FIG6G_9VMC_ALL_SEEDS_RMSD.json` and `SUPPLEMENTARY_TABLE_FIG6H_9VMC_TIMING_SCOPES.json`, recording `freshly_composed = true` and `three_d_molecular_views_rerendered_in_chimerax = false` (since re-rendering the 3D molecular views from `receptor.pdb` + `*_top1.sdf` requires an external interactive/GUI `UCSF ChimeraX >= 1.12` installation).

### 3.4 Generate & Validate Fresh Benchmark Recipes (Path 2 `--dry-run`)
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
  --out-dir <output-dir>/path2_dry_run \
  --dry-run
```
*What this runs (`scientific_calls_launched = 0`):*
1. Inspects the real prepared-input archive layouts (`<PDB_ID>/{receptor.pdb, query.sdf, box.json}` for the `1,396` runnable `F_Bench` complexes and `96` `R06` complexes; `prepared_cases/<CASE_ID>/{receptor.pdb, query.sdf, box.json}` for the `60` `External-60` complexes) and writes **only** `<out-dir>/DRY_RUN_RECIPE_PLAN.json` plus **10 concrete batch manifest JSON files** under `<out-dir>/generated_manifests/` (`4,188`-job `F_Bench` 3-seed manifests, `180`-job `External-60` 3-seed manifests, `96`-job `R06` seed-`20261201` manifests, and the 1-job `1A30` smoke manifest), validating every manifest in-process via `launcher.kite3_cli.load_batch_manifest(...)`. Passing `--inputs-root` and `--external60-inputs-root` binds concrete extracted input paths inside `generated_manifests/*.json` (otherwise defaulting to symbolic `<FBENCH_INPUTS_ROOT>` and `<EXTERNAL60_INPUTS_ROOT>` placeholders).
2. Embeds **24 concrete `python launcher/kite3_cli.py run|batch|doctor` `argv` arrays and POSIX/PowerShell command strings** directly inside `<out-dir>/DRY_RUN_RECIPE_PLAN.json` (using canonical `--mode {C1,A,C1+CNN,A+CNN}` and `--box`, with no separate `.sh`/`.ps1` script files emitted), validating all 24 commands in-process via `launcher.kite3_cli.build_arg_parser().parse_args(...)` and `normalize_mode(...)`. Replace `<OUT_DIR>` in the emitted `argv`/commands with the same chosen `<output-dir>/path2_dry_run` directory (and supply `--gnina-bin` / `--gnina-env-json` or `KITE3_GNINA_BIN` for `+CNN` modes) when executing a batch.
3. Emits exact pinned comparator command recipes inside `DRY_RUN_RECIPE_PLAN.json` (matching `env/comparator_versions_pin.json`) for **AutoDock Vina 1.2.7** (`--exhaustiveness 8 --num_modes 20 --energy_range 5 --cpu 1 --seed <SEED>`), **QuickVina 2.1**, **standalone GNINA v1.3.3** (`gnina -r <receptor.pdbqt> -l <query.sdf> --center_x <CX> --center_y <CY> --center_z <CZ> --size_x <SX> --size_y <SY> --size_z <SZ> --exhaustiveness 8 --num_modes 9 --seed <SEED> --cpu 1 -o <out.sdf> --log <gnina.log>`; **no** `--cnn_scoring rescore` flag on standalone GNINA docking), and **Boltz-2 v2.2.1** (`boltz predict <case_dir> --cache <cache> --out_dir <raw_out> --seed <SEED> --no_kernels` with `recycling_steps=3`, `sampling_steps=200`, `diffusion_samples=1` via `boltz_package/boltz_runtime.py` in `boltz_colab_package.tar.gz`).
4. Explicitly distinguishes for **`r06_speed96` (`HYBRID_1` / `HYBRID_2`)**:
   - **Portable functional recipe (`separate_stage_functional_recipe`)**: `launcher/kite3_cli.py batch --mode C1+CNN|A+CNN` (serial/batch Stage-1 + Stage-2 execution; its `batch_wall_seconds` must not be conflated with the manuscript's contiguous 4x2 P-core + 8-worker WSL2 GPU makespan).
   - **Original historical WP3 R06 harness (`historical_original_runner_supplied_requires_relocation_and_hardware_adaptation`)**: preserved verbatim in `reproducibility/historical_r06/` (`5` scripts + `HISTORICAL_R06_MANIFEST.json`).
5. Fails closed (`overall_status = "PARTIAL_MISSING_ARCHIVES"`, exit code `1`) if any required prepared-input archive is absent unless `--allow-template-only` is passed (`overall_status = "TEMPLATE_ONLY"`, exit code `0`), and never generates synthetic placeholder IDs.

### 3.5 Run Pure Offline Driver Unit Tests
```bash
python reproducibility/scripts/test_reproducibility_drivers.py
```

### 3.6 Optional: Compile the V9 Manuscript PDF from LaTeX Sources (`KITE3_BFHC01_V9_LaTeX_ve_R_Kaynak.zip`)
The `MANUSCRIPT_REPRODUCIBILITY/` bundle includes both:
- `v9-manuscript-analysis-and-figure-sources.zip` (`24,889,884` B, SHA-256 `03adfb47871844918579b206c0621dd6c20012ce294afe36bd7511caf3994a40`, `138` members): the clean analysis/figure subset (`R_V9/`, `make_v9_figures_all.py`, `figures/`, `PLOTTED_VALUES_V9.json`, `V9_CONTENT_FINAL.json`).
- `KITE3_BFHC01_V9_LaTeX_ve_R_Kaynak.zip` (`38,173,275` B, SHA-256 `9cc192ea5b844b936550f89439ea8e3e798975a88e16e7c1e8e00766d55ec1e7`, `186` members): the complete LaTeX + BibTeX + R manuscript source tree (`V9_LaTeX/main.tex`, `V9_LaTeX/references.bib` [36 bibliography entries], `V9_LaTeX/images/*.pdf` [11 vector figures], `R_V9/*`, `replay_v9_lineage_audit.py`, and `V9_CLAIM_TOKEN_LINEAGE_AUDIT.json`), alongside the compiled manuscript deliverables `KITE3_BFHC01_Turkce_Makale_V9.pdf` (`3,655,491` B, SHA-256 `1f577788539799f7a10f0d59024c13ead13c8aa631e7f03a040bb6b57f635082`) and `KITE3_BFHC01_Turkce_Makale_V9.docx` (`3,580,180` B, SHA-256 `cccba0325a67543ed84b5eb58526fd681633f5b76ac77cf2740cb2a6cdba4ab7`).

To recompile `main.pdf` from `KITE3_BFHC01_V9_LaTeX_ve_R_Kaynak.zip`:
```bash
unzip KITE3_BFHC01_V9_LaTeX_ve_R_Kaynak.zip -d v9_latex_work
cd v9_latex_work/V9_LaTeX && tectonic -X compile main.tex
```
*Prerequisites & Font Note:* Requires **Tectonic v2 CLI** (`-X compile`, executing the XeTeX + BibTeX + `xdvipdfmx` pipeline) or an equivalent **XeLaTeX + BibTeX TeX Live** toolchain (`fontspec`, `babel[turkish]`, `amsmath`, `amssymb`, `graphicx`, `booktabs`, `longtable`, `microtype`, `natbib`/`unsrtnat`, `hyperref`). `V9_LaTeX/main.tex` uses `\IfFontExistsTF{Times New Roman}{\setmainfont{Times New Roman}}{\setmainfont{TeX Gyre Termes}}`, falling back cleanly to `TeX Gyre Termes` on Linux/non-Windows hosts (with minor font-metric and PDF byte differences relative to Windows `times*.ttf`, as recorded in `tectonic_compile_final.log`).

---

## 4. Reconciled Toolchain Note (`R 4.6.2` vs Clerical `R 4.5.2` Capsule Text)

Inside the sealed capsule's `04_environment_and_reproduction/ENVIRONMENT_AND_TOOL_VERSIONS.json`, the descriptive text field `r_statistical_analysis.r_version` contains a clerical string `"R 4.5.2 (2025-10-31 ucrt)"` with `"packages": ["jsonlite", "base", "stats", "utils"]`. Direct cold-runtime probing and live isolated execution of `03_task_tables_and_ledgers/R_V6/analyse_v6.R` confirm that the actual R toolchain that produced the capsule's `R_V6/results/` files is **`R version 4.6.2 (2026-10-29 ucrt)`** (`x86_64-w64-mingw32/x64`) with **`data.table 1.18.6.1`** and **`jsonlite 2.0.0`** (`library(data.table)` and `library(jsonlite)` are loaded on lines 7–8 of `analyse_v6.R`). Running `analyse_v6.R` under `R 4.6.2` reproduces all 9 files in `R_V6/results/` (`7,805` leaf cells) with zero numerical discrepancies.
