# KITE3 v1.1.0-bfhc01 Installation & Platform Guide

## 1. Distribution Overview & Archive Layout

KITE3 (`v1.1.0-bfhc01`) is distributed in three release archives:

| Archive | Target Platform | Bundled Executables & Contents |
| :--- | :--- | :--- |
| `kite3-v1.1.0-bfhc01-windows-x86_64.zip` | Windows 10/11 (`x86_64`) + optional WSL2 for `+CNN` modes | `bin/windows-x86_64/kite3_c1.exe`, `bin/windows-x86_64/kite3_arm_a.exe`, `bin/linux-x86_64/bfhc01_rust_nms_helper` (for WSL2 Stage-2 CNN NMS), `weights/`, `launcher/`, `presets/`, `fixtures/1a30/`, `engines/`, `docs/`, `zenodo/` |
| `kite3-v1.1.0-bfhc01-linux-x86_64.tar.gz` | Linux (`x86_64`, `glibc >= 2.34`) | `bin/linux-x86_64/kite3_c1`, `bin/linux-x86_64/kite3_arm_a`, `bin/linux-x86_64/bfhc01_rust_nms_helper` (all mode `0755`), `weights/`, `launcher/`, `presets/`, `fixtures/1a30/`, `engines/`, `docs/`, `zenodo/` |
| `kite3-v1.1.0-bfhc01-source.zip` | Cross-platform source distribution | Complete Rust crates (`engines/c1_windows_port`, `engines/arm_a_windows_port`, `engines/bfhc01_rust_nms_helper`), `weights/`, `build_scripts/`, `launcher/`, `presets/`, `fixtures/1a30/`, `docs/`, `zenodo/` (zero precompiled binary blobs) |

---

## 2. Platform & Dependency Matrix across All Four Modes

KITE3 provides **two native Rust search engines** (`C1` and `A`) and **four explicit execution modes** (`C1`, `A`, `C1+CNN`, `A+CNN`):

| Mode | Search Solver | Pose Selector | Windows 10/11 (`x86_64`) Execution Path | Linux (`x86_64`) Execution Path | External Runtime Dependencies |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`C1`** | Budgeted `[52, 27]` diagonal ADADELTA | Frozen native `S_R8` + `0.25 Å` dedup + `1.50 Å` symmetry NMS | Native Windows `PE32+` (`kite3_c1.exe`) | Native Linux `ELF64` (`kite3_c1`) | Python `>= 3.9` standard library (for `kite3` CLI wrapper) |
| **`A`** | Budget-matched `[52, 27]` internal-coordinate L-BFGS (`m_hist = 5`) | Frozen native `S_R8` + `0.25 Å` dedup + `1.50 Å` symmetry NMS | Native Windows `PE32+` (`kite3_arm_a.exe`) | Native Linux `ELF64` (`kite3_arm_a`) | Python `>= 3.9` standard library (for `kite3` CLI wrapper) |
| **`C1+CNN`** | Stage-1 `C1` full pre-NMS union pool (`U_union`) | Stage-2 external `GNINA 1.3.3 --score_only` (`default_ensemble`) + `bfhc01_rust_nms_helper select-b3` | **Hybrid two-stage:** Native Windows `PE32+` Stage-1 (`kite3_c1.exe`) + **WSL2 Linux Stage-2** (`GNINA 1.3.3` + `bfhc01_rust_nms_helper`) | Native Linux `ELF64` Stage-1 (`kite3_c1`) + Linux Stage-2 (`GNINA 1.3.3` + `bfhc01_rust_nms_helper`) | Python `>= 3.9`, external `GNINA 1.3.3` (`gnina.cuda12.8.static`), CUDA 12 / cuDNN 9 runtime (`libcudnn.so.9`), and WSL2 on Windows |
| **`A+CNN`** | Stage-1 `A` full pre-NMS union pool (`U_union`) | Stage-2 external `GNINA 1.3.3 --score_only` (`default_ensemble`) + `bfhc01_rust_nms_helper select-b3` | **Hybrid two-stage:** Native Windows `PE32+` Stage-1 (`kite3_arm_a.exe`) + **WSL2 Linux Stage-2** (`GNINA 1.3.3` + `bfhc01_rust_nms_helper`) | Native Linux `ELF64` Stage-1 (`kite3_arm_a`) + Linux Stage-2 (`GNINA 1.3.3` + `bfhc01_rust_nms_helper`) | Python `>= 3.9`, external `GNINA 1.3.3` (`gnina.cuda12.8.static`), CUDA 12 / cuDNN 9 runtime (`libcudnn.so.9`), and WSL2 on Windows |

