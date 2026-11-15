# KITE3 v1.1.0-bfhc01 User Manual & CLI Reference

## 1. Architectural Overview & The Four Execution Modes

KITE3 models flexible ligand docking on the full rigid-plus-torsion manifold $\mathcal{M} = \mathbb{R}^3 \times SO(3) \times \mathbb{T}^m$ ($d = 6 + m$ degrees of freedom) using analytical Jacobian backpropagation from Cartesian atomic gradients to internal coordinates and a dual-conformer-frame seeding strategy (**Strategy-B**: **Track-1** preserves input bond lengths and ring geometry; **Track-2** canonicalizes atom ordering via Morgan/Weisfeiler-Lehman topology, resets acyclic torsions to planar trans, aligns principal axes, and enables the 36-seed `Track2RingBridge` branch when $m \ge 6$).

The portable launcher (`kite3` on Linux/macOS, `kite3.cmd` / `kite3.ps1` on Windows, or `python -m launcher.kite3_cli`) exposes all **four modes** evaluated in the 2×2 factorial study:

| Mode (`--mode`) | Preset File | Stage-1 Grid Solver | Pose Ranking & Selection | Output Pose Cap |
| :--- | :--- | :--- | :--- | :--- |
| **`C1`** | `presets/c1.json` | Fixed-step `[52, 27]` diagonal ADADELTA (`133` grid evals/walker) | Frozen native `S_R8` (`S_B0 - 3 U_tor* + 6 [v_max* - 1]+`) + `0.25 Å` symmetry dedup + `1.50 Å` greedy symmetry NMS | `<= 10` poses |
| **`A`** | `presets/a.json` | Budget-matched `[52, 27]` two-loop L-BFGS (`m_hist = 5`, 4-trial Armijo backtracking, early stopping) | Frozen native `S_R8` (`S_B0 - 3 U_tor* + 6 [v_max* - 1]+`) + `0.25 Å` symmetry dedup + `1.50 Å` greedy symmetry NMS | `<= 10` poses |
| **`C1+CNN`** | `presets/c1_cnn.json` | Stage-1 `C1` native search exporting full pre-NMS union pool `U_union` (`pre_nms_trace.json`) | External frozen `GNINA 1.3.3 --score_only` (`default_ensemble`) on **all** `|U_union|` candidates -> `bfhc01_rust_nms_helper select-b3` (`-CNNscore` + `0.25 Å` dedup + `1.50 Å` symmetry NMS, **zero coordinate edits**) | `<= 10` poses |
| **`A+CNN`** | `presets/a_cnn.json` | Stage-1 `A` native search exporting full pre-NMS union pool `U_union` (`pre_nms_trace.json`) | External frozen `GNINA 1.3.3 --score_only` (`default_ensemble`) on **all** `|U_union|` candidates -> `bfhc01_rust_nms_helper select-b3` (`-CNNscore` + `0.25 Å` dedup + `1.50 Å` symmetry NMS, **zero coordinate edits**) | `<= 10` poses |

