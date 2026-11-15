# KITE3 Release Binary Payload Specification (`v1.1.0-bfhc01`)

To keep the Git source repository clean of binary blobs (enforced by `.gitignore`), compiled Windows PE32+ (`.exe`) and Linux ELF64 executables are **not** stored inside the tracked `binary_payload/` directory.

Instead, the five frozen, cold-verified binaries are staged at:
`KITE3_RELEASE_CANDIDATE_20261115/assembler_inputs/bin/`
and packaged into the platform release archives at `bin/<platform>/` during release archive assembly.

## Frozen Binary Inventory & Checksums

| Binary ID | Archive Relative Path | Format | Size (Bytes) | SHA-256 Digest | Windows ZIP | Linux `.tar.gz` |
|---|---|---|---:|---|---|---|
| `c1_windows_pe` | `bin/windows-x86_64/kite3_c1.exe` | PE32+ (`x86_64`) | `3,382,784` | `f18b63cbc71895ede5c3e7f93dbbb308460f12de7b9114a8f29f0d0f0e14811e` | Yes | No |
| `arm_a_windows_pe` | `bin/windows-x86_64/kite3_arm_a.exe` | PE32+ (`x86_64`) | `3,422,208` | `b7707554b80047e771da255f915a7e539ad5ee557ebb597361d06e9e6c2d4c7f` | Yes | No |
| `c1_linux_elf` | `bin/linux-x86_64/kite3_c1` | ELF64 PIE (`x86_64`) | `3,467,288` | `69c4f484bf52b961a0209d80feb7cd8c0bf90b5bb569e7c3eadeb7912b6e47eb` | No | Yes (`0755`) |
| `arm_a_linux_elf` | `bin/linux-x86_64/kite3_arm_a` | ELF64 PIE (`x86_64`) | `3,506,480` | `316aa8ee3c7ab8ee9d5b6c51e5fc9b90e481d8e6724a1c7836d91dc6af330694` | No | Yes (`0755`) |
| `nms_helper_linux_elf` | `bin/linux-x86_64/bfhc01_rust_nms_helper` | ELF64 PIE (`x86_64`) | `1,412,592` | `5967b12f549e9c41b126a737937cf1b37cff95fa38303d706712ecfe507b9a16` | Yes (WSL2 CNN) | Yes (`0755`) |

## Archive Packaging Layout

1. **Windows Release Archive (`kite3-v1.1.0-bfhc01-windows-x86_64.zip`):**
   - Bundles `bin/windows-x86_64/kite3_c1.exe` and `bin/windows-x86_64/kite3_arm_a.exe` for native Windows execution of `C1` and `A` modes.
   - Also bundles `bin/linux-x86_64/bfhc01_rust_nms_helper` so that Windows `C1+CNN` and `A+CNN` modes can execute Stage-2 pre-NMS pool verification (`prepare-and-verify`) and post-GNINA symmetry-aware NMS selection (`select-b3`) inside WSL2 alongside an external Linux `gnina` (`v1.3.3`) installation.

2. **Linux Release Archive (`kite3-v1.1.0-bfhc01-linux-x86_64.tar.gz`):**
   - Bundles `bin/linux-x86_64/kite3_c1`, `bin/linux-x86_64/kite3_arm_a`, and `bin/linux-x86_64/bfhc01_rust_nms_helper` with `0755` (`rwxr-xr-x`) permissions.

3. **Source Release Archive (`kite3-v1.1.0-bfhc01-source.zip`):**
   - Contains the complete source snapshot under `engines/`, frozen runtime weights under `weights/`, and build scripts under `build_scripts/` without precompiled PE/ELF binaries.

## Runtime Binary & Weight Lookup Contract

- **Binary Resolution Order:**
  1. Explicit CLI flag (`--engine-bin` / `--nms-helper`) or environment variable (`KITE3_ENGINE_BIN` / `KITE3_NMS_HELPER`).
  2. `<install_root>/bin/<platform>/<binary_name>` (default layout in extracted Windows ZIP and Linux `.tar.gz` archives).
  3. `KITE3_BIN_ROOT` (if set for release candidate validation) or `<install_root>/engines/<crate>/target/release/<binary_name>` (when built from source via `build_scripts/`).
- **Frozen Weights Resolution:**
  - The launcher sets the child engine process working directory to `<install_root>/weights` (which contains `src/calibrated_weights.json` and `src/track2/calibrated_weights.json`) and resolves all user input/output paths to absolute paths before process launch.

## External GNINA `v1.3.3` Reference Asset (Not Redistributed)

The `C1+CNN` and `A+CNN` modes invoke an external installation of **GNINA `v1.3.3`** (`--score_only` with built-in `default_ensemble`) on the full Stage-1 pre-NMS union pool (`U_union`), followed by `bfhc01_rust_nms_helper select-b3`. Because the upstream GNINA binary is a ~2.06 GB third-party asset, it is **not redistributed** inside KITE3 archives:

- **Official Release:** `https://github.com/gnina/gnina/releases/tag/v1.3.3`
- **Asset Name:** `gnina.cuda12.8.static`
- **Direct Download URL:** `https://github.com/gnina/gnina/releases/download/v1.3.3/gnina.cuda12.8.static`
- **Exact Size:** `2,056,131,000` bytes
- **Official SHA-256:** `3340c1f49cd3c7c84d8699182a1c6af13c7fa2a22448d1204640446106f72172`
- **CUDA 12.8 / cuDNN 9 Runtime Requirement:** Despite `.static` in `gnina.cuda12.8.static`, it dynamically requires CUDA 12.8 / cuDNN 9 shared libraries (`libcudnn.so.9` must be resolvable via `LD_LIBRARY_PATH` or `--gnina-env-json` / `KITE3_GNINA_ENV_JSON` / sibling `env.json`).