> [!IMPORTANT]
> **Honest Windows CNN Boundary:** There is **no native Windows PE executable for GNINA CNN rescoring**. On Windows, `C1+CNN` and `A+CNN` execute Stage-1 conformational search natively via Windows `PE32+` (`kite3_c1.exe` or `kite3_arm_a.exe`), exporting the full pre-NMS union pool (`pre_nms_trace.json`), and automatically invoke WSL2 Linux for Stage-2 (`bfhc01_rust_nms_helper prepare-and-verify` -> external `GNINA v1.3.3 --score_only` -> `bfhc01_rust_nms_helper select-b3`).

---

## 3. Native Engine Binary Requirements & SHA-256 Verification Pins

By default, the KITE3 launcher verifies the cryptographic SHA-256 digest of every bundled binary and calibrated weight file before execution:

| Artifact | Archive Relative Path | Format | Size (Bytes) | Frozen SHA-256 Digest |
| :--- | :--- | :--- | :--- | :--- |
| **C1 Windows PE** | `bin/windows-x86_64/kite3_c1.exe` | `PE32+` (`x86_64-pc-windows-gnu`) | `3,382,784` | `f18b63cbc71895ede5c3e7f93dbbb308460f12de7b9114a8f29f0d0f0e14811e` |
| **Arm A Windows PE** | `bin/windows-x86_64/kite3_arm_a.exe` | `PE32+` (`x86_64-pc-windows-gnu`) | `3,422,208` | `b7707554b80047e771da255f915a7e539ad5ee557ebb597361d06e9e6c2d4c7f` |
| **C1 Linux ELF** | `bin/linux-x86_64/kite3_c1` | `ELF64` (`x86_64-unknown-linux-gnu`) | `3,467,288` | `69c4f484bf52b961a0209d80feb7cd8c0bf90b5bb569e7c3eadeb7912b6e47eb` |
| **Arm A Linux ELF** | `bin/linux-x86_64/kite3_arm_a` | `ELF64` (`x86_64-unknown-linux-gnu`) | `3,506,480` | `316aa8ee3c7ab8ee9d5b6c51e5fc9b90e481d8e6724a1c7836d91dc6af330694` |
| **NMS Helper Linux ELF** | `bin/linux-x86_64/bfhc01_rust_nms_helper` | `ELF64` (`x86_64-unknown-linux-gnu`) | `1,412,592` | `5967b12f549e9c41b126a737937cf1b37cff95fa38303d706712ecfe507b9a16` |
| **Track-1 Calibrated Weights** | `weights/src/calibrated_weights.json` | JSON | `2,608` | `5c4df40f36528ada67d18efbd5a5d89c12bb1fdf5842f260ef96d2a136a7666c` |
| **Track-2 Calibrated Weights** | `weights/src/track2/calibrated_weights.json` | JSON | `2,783` | `ebc7e71a317bbc7359c4a562d6576fc21e8a9389101ddea420e97b5e2e92b69b` |

### 3.1 Windows Dynamic Library Imports (`PE32+`)
Static import inspection confirms that `kite3_c1.exe` and `kite3_arm_a.exe` depend only on standard Windows 10/11 OS and Universal CRT DLLs (`KERNEL32.dll`, `ntdll.dll`, `bcryptprimitives.dll`, `api-ms-win-core-synch-l1-2-0.dll`, and `api-ms-win-crt-{environment,heap,math,runtime,stdio,string}-l1-1-0.dll`). No third-party DLLs or Visual C++ redistributable installers are required beyond standard Windows 10/11.