### 1.1 Why `+CNN` Modes Rescore the Full Pre-NMS Union Pool (`U_union`)
A critical methodological requirement of KITE3 is that **`C1+CNN` and `A+CNN` never rescore the post-NMS top-10 SDF (`poses_top10.sdf`)**.
1. In Stage 1, Track-1 and Track-2 refined candidates are merged via Stage-1 direct canonical-atom-order deduplication (`RMSD < 0.25 Å`) into the active pre-NMS union pool $U_{\text{union}}$ (`pre_nms_trace.json`, averaging ~107–108 candidates per task on `F_Bench`).
2. In Stage 2:
   - `bfhc01_rust_nms_helper prepare-and-verify` reconstructs `pool_poses.sdf` (`|U_union|` candidates) from `pre_nms_trace.json` and verifies 100% exact `pose_id` and `V2000` molblock parity (`B1 == Native`) against Stage-1 `poses_top10.sdf`.
   - External **GNINA v1.3.3** (`master:6fe1ce2+`, built-in `default_ensemble`, `--score_only --cpu 1`) scores every candidate $X_u \in U_{\text{union}}$ with **zero coordinate modification and zero local parameter fitting** (GNINA's CNN is an external frozen scorer, not a network trained by KITE3).
   - `bfhc01_rust_nms_helper select-b3` sorts all candidates in $U_{\text{union}}$ by $S_{\text{CNN}}(u) = -\text{CNNscore}(R, X_u)$ (tie-breaking strictly by ascending union index $u$) and applies Stage-2 symmetry-aware `0.25 Å` deduplication ($K_{\text{dedup}}$) followed by `1.50 Å` greedy symmetry-aware NMS ($K_{\text{NMS}}$, up to 10 poses). Because the top-ranked candidate (`rank = 0`) is evaluated when both $K_{\text{dedup}}$ and $K_{\text{NMS}}$ are empty, it is guaranteed to remain the Top-1 pose after Stage-2 NMS.

---

## 2. Frozen Scientific Preset Parameters (`presets/*.json`)

All four presets (`presets/c1.json`, `presets/a.json`, `presets/c1_cnn.json`, `presets/a_cnn.json`) lock the exact scientific parameters used across `F_Bench`, `External-60`, and `CASF271_SEEN_DEV`:

| Parameter | CLI Flag Passed to Native Engine | Frozen Value | Meaning |
| :--- | :--- | :--- | :--- |
| `ensemble_mode` | `--ensemble-mode` | `strategy-b` | Dual-conformer-frame search (`Track-1` input conformer + `Track-2` canonical all-trans/PCA + conditional groove/ring-bridge branches) |
| `selector_mode` | `--selector-mode` | `r8_tor_minus3_eclipsed_brake_trace` | Native `S_R8` selector with pre-NMS union trace export |
| `tor_prior_alpha` | `--tor-prior-alpha` | `-3.0` | Specific torsion prior weight in `S_R8` (`-3 U_tor*`) |
| `eclipsed_rotor_beta` | `--eclipsed-rotor-beta` | `6.0` | Eclipsed rotor brake penalty weight in `S_R8` (`+6 [v_max* - 1]+`) |
| `eclipsed_rotor_tau` | `--eclipsed-rotor-tau` | `1.0` | Eclipsed rotor brake threshold (`1.0`) |
| `s03_beta` | `--s03-beta` | `0.0` | Cross-track consensus weight (disabled / `0.0` in frozen baseline) |
| `s03_delta` | `--s03-delta` | `1.50` | Consensus bandwidth parameter (`1.50 Å`) |
| `walkers` | `--walkers` | `192` | Walkers per main branch (`67` 3-clique Kabsch, `77` sub-pocket, `48` global/metal) |
| `steps` | `--steps` | `50` | Base initial grid step setting (`B_init = 52` grid evaluations, `B_cycle = 27` grid evaluations per BPMC cycle) |
| `cycles` | `--cycles` | `3` | Multi-temperature basin-hopping Monte Carlo (BPMC) cycles (`kT = 2.16` exploration / `kT = 1.20` exploitation) |
| `seed` | `--seed` | `20261201` | Default deterministic Xorshift64* / Halton seed (`F_Bench` 3-seed protocol uses `20261201`, `20261202`, `20261203`) |
| `union_dedup_angstrom` | *(Internal / NMS helper)* | `0.25` | Stage-1 direct canonical RMSD dedup (`0.25 Å`) and Stage-2 symmetry-aware `d_sym` dedup (`0.25 Å`) |
| `nms_angstrom` | *(Internal / NMS helper)* | `1.50` | Stage-2 greedy heavy-atom symmetry-aware `d_sym` NMS radius (`1.50 Å`) |
| `max_output_poses` | *(Internal / NMS helper)* | `10` | Maximum output poses written to `poses_top10.sdf` / `b3_poses_top10.sdf` |

---

## 3. Command-Line Interface Reference

You can invoke KITE3 from **any working directory (`CWD`)**. The launcher resolves all user-supplied input and output paths (`--receptor`, `--ligand`, `--box`, `--out-dir`, `--out`, `--json`, `--trace-out`, `--reuse-stage1-dir`) to absolute paths before spawning the native engine with `cwd = <install_root>/weights` (where `src/calibrated_weights.json` and `src/track2/calibrated_weights.json` reside).

### 3.1 Single-Complex Execution (`run` or default invocation)

#### Native `A` or `C1` Mode
```bash
# Linux / WSL2
./kite3 run \
  --mode A \
  --receptor fixtures/1a30/receptor.pdb \
  --ligand fixtures/1a30/query.sdf \
  --box fixtures/1a30/box.json \
  --out-dir /tmp/kite3_1a30_arm_a \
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
  --out-dir .\runs\1a30_arm_a `
  --seed 20261201 `
  --threads 2
```

#### Two-Stage `A+CNN` or `C1+CNN` Mode (End-to-End Stage 1 + Stage 2)
```bash
# Linux (runs Stage-1 native ELF + Stage-2 GNINA 1.3.3 --score_only + select-b3)
./kite3 run \
  --mode A+CNN \
  --receptor fixtures/1a30/receptor.pdb \
  --ligand fixtures/1a30/query.sdf \
  --box fixtures/1a30/box.json \
  --out-dir ./runs/1a30_a_cnn \
  --gnina-bin /path/to/gnina \
  --gnina-env-json /path/to/env.json \
  --gpu-device 0 \
  --threads 2
```
```powershell
# Windows (runs Stage-1 native PE + WSL2 Linux Stage-2 GNINA 1.3.3 --score_only + select-b3)
.\kite3.cmd run `
  --mode A+CNN `
  --receptor fixtures\1a30\receptor.pdb `
  --ligand fixtures\1a30\query.sdf `
  --box fixtures\1a30\box.json `
  --out-dir .\runs\1a30_a_cnn `
  --gnina-bin /path/to/wsl/gnina `
  --gnina-env-json /path/to/wsl/env.json `
  --wsl-distro Ubuntu-24.04 `
  --gpu-device 0 `
  --threads 2
```

#### Reusing an Existing Stage-1 Union Pool (`--reuse-stage1-dir`)
If you have already executed Stage 1 (`C1` or `A`) and saved its output directory containing `poses_top10.sdf`, `pre_nms_trace.json`, and `kite3_run_summary.json`, pass `--reuse-stage1-dir <dir>` to run **only Stage-2 CNN rescoring and `select-b3` NMS** without re-running the Stage-1 conformational search:
```bash
./kite3 run \
  --mode A+CNN \
  --receptor fixtures/1a30/receptor.pdb \
  --ligand fixtures/1a30/query.sdf \
  --box fixtures/1a30/box.json \
  --reuse-stage1-dir ./runs/1a30_arm_a \
  --out-dir ./runs/1a30_a_cnn_reused \
  --gnina-bin /path/to/gnina \
  --gnina-env-json /path/to/env.json
```
> [!IMPORTANT]
> **Strict Stage-1 Provenance & Content-Hash Verification:** Before invoking any Stage-2 helper or GNINA subprocess, `--reuse-stage1-dir` requires and validates `kite3_run_summary.json` inside the Stage-1 directory using cryptographic **SHA-256 content hashes** (never brittle absolute path strings, so moved or renamed Stage-1 folders remain portable):
> 1. Stage-1 `base_arm` / `mode` matches the requested base arm (`C1` for `C1+CNN`, `A` for `A+CNN`), preventing cross-arm pool reuse.
> 2. Stage-1 `seed` matches the requested `--seed`.
> 3. SHA-256 digests of the current `--receptor`, `--ligand`, and `--box` files match the Stage-1 recorded input SHA-256s.
> 4. Stage-1 frozen scientific preset parameters (`ensemble_mode`, `selector_mode`, `tor_prior_alpha`, `eclipsed_rotor_beta`, `eclipsed_rotor_tau`, `s03_beta`, `s03_delta`, `walkers`, `steps`, `cycles`) match the requested run.
> 5. Engine and calibrated weight SHA-256 identities match (respecting `--allow-custom-binaries`).
> 6. Current on-disk SHA-256 digests of `poses_top10.sdf` and `pre_nms_trace.json` match the digests recorded in `kite3_run_summary.json`.
> If `kite3_run_summary.json` is missing or any check fails, the launcher fails closed before spawning any subprocess.

### 3.2 Batch Manifest Execution (`batch`)
To dock multiple complexes or seeds in parallel across `--workers` concurrent jobs (each using `--threads` Rayon threads):
```bash
./kite3 batch \
  --mode A \
  --manifest /path/to/jobs_manifest.json \
  --out-dir /path/to/batch_outputs \
  --workers 4 \
  --threads 2
```
Batch manifests can be JSON (a list of objects or `{"jobs": [...]}`) or CSV with columns `job_id`, `complex_id` (or `pdb_id`), `receptor` (or `receptor_pdb`), `ligand` (or `query_sdf`), `box` (or `box_json`), and optional `seed`, `out_dir`, and `stage1_dir`:
- **Multi-Seed Safe Default `job_id` Derivation:** When a batch job omits an explicit `job_id`, the launcher derives `job_id = "<complex_id>_seed<seed>"` using the job's effective seed (so two rows with `complex_id: "1A30"` and `seed: 0` vs `seed: 1` automatically receive distinct `job_id`s `1A30_seed0` and `1A30_seed1` and distinct output subdirectories `<out_dir>/1A30_seed0` and `<out_dir>/1A30_seed1`).
- **Safe `job_id` Path-Containment Guard:** Whenever a job's output directory is derived from `--out-dir` (`<out_root>/<job_id>`), `job_id` must be a safe single directory name contained directly within `--out-dir` (empty strings, `.`, `..`, `/` or `\` separators, and `:` Windows drive/stream prefixes are rejected before any directory is created).
- **Pre-Flight Collision Rejection (Fail-Closed):** Before creating any output directory or spawning any subprocess, `kite3 batch` validates all parsed jobs and fails closed if any two jobs share a duplicate `job_id` or resolve to the same normalized `out_dir`.

---

## 4. Complete Runtime & Hardware Flags

KITE3 never hardcodes laptop-specific CPU core affinities, `/tmp` staging paths, or user home directories. All runtime and hardware settings are user-configurable via CLI flags or environment variables:

| CLI Flag | Environment Variable | Default | Description |
| :--- | :--- | :--- | :--- |
| `--mode {C1,A,C1+CNN,A+CNN}` | `KITE3_MODE` | *(Required)* | Execution mode (`C1`, `A`, `C1+CNN`, or `A+CNN`). Case-insensitive aliases `c1`, `a`, `c1_cnn`, `a_cnn` are also accepted. |
| `--receptor <path>` | — | *(Required)* | Path to prepared receptor structure (`receptor.pdb`). |
| `--ligand <path>` | — | *(Required)* | Path to prepared 3D query ligand conformer (`query.sdf`). Passing `kristal_ligand.sdf` / `crystal_ligand.sdf` is rejected fail-closed. |
| `--box <path>` | — | *(Required)* | Path to pocket search box JSON (`box.json`). Required for Stage 1; optional when `--reuse-stage1-dir` is used. |
| `--out-dir <dir>` | — | *(Required)* | Output directory for poses, JSON summaries, and Stage-1/Stage-2 traces. |
| `--out <path>` | — | `<out-dir>/poses_top10.sdf` | Optional explicit path for the final top-10 SDF file. |
| `--json <path>` | — | `<out-dir>/docking_result.json` | Optional explicit path for the native engine JSON summary. |
| `--trace-out <path>` | — | `<out-dir>/pre_nms_trace.json` | Optional explicit path for the Stage-1 pre-NMS union pool trace JSON. |
| `--reuse-stage1-dir <dir>` | — | `None` | (`C1+CNN` / `A+CNN` only) Reuse `poses_top10.sdf` and `pre_nms_trace.json` from an existing Stage-1 directory after verifying `kite3_run_summary.json` SHA-256 content hashes (arm, seed, inputs, preset parameters, engine/weights, and output artifacts). |
| `--install-root <dir>` | `KITE3_INSTALL_ROOT` | Auto-resolved bundle root | Root directory of the extracted KITE3 bundle containing `presets/`, `weights/`, and `bin/` (required only if invoking `kite3` from a non-editable wheel install outside the extracted bundle). |
| `--seed <int>` | — | `20261201` | Deterministic RNG seed. |
| `--threads <int>` | `RAYON_NUM_THREADS` | `2` | Number of Rayon CPU threads per native engine or NMS helper invocation. |
| `--workers <int>` | — | `1` | Number of concurrent complex jobs in `batch` mode. |
| `--cpu-affinity <spec>` | — | `None` | Optional CPU core pin list (e.g. `0-1` on Linux via `taskset -c`); never set unless explicitly requested by user. |
| `--gpu-device <id>` | `CUDA_VISIBLE_DEVICES` | `"0"` | GPU device index passed to external `GNINA 1.3.3 --score_only`. |
| `--cpu-only` | — | `False` | Force CPU-only execution in GNINA (`CUDA_VISIBLE_DEVICES=""` and `--no_gpu`). |
| `--engine-bin <path>` | `KITE3_ENGINE_BIN` | Auto-resolved | Explicit override path to `kite3_c1[.exe]` or `kite3_arm_a[.exe]`. |
| `--nms-helper <path>` | `KITE3_NMS_HELPER` | Auto-resolved | Explicit override path to `bfhc01_rust_nms_helper`. |
| `--bin-root <dir>` | `KITE3_BIN_ROOT` | `<install_root>/bin` | Root directory containing `windows-x86_64/` and `linux-x86_64/` binary subdirectories. |
| `--weights-root <dir>` | `KITE3_WEIGHTS_ROOT` | `<install_root>/weights` | Directory containing `src/calibrated_weights.json` and `src/track2/calibrated_weights.json`. |
| `--gnina-bin <path>` | `KITE3_GNINA_BIN` | `gnina` on `PATH` | Path to external `GNINA v1.3.3` binary (`gnina.cuda12.8.static`). On Windows, may be a WSL2 POSIX path (`/opt/gnina/gnina`) or Windows path. |
| `--gnina-env-json <path>` | `KITE3_GNINA_ENV_JSON` | Auto-checks sibling `env.json` | Optional JSON file specifying environment variables (such as `LD_LIBRARY_PATH` for `libcudnn.so.9`) for external GNINA execution. |
| `--wsl-distro <name>` | `KITE3_WSL_DISTRO` | Default WSL2 distro | WSL2 distribution name (e.g. `Ubuntu-24.04`) used on Windows for Stage-2 CNN rescoring (invoked via `wsl.exe -d <distro> --exec` to preserve exact `argv` without login-shell expansion). |
| `--allow-custom-binaries` | — | `False` | Allow user-recompiled binaries or modified weight files whose SHA-256 differs from the frozen release hashes. |

---

## 5. Input & Output File Schemas

### 5.1 Input `box.json` Schema
`box.json` specifies the cubic binding-site search box center `(cx, cy, cz)` and side lengths `(sx, sy, sz)` in Ångströms (supporting both `center`/`size` arrays and `center_x`/`size_x` scalar keys):
```json
{
  "center": [9.669, 25.002, 4.496],
  "size": [22.0, 22.0, 22.0]
}
```

### 5.2 Native Mode (`C1` and `A`) Output Files in `--out-dir`
- `poses_top10.sdf`: Final top-10 docked poses ranked by `S_R8` after Stage-2 `0.25 Å` symmetry dedup and `1.50 Å` symmetry-aware greedy NMS (`V2000` SDF format with pose metadata tags).
- `docking_result.json`: Native engine execution summary, per-pose energy breakdown, internal geometry gate (`V_phys`) status, and evaluation counters (`grid_eval_count`, `exact_eval_count`).
- `pre_nms_trace.json`: Complete Stage-1 pre-NMS union candidate pool $U_{\text{union}}$ (`trace.pre_nms_candidates`) required for Stage-2 CNN rescoring.
- `kite3_run_summary.json` & `kite3_run_manifest.json`: Portable launcher provenance and Stage-1 verification receipts recording base arm, seed, preset parameters, engine/weight SHA-256 digests, input/output SHA-256 digests, exit code, and wall-clock time.

### 5.3 Two-Stage CNN Mode (`C1+CNN` and `A+CNN`) Additional Output Files in `--out-dir`
- `stage1_poses_top10.sdf`: Preserved copy of the Stage-1 native `S_R8` top-10 SDF.
- `pool_poses.sdf`: Full pre-NMS union candidate pool (`|U_union|` poses) reconstructed by `bfhc01_rust_nms_helper prepare-and-verify`.
- `b1_verify.json` & `b1_b2_meta.json`: Verification receipt confirming `b1_pose_id_mismatches == 0` and `v2000_molblock_mismatches == 0` (`B1 == Native` exact parity).
- `gnina_scores.json` & `gnina_telemetry.json`: Parsed `CNNscore`, `CNNaffinity`, `CNNvariance`, and `Affinity` across all `|U_union|` candidates from `GNINA 1.3.3 --score_only`.
- `b3_poses_top10.sdf` & `poses_top10.sdf`: Final CNN-rescored top-10 poses selected by `bfhc01_rust_nms_helper select-b3` (`-CNNscore` ranking + `0.25 Å` dedup + `1.50 Å` symmetry NMS, zero coordinate changes).
- `b3_meta.json` & `b3_summary.json`: Detailed metadata for the selected `B3` top-10 poses (`b3_top10_pose_ids`, `b3_top10_cnnscores`, `b3_top10_cnnaffinities`, `b3_top10_vina_affinities`).

---

## 6. Bundled Technical Verification Fixture (`fixtures/1a30/`)

The repository includes a single self-contained technical verification fixture in `fixtures/1a30/`:
- **RCSB PDB Entry:** `1A30` (HIV-1 protease in complex with a hydrophilic octapeptide inhibitor; Louis et al., *Biochemistry* 1998, 37, 2105–2110, DOI: `10.1021/bi972059x`).
- **Cohort Provenance:** Member of the `CASF271_SEEN_DEV` mechanism/calibration development cohort (`in_fbench = false`; verified absent from all `1,512` `F_Bench` complexes). Selected deterministically (`first alphabetical PDB ID in CASF271_SEEN_DEV`) with zero selection on docking accuracy.
- **Bundled Runtime Inputs Only:**
  - `fixtures/1a30/receptor.pdb` (`122,800` bytes, `SHA-256: a0fdd8ebb0112d71be2c645f49d568f67a1ae953fc4047a5d9aad26846853f2a`)
  - `fixtures/1a30/query.sdf` (`2,275` bytes, `SHA-256: 1200cde08a75bc2a3872f28d70612fedc67faa39f009e7b9e99bf752715f9187`)
  - `fixtures/1a30/box.json` (`298` bytes, `SHA-256: a871dbb0176bf094cec9e256e494beab852eee1f1da69cd238d922c27c2fa750`)
  - `fixtures/1a30/FIXTURE_PROVENANCE.json`
- **Strict Reference Exclusion & Redistribution Boundary:** The experimental crystal ligand file (`kristal_ligand.sdf`, `SHA-256: 1904986d...`) is **not** bundled in `fixtures/1a30/` and is never passed to runtime docking. Including this single prepared RCSB PDB `1A30` example for CLI verification does not redistribute or imply redistribution of the commercial CASF-2016 benchmark suite.
