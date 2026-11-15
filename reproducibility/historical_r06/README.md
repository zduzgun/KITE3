# Historical R06 Controlled Speed & Contiguous End-to-End Benchmark Harness (`reproducibility/historical_r06/`)

**Status:** `historical_original_runner_supplied_requires_relocation_and_hardware_adaptation` *(supplied verbatim as archival manuscript source; NOT a validated portable CLI runner)*

This directory preserves **byte-identical copies** of the five Python orchestration scripts used in the controlled 96-complex workstation speed and contiguous end-to-end (`HYBRID_1`, `HYBRID_2`) benchmark reported in Section 3 / Figure 4 / Figure 5 / Supplement 2 of the KITE3 V9 manuscript (`seed = 20261201`, 32 `similar` + 32 `known_target_new_ligand` + 32 `new_target` complexes).

## 1. Preserved Verbatim Scripts & Cold SHA-256 Checksums

See [`HISTORICAL_R06_MANIFEST.json`](HISTORICAL_R06_MANIFEST.json) for machine-readable metadata:

| File | Size (Bytes) | Cold SHA-256 | Historical Role |
| :--- | ---: | :--- | :--- |
| `phase3b_run_controlled_speed_benchmark.py` | `45,377` | `e5ad73c645ffda522e2e938dbc019fdd3a20b5dd209d70d339829bf37f0102a6` | Windows/WSL2 96-complex speed harness for `CPU_1_KITE3_ARM_A_4X2`, `CPU_2_KITE3_C1_4X2`, `CPU_WIN_AUTODOCK_VINA_1_2_7_8X1`, `CPU_4_AUTODOCK_VINA_1_2_7_8X1`, `CPU_3_GNINA_CNN_SCORING_NONE_8X1`, and `GPU_1_STANDALONE_GNINA_DEFAULT_8GPU` |
| `phase3b_run_hybrid_contiguous_e2e_and_merge.py` | `43,268` | `816b5230361040911cb806ace9ee7471e854d86df4ec575f8e3c45c19f00319b` | Contiguous end-to-end hybrid orchestrator (`4×2` P-core Windows Stage-1 + `8`-worker WSL2 GPU Stage-2) for `HYBRID_1_CONTIGUOUS_E2E_ARM_A_4X2_PLUS_CNN8` and `HYBRID_2_CONTIGUOUS_E2E_C1_4X2_PLUS_CNN8` |
| `phase3b_wsl_hybrid_contiguous_e2e_helper.py` | `27,052` | `0e89417fb8b8d9de24b7372f893c27e8262cb5a646a3c9873d426a207cc3df34` | WSL2 Linux helper invoked during contiguous hybrid runs (`bfhc01_rust_nms_helper prepare-and-verify`, `GNINA 1.3.3 --score_only --cpu 1` across 8 GPU workers, and `select-b3`) |
| `phase3b_wsl_speed_helper.py` | `50,105` | `de3b855a20283fdd1593c0591b37ac71016634533efe603ad8399aaec71665da` | WSL2 Linux helper for standalone WSL AutoDock Vina 1.2.7 (`8×1`) and standalone GNINA 1.3.3 CPU/GPU speed arms (`8×1` / `8` GPU workers) |
| `phase3b_posthoc_metadata_and_adapter_fixes.py` | `52,056` | `ed1abc47741dc0483799e0372bde330f28954156c3cd51ab41b385f70e94f6fc` | Post-hoc metadata consolidation and Kayit-24 atom-order evaluation adapter generating `eval_96_all_8_arms_kayit24.json` |

## 2. Original Workstation Topology & Relocation / Hardware Adaptation Requirements

1. **Original Reference Hardware & Process Isolation:**
   - **Host OS:** Windows 11 + WSL2 Ubuntu Linux.
   - **CPU:** 13th Gen Intel Core i9-13900HX with process affinity pinned to `8` physical P-core primary threads (`affinity mask = 0x00005555`, logical CPUs `[0, 2, 4, 6, 8, 10, 12, 14]`, zero E-cores and zero SMT siblings): `4` concurrent workers × `2` Rayon threads (`[0,2]`, `[4,6]`, `[8,10]`, `[12,14]`) for KITE3 `Arm A` and `C1`; `8` concurrent single-thread (`--cpu 1`) workers for Vina and GNINA CPU search.
   - **GPU:** NVIDIA GeForce RTX 4070 Laptop GPU (`8,188` MiB VRAM) running `8` concurrent WSL2 `GNINA v1.3.3` (`--score_only --cpu 1`) workers for `HYBRID_1` and `HYBRID_2` (and `8` concurrent GPU docking workers for `GPU_1`).
2. **Why Path & Hardware Adaptation Is Required Before Direct Execution:**
   - Because these five scripts are preserved **byte-identically** without editing historical campaign files, they contain original campaign-time absolute Windows/WSL paths, workstation quiet-machine sentinel checks (`HEAVY_COMPUTE_DONE.json`), and i9-13900HX-specific P-core lane masks (`0x00005555`). They must **not** be imported or executed unmodified on another workstation without updating directory constants and CPU topology masks to match the target host.
3. **Distinction From Portable Path-2 CLI Recipes & Path-1 Telemetry Replay:**
   - **Path 1 (`reproduce_archived_tables_and_stats.py` & `reproduce_manuscript_figures.py`):** Replays all exact measured R06 wall-clock timers, quartiles, and raw logs preserved in `r06-speed96-v1.0.0-bfhc01-raw-telemetry-and-logs.tar.gz` and `r06-speed96-v1.0.0-bfhc01-prenms-traces.tar.gz` (`tested`).
   - **Path 2 Portable CLI (`run_fresh_benchmark_recipes.py` -> `launcher/kite3_cli.py batch`):** Generates portable, relocatable `96`-job KITE3 Stage-1 and Stage-2 (`--reuse-stage1-dir`) batch manifests that run cleanly on any supported Windows/Linux machine (`separate_stage_functional_recipe`). Note that Stage-2-only `batch_wall_seconds` from a `--reuse-stage1-dir` batch run measures Stage-2 CNN rescoring alone and must not be conflated with the contiguous `4×2 + 8 GPU` end-to-end makespan measured by `phase3b_run_hybrid_contiguous_e2e_and_merge.py`.