### 3.2 Linux Dynamic Library Imports & `GLIBC_2.34` Floor (`ELF64`)
Static ELF inspection confirms that `kite3_c1`, `kite3_arm_a`, and `bfhc01_rust_nms_helper` use interpreter `/lib64/ld-linux-x86-64.so.2`, link dynamically only against `libc.so.6` and `libm.so.6`, and embed symbol version labels up to **`GLIBC_2.34`**.
- **Supported out-of-the-box:** Linux `x86_64` distributions shipping `glibc >= 2.34` (e.g., Ubuntu 22.04 LTS / 24.04 LTS, Debian 12+, RHEL / Rocky / AlmaLinux 9+, Fedora 35+).
- **Older `glibc` (< 2.34), `musl` libc, or non-`x86_64` CPUs:** Recompile directly from the frozen Rust crates under `engines/` (see Section 5 below) and pass `--allow-custom-binaries` to the launcher.

---

## 4. Installing External `GNINA v1.3.3` for `C1+CNN` and `A+CNN` Modes

KITE3 does **not** train or redistribute a custom CNN model, nor does it bundle the ~2.06 GB third-party GNINA binary inside KITE3 release archives. Instead, `C1+CNN` and `A+CNN` invoke the official external **GNINA v1.3.3** release binary in `--score_only --cpu 1` mode (`default_ensemble`) over the full pre-NMS union candidate pool (`U_union`).

### 4.1 Pinned Official GNINA v1.3.3 Release Asset
- **Official Release Page:** `https://github.com/gnina/gnina/releases/tag/v1.3.3`
- **Asset Filename:** `gnina.cuda12.8.static` (`master:6fe1ce2+`, built Oct 22, 2025)
- **Direct Download URL:** `https://github.com/gnina/gnina/releases/download/v1.3.3/gnina.cuda12.8.static`
- **Exact File Size:** `2,056,131,000` bytes (~2.06 GB)
- **Exact SHA-256 Digest:** `3340c1f49cd3c7c84d8699182a1c6af13c7fa2a22448d1204640446106f72172`

To download and verify the pinned GNINA v1.3.3 binary on Linux (or inside WSL2 Ubuntu on Windows):

```bash
mkdir -p "$HOME/bin/gnina-1.3.3"
curl -fL "https://github.com/gnina/gnina/releases/download/v1.3.3/gnina.cuda12.8.static" \
  -o "$HOME/bin/gnina-1.3.3/gnina"
echo "3340c1f49cd3c7c84d8699182a1c6af13c7fa2a22448d1204640446106f72172  $HOME/bin/gnina-1.3.3/gnina" | sha256sum -c -
chmod 0755 "$HOME/bin/gnina-1.3.3/gnina"
```

### 4.2 Critical Runtime Requirement: CUDA 12.8 & cuDNN 9 Shared Libraries (`libcudnn.so.9`)
> [!WARNING]
> **Important Note on `gnina.cuda12.8.static`:** Despite the `.static` filename suffix, the official `gnina.cuda12.8.static` binary dynamically requires **CUDA 12.8 and cuDNN 9 shared libraries** (including `libcudnn.so.9`, `libcublas.so.12`, and `libcudart.so.12`) at runtime. Running `gnina --version` without CUDA 12 / cuDNN 9 libraries on the dynamic loader path will fail with `error while loading shared libraries: libcudnn.so.9: cannot open shared object file`.

If your CUDA 12 / cuDNN 9 shared libraries are installed in a Conda/virtual environment or non-system directory (rather than `/usr/lib/x86_64-linux-gnu`), create an `env.json` file alongside `gnina` (or pass `--gnina-env-json /path/to/env.json` / `KITE3_GNINA_ENV_JSON`):

```json
{
  "env": {
    "LD_LIBRARY_PATH": "/path/to/cudnn9/lib:/path/to/cuda-12.8/lib64"
  }
}
```
*(Both the nested `{"env": {"LD_LIBRARY_PATH": "..."}}` schema and the flat `{"LD_LIBRARY_PATH": "..."}` schema are supported by KITE3.)*

### 4.3 WSL2 DrvFs Binary Staging & Direct `--exec` Argument Transport on Windows
When running `C1+CNN` or `A+CNN` on Windows, if the KITE3 directory is extracted on a Windows NTFS volume (mounted in WSL2 via DrvFs where Linux execute permissions may be absent), KITE3 automatically copies `bin/linux-x86_64/bfhc01_rust_nms_helper` atomically into the WSL2 Linux user cache:
- `$XDG_CACHE_HOME/kite3/bin/5967b12f549e/bfhc01_rust_nms_helper` (or `$HOME/.cache/kite3/bin/5967b12f549e/bfhc01_rust_nms_helper`)
- Sets `0755` permissions and verifies `SHA-256 == 5967b12f549e9c41b126a737937cf1b37cff95fa38303d706712ecfe507b9a16` inside WSL2 before running Stage-2. KITE3 never stages executables into `/tmp`.
- **Direct `wsl.exe --exec` Transport (Never the Double-Hyphen Login-Shell Flag):** All Windows-to-WSL2 subprocess calls in KITE3 use `wsl.exe -d <distro> --exec env ...` rather than the double-hyphen login-shell flag. Because the double-hyphen flag invokes the user's default Linux login shell (which prematurely expands `$1`, `$DST`, `!`, or whitespace before an inner command runs), KITE3 always uses `--exec` so that paths containing spaces, non-ASCII Unicode characters, `!`, or `$` are passed directly via `execve` without shell interpolation. When testing WSL2 manually from Windows PowerShell/CMD, always use `--exec` (for example: `wsl.exe -d Ubuntu-24.04 --exec /opt/gnina/gnina --version`).

---

## 4.4 Launcher Invocation, Editable Install, and `--install-root` / `KITE3_INSTALL_ROOT`

KITE3 is designed as a self-contained directory bundle containing `launcher/`, `presets/`, `weights/`, `bin/`, and `fixtures/`.

1. **Direct Portable Execution (Recommended — Zero Installation Required):**
   Run `./kite3` (Linux/WSL2), `.\kite3.cmd` / `.\kite3.ps1` (Windows), or `python -m launcher.kite3_cli` directly from the extracted release archive. You can invoke these entrypoints from **any current working directory (`CWD`)**; the wrapper scripts automatically locate the sibling `presets/`, `weights/`, and `bin/` directories.
2. **Optional Editable Python Installation (`pip install -e .`):**
   If you want the `kite3` console script on your Python environment's `PATH`, install in **editable mode** so `launcher/` stays bound to the extracted repository/bundle root:
   ```bash
   pip install --no-build-isolation --no-deps -e .
   ```
3. **Using `--install-root` or `KITE3_INSTALL_ROOT` with Non-Editable Wheel Installs:**
   > [!IMPORTANT]
   > An ordinary non-editable `pip install .` copies only the Python `launcher/` package into `site-packages/` without the sibling `presets/`, `weights/`, or `bin/` directories. If you invoke `kite3` from a non-editable wheel installation (or from an external location), you **must** point KITE3 to the extracted bundle directory via `--install-root <path-to-kite3-bundle>` or `export KITE3_INSTALL_ROOT=<path-to-kite3-bundle>`. KITE3 validates that `<install_root>/presets` and `<install_root>/weights` exist before running and fails closed with an actionable message if they are missing.

---

## 5. Building KITE3 from Source (`engines/` & `build_scripts/`)

If you are using `kite3-v1.1.0-bfhc01-source.zip` or building on a system where the precompiled binaries do not match your OS/libc/CPU, compile the three frozen Rust crates (`engines/c1_windows_port`, `engines/arm_a_windows_port`, and `engines/bfhc01_rust_nms_helper`) using Rust (`cargo build --release --locked`).

> [!NOTE]
> Keep `engines/bfhc01_rust_nms_helper` as a sibling directory of `engines/c1_windows_port` so its relative `[dependencies]` path (`../c1_windows_port`) resolves without modifying `Cargo.toml`.

### 5.1 Linux `x86_64` Native Build
```bash
bash build_scripts/build_linux_x86_64.sh
```
Or manually:
```bash
cd engines/c1_windows_port && cargo build --release --locked
cd ../arm_a_windows_port && cargo build --release --locked
cd ../bfhc01_rust_nms_helper && cargo build --release --locked
```

### 5.2 Windows `x86_64` Build (MSVC or GNU/MinGW)
On Windows PowerShell with the Rust MSVC toolchain:
```powershell
.\build_scripts\build_windows_x86_64_msvc.ps1
```
Or cross-compiling `x86_64-pc-windows-gnu` (matching the historical Campaign 21 build profile):
```bash
bash build_scripts/build_windows_x86_64_gnu.sh
```
When running self-compiled binaries whose timestamps/compiler metadata produce a different SHA-256 than the frozen release binaries, pass `--allow-custom-binaries` to `kite3`.

---

## 6. Host Structure Preparation vs. Native Engine Boundary

- **At Runtime (Zero Third-Party Python Packages):** The KITE3 native engines (`kite3_c1`, `kite3_arm_a`, `bfhc01_rust_nms_helper`) and the Python launcher read prepared `receptor.pdb`, `query.sdf`, and `box.json` directly using only the Python 3.9+ standard library. **RDKit is NOT required at runtime to dock prepared inputs.**
- **Upstream Input Preparation (From Raw PDB/mmCIF and SMILES):** If you are preparing new protein targets from raw RCSB PDB/mmCIF files or generating reference-free 3D starting ligand conformers (`ETKDGv3` + `MMFF94`) from 2D SMILES strings, you need an external Python chemistry environment (as used in the `F_Bench` F1/F2 preparation pipeline: `Python 3.12.3`, `RDKit 2025.09.4`, `PoseBusters 0.6.5`, `Gemmi 0.7.5`, `OpenMM 8.6.1`, `PDBFixer 1.12.0`). See `docs/FBENCH_DATASET_AND_CAPSULE_GUIDE.md` for the exact preparation protocol.
- **Statistical Replay & Toolchain Version Reconciliation (`historical_claimed_in_capsule_text` vs. `actual_probed_and_replay_verified`):** While `ENVIRONMENT_AND_TOOL_VERSIONS.json` inside the sealed V9 capsule contained a clerical text string `"R 4.5.2 (2025-10-31 ucrt)"`, the actual R runtime used in V6/V9 (`verify_standalone_out_of_tree_v6.py`) and live-verified via isolated `Rscript --vanilla analyse_v6.R` (`9` result files regenerated across `7,805` leaf cells with `0` mismatches) is **`R 4.6.2 (2026-10-29 ucrt)`** with **`data.table 1.18.6.1`** and **`jsonlite 2.0.0`** (alongside `rustc 1.99.1 (58cf8f9c3 2026-10-13)`, `GNINA 1.3.3` [`3340c1f4...`], and `Boltz-2 2.2.1`; see `docs/BENCHMARK_REPRODUCTION.md` Section 6).

---

## 7. Environment Verification (`doctor` / `--check-env`)

Before running docking jobs, verify your installation, weights SHA-256 digests, engine binaries, and (optionally) WSL2 / GNINA configuration with zero scientific engine calls:

```bash
# Check native C1 and A readiness
./kite3 doctor --mode A

# Check C1+CNN / A+CNN readiness (including WSL2 on Windows, NMS helper, and external GNINA 1.3.3)
./kite3 doctor --mode A+CNN --gnina-bin /path/to/gnina --gnina-env-json /path/to/env.json
```
On Windows PowerShell or Command Prompt:
```powershell
.\kite3.cmd doctor --mode A
.\kite3.cmd doctor --mode A+CNN --gnina-bin /path/to/gnina --gnina-env-json /path/to/env.json --wsl-distro Ubuntu-24.04
```
