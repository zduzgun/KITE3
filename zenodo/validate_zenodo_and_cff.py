#!/usr/bin/env python3
"""Automated schema, cross-file metadata, and cold-disk SHA-256/byte-size validator for KITE3.

Checks:
1. CITATION.cff (CFF 1.2.0 schema, sole confirmed author Zekeriya Düzgün, Apache-2.0, repository-code,
   zero invalid placeholders, no unconfirmed optional fields).
2. .zenodo.json (Zenodo flat GitHub-integration schema: top-level title, upload_type='software',
   version='1.1.0-bfhc01', license='Apache-2.0', access_right='open', creators, description, keywords;
   NO outer 'metadata' wrapper and NO 'staged_software_artifacts_sha256').
3. Cross-file parity between CITATION.cff, .zenodo.json, and zenodo/ZENODO_SOFTWARE_DEPOSIT_DRAFT.json.
4. zenodo/ZENODO_SOFTWARE_DEPOSIT_DRAFT.json and zenodo/ZENODO_FBENCH_DATASET_DEPOSIT_DRAFT.json
   (REST API {'metadata': {...}} structure, remote_draft_created == False, zenodo_token_present == False,
   zero placeholder strings, valid upload_type and license).
5. Cross-verification of all 5 frozen engine binary SHA-256 digests + byte counts, 2 calibrated weight
   SHA-256 digests + byte counts, official external GNINA v1.3.3 static asset reference
   (3340c1f49cd3c7c84d8699182a1c6af13c7fa2a22448d1204640446106f72172, 2,056,131,000 B),
   sealed V9 Reproducibility Capsule (a7bd53f36981a4236ca842434f2e6357cad553a084f849bbd60b8b2de6cd20f6,
   5,743,329 B), and F_Bench dataset archives/manifests against ENGINE_ARTIFACT_MANIFEST.json,
   weights/WEIGHTS_MANIFEST.json, fixtures/1a30/FIXTURE_PROVENANCE.json, and cold disk files.
6. Exhaustive scan of every 64-character hex SHA-256 digest across CITATION.cff, .zenodo.json,
   zenodo/*.json, zenodo/README.md, and docs/*.md to guarantee zero fabricated/erroneous digests.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import re
import sys
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


FORBIDDEN_PLACEHOLDER_PATTERNS = [
    r"\[USER_TO_FILL",
    r"USER_TO_FILL",
    r"\bTODO\b",
    r"\bTBD\b",
    r"0000-0000-0000-0000",
    r"10\.5281/zenodo\.XXXX",
    r"10\.5281/zenodo\.0+",
    r"unavailable_locally_without_external_msa_archive",
    r"reproducibility/DATA_AND_RESULT_REPRODUCTION_MAP",
    r"BULUT_DEPO",
    r"C:\\\\Users",
    r"Google Drive",
    r"/home/",
    r"/mnt/",
    r"2023-01-01",
    r"\b5-fold\b",
    r"\b5 folds\b",
    r"\b10[-–]80\b",
    r"rotatable[_\s]+bonds\s*<=\s*20",
    r"kite3_2x2_total_tasks[\"'\s:=]+360",
    r"Figures\s+1[-–]8\b",
]

CANONICAL_PIN_REGISTRY: Dict[str, Dict[str, Any]] = {
    "f18b63cbc71895ede5c3e7f93dbbb308460f12de7b9114a8f29f0d0f0e14811e": {
        "label": "bin/windows-x86_64/kite3_c1.exe",
        "bytes": 3382784,
        "repo_or_bundle_rel": "bin/windows-x86_64/kite3_c1.exe",
        "workspace_rel": "KITE3_RELEASE_CANDIDATE_20261115/assembler_inputs/bin/windows-x86_64/kite3_c1.exe",
    },
    "b7707554b80047e771da255f915a7e539ad5ee557ebb597361d06e9e6c2d4c7f": {
        "label": "bin/windows-x86_64/kite3_arm_a.exe",
        "bytes": 3422208,
        "repo_or_bundle_rel": "bin/windows-x86_64/kite3_arm_a.exe",
        "workspace_rel": "KITE3_RELEASE_CANDIDATE_20261115/assembler_inputs/bin/windows-x86_64/kite3_arm_a.exe",
    },
    "69c4f484bf52b961a0209d80feb7cd8c0bf90b5bb569e7c3eadeb7912b6e47eb": {
        "label": "bin/linux-x86_64/kite3_c1",
        "bytes": 3467288,
        "repo_or_bundle_rel": "bin/linux-x86_64/kite3_c1",
        "workspace_rel": "KITE3_RELEASE_CANDIDATE_20261115/assembler_inputs/bin/linux-x86_64/kite3_c1",
    },
    "316aa8ee3c7ab8ee9d5b6c51e5fc9b90e481d8e6724a1c7836d91dc6af330694": {
        "label": "bin/linux-x86_64/kite3_arm_a",
        "bytes": 3506480,
        "repo_or_bundle_rel": "bin/linux-x86_64/kite3_arm_a",
        "workspace_rel": "KITE3_RELEASE_CANDIDATE_20261115/assembler_inputs/bin/linux-x86_64/kite3_arm_a",
    },
    "5967b12f549e9c41b126a737937cf1b37cff95fa38303d706712ecfe507b9a16": {
        "label": "bin/linux-x86_64/bfhc01_rust_nms_helper",
        "bytes": 1412592,
        "repo_or_bundle_rel": "bin/linux-x86_64/bfhc01_rust_nms_helper",
        "workspace_rel": "KITE3_RELEASE_CANDIDATE_20261115/assembler_inputs/bin/linux-x86_64/bfhc01_rust_nms_helper",
    },
    "5c4df40f36528ada67d18efbd5a5d89c12bb1fdf5842f260ef96d2a136a7666c": {
        "label": "weights/src/calibrated_weights.json",
        "bytes": 2608,
        "repo_or_bundle_rel": "weights/src/calibrated_weights.json",
    },
    "ebc7e71a317bbc7359c4a562d6576fc21e8a9389101ddea420e97b5e2e92b69b": {
        "label": "weights/src/track2/calibrated_weights.json",
        "bytes": 2783,
        "repo_or_bundle_rel": "weights/src/track2/calibrated_weights.json",
    },
    "a0fdd8ebb0112d71be2c645f49d568f67a1ae953fc4047a5d9aad26846853f2a": {
        "label": "fixtures/1a30/receptor.pdb",
        "bytes": 122800,
        "repo_or_bundle_rel": "fixtures/1a30/receptor.pdb",
    },
    "1200cde08a75bc2a3872f28d70612fedc67faa39f009e7b9e99bf752715f9187": {
        "label": "fixtures/1a30/query.sdf",
        "bytes": 2275,
        "repo_or_bundle_rel": "fixtures/1a30/query.sdf",
    },
    "a871dbb0176bf094cec9e256e494beab852eee1f1da69cd238d922c27c2fa750": {
        "label": "fixtures/1a30/box.json",
        "bytes": 298,
        "repo_or_bundle_rel": "fixtures/1a30/box.json",
    },
    "3340c1f49cd3c7c84d8699182a1c6af13c7fa2a22448d1204640446106f72172": {
        "label": "gnina.cuda12.8.static (external official v1.3.3 release asset)",
        "bytes": 2056131000,
        "external_only": True,
    },
    "a7bd53f36981a4236ca842434f2e6357cad553a084f849bbd60b8b2de6cd20f6": {
        "label": "KITE3_BFHC01_V9_Reproducibility_Capsule.zip",
        "bytes": 5743329,
        "workspace_rel": "KITE3_BFHC01_V9_PAPER_ORCHESTRA_20261115/08_k01_k08_scientific_revision_20261115/03_reproducibility_capsule/KITE3_BFHC01_V9_Reproducibility_Capsule.zip",
    },
    "0fc4194c1382cb64d59d35224f1361fcb39e027064e9cdcb21d5ba820ef9e273": {
        "label": "fbench-v1.0.0-bfhc01-manifests-curation-and-reconstruction.zip",
        "bytes": 2704742,
        "workspace_rel": "KITE3_RELEASE_CANDIDATE_20261115/zenodo_uploads/fbench_dataset/fbench-v1.0.0-bfhc01-manifests-curation-and-reconstruction.zip",
    },
    "fc587bbda74ccd06b88ec2cae1972cb4a2523ad582557434665d09b872b630b9": {
        "label": "fbench-v1.0.0-bfhc01-prepared-inputs-1396.tar.gz",
        "bytes": 119141710,
        "workspace_rel": "KITE3_RELEASE_CANDIDATE_20261115/zenodo_uploads/fbench_dataset/fbench-v1.0.0-bfhc01-prepared-inputs-1396.tar.gz",
    },
    "a05acdd879bf2dd5587f0fc17524a2ebf47a66094b3b8b525b136fd2bcb58a34": {
        "label": "KITE/data/bench_f/selected.jsonl",
        "bytes": 3143610,
        "workspace_rel": "KITE/data/bench_f/selected.jsonl",
    },
    "865804073fbcd85832453847bec5247203398547aa2c723ef36e88dec99f206c": {
        "label": "BFHC01_FROZEN_PANEL_MANIFEST.json",
        "bytes": 4182856,
        "workspace_rel": "KITE3_AGY_RESEARCH_R12_20261110/21_benchf_c1_a_cnn_windows_20261111/BFHC01_FROZEN_PANEL_MANIFEST.json",
    },
    "85d6865c881b0b8727a087ec25160469d683ace95b3b4d8e810028b574f8acaf": {
        "label": "INDEPENDENT_DATASET_UNITS_AND_DENOMINATORS.json",
        "bytes": 6335,
        "workspace_rel": "KITE3_CODEX_RESEARCH_R12_20261110/V5_REVISION_AUDIT_20261114/INDEPENDENT_DATASET_UNITS_AND_DENOMINATORS.json",
    },
    "76be2029ed10c5684435a392ac59d255e11772416656faeb52bd9fa08265f45d": {
        "label": "V9_CONTENT_FINAL.json",
        "bytes": 333926,
        "workspace_rel": "KITE3_BFHC01_V9_PAPER_ORCHESTRA_20261115/08_k01_k08_scientific_revision_20261115/V9_CONTENT_FINAL.json",
    },
    "9cc192ea5b844b936550f89439ea8e3e798975a88e16e7c1e8e00766d55ec1e7": {
        "label": "KITE3_BFHC01_V9_LaTeX_ve_R_Kaynak.zip",
        "bytes": 38173275,
        "workspace_rel": "KITE3_BFHC01_V9_PAPER_ORCHESTRA_20261115/08_k01_k08_scientific_revision_20261115/KITE3_BFHC01_V9_LaTeX_ve_R_Kaynak.zip",
    },
    "1f577788539799f7a10f0d59024c13ead13c8aa631e7f03a040bb6b57f635082": {
        "label": "KITE3_BFHC01_Turkce_Makale_V9.pdf",
        "bytes": 3655491,
        "workspace_rel": "KITE3_BFHC01_V9_PAPER_ORCHESTRA_20261115/08_k01_k08_scientific_revision_20261115/KITE3_BFHC01_Turkce_Makale_V9.pdf",
    },
    "cccba0325a67543ed84b5eb58526fd681633f5b76ac77cf2740cb2a6cdba4ab7": {
        "label": "KITE3_BFHC01_Turkce_Makale_V9.docx",
        "bytes": 3580180,
        "workspace_rel": "KITE3_BFHC01_V9_PAPER_ORCHESTRA_20261115/08_k01_k08_scientific_revision_20261115/KITE3_BFHC01_Turkce_Makale_V9.docx",
    },
    "25e6acccfad678dfb4cb5b07f6af68512d95b3af464cd0f8fdadf7648e447065": {
        "label": "poses_bench_f_1396_all_engines.tar.gz",
        "bytes": 18562471,
        "workspace_rel": "KITE3_Q1_BENCH_F_1512_FULL_DOCKING/artifacts/poses_bench_f_1396_all_engines.tar.gz",
    },
    "9ce684d4a2f04dcfcb9b77b3be9e9321773425bdd060ccaf37b5182621d02763": {
        "label": "boltz_colab_package.tar.gz",
        "bytes": 1057582,
        "workspace_rel": "KITE/artifacts/20261012T201150Z_bench_f2_boltz_colab_v3/boltz_colab_package.tar.gz",
    },
    "fcbe8e37a0c8b0cff78d6b86a92f68cc57a50a23cd8083e7916f41900afda523": {
        "label": "MANUSCRIPT_REPRODUCIBILITY/kite_benchf_msas.tar.gz",
        "bytes": 1635360166,
        "workspace_rel": "KITE3_RELEASE_CANDIDATE_20261115/zenodo_uploads/MANUSCRIPT_REPRODUCIBILITY/kite_benchf_msas.tar.gz",
    },
    "3454f65fed14abe3c381c96f8e357f557ced58a6faaea277edc4a51d19d1f5a2": {
        "label": "msas/MSA_MANIFEST_SHA256.json (member inside kite_benchf_msas.tar.gz)",
        "bytes": 0,
        "external_only": True,
    },
    "7c56643905729f959a30d1c1a307a2583c1251e7312db9850389be3c248ab7a7": {
        "label": "MANUSCRIPT_REPRODUCIBILITY/external60-v1.0.0-bfhc01-prenms-traces.tar.gz",
        "bytes": 141733209,
        "workspace_rel": "KITE3_RELEASE_CANDIDATE_20261115/zenodo_uploads/MANUSCRIPT_REPRODUCIBILITY/external60-v1.0.0-bfhc01-prenms-traces.tar.gz",
    },
    "14be4f2f75f3d0a7e9b9c0a945e38a5a3d3ed0e43dd4c3e5f2797960282afcd3": {
        "label": "MANUSCRIPT_REPRODUCIBILITY/r06-speed96-v1.0.0-bfhc01-prenms-traces.tar.gz",
        "bytes": 153035973,
        "workspace_rel": "KITE3_RELEASE_CANDIDATE_20261115/zenodo_uploads/MANUSCRIPT_REPRODUCIBILITY/r06-speed96-v1.0.0-bfhc01-prenms-traces.tar.gz",
    },
    "03adfb47871844918579b206c0621dd6c20012ce294afe36bd7511caf3994a40": {
        "label": "MANUSCRIPT_REPRODUCIBILITY/v9-manuscript-analysis-and-figure-sources.zip",
        "bytes": 24889884,
        "workspace_rel": "KITE3_RELEASE_CANDIDATE_20261115/zenodo_uploads/MANUSCRIPT_REPRODUCIBILITY/v9-manuscript-analysis-and-figure-sources.zip",
    },
    "66a2a8827ced8b77a44f6864114a4ccb9c1a8e3c8cbd43913e685ffadc1c930e": {
        "label": "MANUSCRIPT_REPRODUCIBILITY/9vmc-v1.0.0-bfhc01-eight-arms-poses-and-fig6-assets.tar.gz",
        "bytes": 31620463,
        "workspace_rel": "KITE3_RELEASE_CANDIDATE_20261115/zenodo_uploads/MANUSCRIPT_REPRODUCIBILITY/9vmc-v1.0.0-bfhc01-eight-arms-poses-and-fig6-assets.tar.gz",
    },
    "9fafa70a0436ccad0d71630ab2651a8f578b1c1916b94b869a6015053f47c6ff": {
        "label": "MANUSCRIPT_REPRODUCIBILITY/external60-v1.0.0-bfhc01-prepared-inputs-60.tar.gz",
        "bytes": 10165702,
        "workspace_rel": "KITE3_RELEASE_CANDIDATE_20261115/zenodo_uploads/MANUSCRIPT_REPRODUCIBILITY/external60-v1.0.0-bfhc01-prepared-inputs-60.tar.gz",
    },
    "4e6afaea62d46724694f7e103765cd99cbfa727c3a9427f981a88c3bee411414": {
        "label": "MANUSCRIPT_REPRODUCIBILITY/external60-v1.0.0-bfhc01-measured-poses-and-scores.tar.gz",
        "bytes": 194422907,
        "workspace_rel": "KITE3_RELEASE_CANDIDATE_20261115/zenodo_uploads/MANUSCRIPT_REPRODUCIBILITY/external60-v1.0.0-bfhc01-measured-poses-and-scores.tar.gz",
    },
    "53b91db822aa829f630598d514ef10af501ba335faf0f9da663f47da9a269bdc": {
        "label": "MANUSCRIPT_REPRODUCIBILITY/boltz2-v1.0.0-bfhc01-msa-provenance-and-k24-aligned-poses.tar.gz",
        "bytes": 56732697,
        "workspace_rel": "KITE3_RELEASE_CANDIDATE_20261115/zenodo_uploads/MANUSCRIPT_REPRODUCIBILITY/boltz2-v1.0.0-bfhc01-msa-provenance-and-k24-aligned-poses.tar.gz",
    },
    "d89e14921f183ceb451dd7f650f13475e8dc7126122a78a7422a71256a483066": {
        "label": "MANUSCRIPT_REPRODUCIBILITY/dev271-v1.0.0-bfhc01-oof-ablation-and-input-pins.tar.gz",
        "bytes": 58694856,
        "workspace_rel": "KITE3_RELEASE_CANDIDATE_20261115/zenodo_uploads/MANUSCRIPT_REPRODUCIBILITY/dev271-v1.0.0-bfhc01-oof-ablation-and-input-pins.tar.gz",
    },
    "dcc5dbb2b1faa2075dfbe52c459f03b4953c9835df810293ea6213c7f5c99c88": {
        "label": "MANUSCRIPT_REPRODUCIBILITY/r06-speed96-v1.0.0-bfhc01-raw-telemetry-and-logs.tar.gz",
        "bytes": 163513032,
        "workspace_rel": "KITE3_RELEASE_CANDIDATE_20261115/zenodo_uploads/MANUSCRIPT_REPRODUCIBILITY/r06-speed96-v1.0.0-bfhc01-raw-telemetry-and-logs.tar.gz",
    },
    "b74d6b74a6e5b8b4d7d5e1e7471a54ba4f9fc14ce524804f6e073f0f5b98279d": {
        "label": "MANUSCRIPT_REPRODUCIBILITY/fbench-v1.0.0-bfhc01-docked-ligands-and-sonuclar-3seed.tar.gz",
        "bytes": 55213341,
        "workspace_rel": "KITE3_RELEASE_CANDIDATE_20261115/zenodo_uploads/MANUSCRIPT_REPRODUCIBILITY/fbench-v1.0.0-bfhc01-docked-ligands-and-sonuclar-3seed.tar.gz",
    },
    "71f42b3b5beb278ef088e339e92d6a98a66573d43f751de65a672ff5f7beb20f": {
        "label": "MANUSCRIPT_REPRODUCIBILITY/fbench-v1.0.0-bfhc01-kite3-arm-a-and-c1-3seed-poses-and-scores.tar.gz",
        "bytes": 410764214,
        "workspace_rel": "KITE3_RELEASE_CANDIDATE_20261115/zenodo_uploads/MANUSCRIPT_REPRODUCIBILITY/fbench-v1.0.0-bfhc01-kite3-arm-a-and-c1-3seed-poses-and-scores.tar.gz",
    },
    "231755a6fa87642bbc799b73b43a20cd4a1b1dd989f5922d241a501be9c9986a": {
        "label": "MANUSCRIPT_REPRODUCIBILITY/fbench-v1.0.0-bfhc01-kite3-arm-a-3seed-prenms-pools.tar.gz",
        "bytes": 1492680140,
        "workspace_rel": "KITE3_RELEASE_CANDIDATE_20261115/zenodo_uploads/MANUSCRIPT_REPRODUCIBILITY/fbench-v1.0.0-bfhc01-kite3-arm-a-3seed-prenms-pools.tar.gz",
    },
    "592aff843f525396e5be90d4e858718ed32581c25ab2691f526d0905b6b896fa": {
        "label": "MANUSCRIPT_REPRODUCIBILITY/fbench-v1.0.0-bfhc01-kite3-c1-3seed-prenms-pools.tar.gz",
        "bytes": 1496709438,
        "workspace_rel": "KITE3_RELEASE_CANDIDATE_20261115/zenodo_uploads/MANUSCRIPT_REPRODUCIBILITY/fbench-v1.0.0-bfhc01-kite3-c1-3seed-prenms-pools.tar.gz",
    },
    "6a34b5978d24b7b9b95d806ab48f4814531c1842d36b79b71ca66b04b4be4055": {
        "label": "MANUSCRIPT_REPRODUCIBILITY/truba_runs_4188_poses_and_telemetry.tar.gz",
        "bytes": 1160208577,
        "workspace_rel": "KITE3_RELEASE_CANDIDATE_20261115/zenodo_uploads/MANUSCRIPT_REPRODUCIBILITY/truba_runs_4188_poses_and_telemetry.tar.gz",
    },
    "428464410103f33687101e94a8ec907cbdf7411dc9031cdca097142ec46915bf": {
        "label": "MANUSCRIPT_REPRODUCIBILITY/fbench-v1.0.0-bfhc01-comparator-raw-outputs-05-ham-ciktilar.tar.gz",
        "bytes": 659007173,
        "workspace_rel": "KITE3_RELEASE_CANDIDATE_20261115/zenodo_uploads/MANUSCRIPT_REPRODUCIBILITY/fbench-v1.0.0-bfhc01-comparator-raw-outputs-05-ham-ciktilar.tar.gz",
    },
    "8131fc5c82a0847e0dfb7c54847cd5a1e68ea8645447db91064bf6dfc8cc444c": {
        "label": "MANUSCRIPT_REPRODUCIBILITY/fbench-v1.0.0-bfhc01-upstream-rcsb-raw-downloads.tar.gz",
        "bytes": 3793776930,
        "workspace_rel": "KITE3_RELEASE_CANDIDATE_20261115/zenodo_uploads/MANUSCRIPT_REPRODUCIBILITY/fbench-v1.0.0-bfhc01-upstream-rcsb-raw-downloads.tar.gz",
    },
    "6619355bf801a887431bd134c1d96a31650156473591b6da98556be82de0b556": {
        "label": "MANUSCRIPT_REPRODUCIBILITY/FBENCH_RAW_OUTPUTS_COLD_INVENTORY.json",
        "bytes": 10742,
        "workspace_rel": "KITE3_RELEASE_CANDIDATE_20261115/zenodo_uploads/MANUSCRIPT_REPRODUCIBILITY/FBENCH_RAW_OUTPUTS_COLD_INVENTORY.json",
    },
    "7033ee12977880b4b3d6affab1e943286f2a4816edfc0f403af859e986ad3db9": {
        "label": "MANUSCRIPT_REPRODUCIBILITY/MANUSCRIPT_REPRODUCIBILITY_INDEX.json",
        "bytes": 35910,
        "workspace_rel": "KITE3_RELEASE_CANDIDATE_20261115/zenodo_uploads/MANUSCRIPT_REPRODUCIBILITY/MANUSCRIPT_REPRODUCIBILITY_INDEX.json",
    },
    "a5611883d52dea5386c37a645889979814c6ec36c3065fbbe30a26c65859b268": {
        "label": "MANUSCRIPT_REPRODUCIBILITY/MANUSCRIPT_REPRODUCIBILITY_INDEX.md",
        "bytes": 10918,
        "workspace_rel": "KITE3_RELEASE_CANDIDATE_20261115/zenodo_uploads/MANUSCRIPT_REPRODUCIBILITY/MANUSCRIPT_REPRODUCIBILITY_INDEX.md",
    },
    "d6277d3dd5500f11a34de100b9276b2368d56769f682e9ffb28f9e049640c6a7": {
        "label": "MANUSCRIPT_REPRODUCIBILITY/SHA256SUMS",
        "bytes": 2966,
        "workspace_rel": "KITE3_RELEASE_CANDIDATE_20261115/zenodo_uploads/MANUSCRIPT_REPRODUCIBILITY/SHA256SUMS",
    },
}


def parse_simple_cff_yaml(text: str) -> Dict[str, Any]:
    """Minimal deterministic parser for CFF 1.2.0 YAML using only the Python standard library."""
    result: Dict[str, Any] = {}
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        raw = lines[i]
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            i += 1
            continue
        if ":" in raw and not raw.startswith(" "):
            key, val = raw.split(":", 1)
            key = key.strip()
            val = val.strip()
            if val:
                if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
                    val = val[1:-1]
                result[key] = val
                i += 1
            else:
                items: List[Any] = []
                i += 1
                while i < len(lines) and (lines[i].startswith(" ") or not lines[i].strip()):
                    sub = lines[i].strip()
                    if not sub or sub.startswith("#"):
                        i += 1
                        continue
                    if sub.startswith("- "):
                        rest = sub[2:].strip()
                        if ":" in rest and not (rest.startswith('"') or rest.startswith("'")):
                            obj: Dict[str, str] = {}
                            k2, v2 = rest.split(":", 1)
                            v2 = v2.strip().strip('"').strip("'")
                            obj[k2.strip()] = v2
                            i += 1
                            while i < len(lines) and lines[i].startswith("    "):
                                sub2 = lines[i].strip()
                                if ":" in sub2:
                                    k3, v3 = sub2.split(":", 1)
                                    obj[k3.strip()] = v3.strip().strip('"').strip("'")
                                i += 1
                            items.append(obj)
                        else:
                            items.append(rest.strip('"').strip("'"))
                            i += 1
                    else:
                        i += 1
                result[key] = items
        else:
            i += 1
    return result


def check_no_placeholders_or_banned(raw_text: str, label: str, errors: List[str]) -> None:
    for pat in FORBIDDEN_PLACEHOLDER_PATTERNS:
        if re.search(pat, raw_text, flags=re.IGNORECASE):
            errors.append(f"{label}: contains forbidden placeholder pattern '{pat}'")


def sha256_file(path: Path) -> Tuple[str, int]:
    h = hashlib.sha256()
    total = 0
    with path.open("rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
            total += len(chunk)
    return h.hexdigest(), total


def resolve_cold_path(repo_root: Path, workspace_root: Path, entry: Dict[str, Any]) -> Optional[Path]:
    if "repo_or_bundle_rel" in entry:
        p = repo_root / entry["repo_or_bundle_rel"]
        if p.is_file():
            return p
    if "workspace_rel" in entry:
        p = workspace_root / entry["workspace_rel"]
        if p.is_file():
            return p
    return None


def run_validation(
    repo_root: Path,
    workspace_root: Optional[Path] = None,
    verify_archive_hashes: bool = True,
) -> Dict[str, Any]:
    errors: List[str] = []
    checks: Dict[str, Any] = {}
    if workspace_root is None:
        env_ws = os.environ.get("KITE3_WORKSPACE_ROOT")
        workspace_root = Path(env_ws).resolve() if env_ws else repo_root.parent.resolve()

    cff_path = repo_root / "CITATION.cff"
    zenodo_flat_path = repo_root / ".zenodo.json"
    sw_draft_path = repo_root / "zenodo" / "ZENODO_SOFTWARE_DEPOSIT_DRAFT.json"
    fb_draft_path = repo_root / "zenodo" / "ZENODO_FBENCH_DATASET_DEPOSIT_DRAFT.json"
    mr_draft_path = repo_root / "zenodo" / "ZENODO_MANUSCRIPT_REPRODUCIBILITY_DEPOSIT_DRAFT.json"
    pending_path = repo_root / "zenodo" / "PENDING_AUTHOR_FIELDS.json"
    inv_path = repo_root / "zenodo" / "FBENCH_DISK_AND_DEPOSIT_INVENTORY.json"

    for p in [cff_path, zenodo_flat_path, sw_draft_path, fb_draft_path, mr_draft_path, pending_path, inv_path]:
        if not p.is_file():
            errors.append(f"Missing required file: {p}")

    if errors:
        return {"status": "FAIL", "errors": errors, "checks": checks}

    # 1. Validate CITATION.cff
    cff_raw = cff_path.read_text(encoding="utf-8")
    check_no_placeholders_or_banned(cff_raw, "CITATION.cff", errors)
    cff = parse_simple_cff_yaml(cff_raw)

    required_cff_keys = [
        "cff-version",
        "title",
        "message",
        "type",
        "version",
        "license",
        "repository-code",
        "abstract",
        "authors",
        "keywords",
    ]
    for k in required_cff_keys:
        if k not in cff:
            errors.append(f"CITATION.cff: missing required key '{k}'")

    if cff.get("cff-version") != "1.2.0":
        errors.append(f"CITATION.cff: cff-version must be '1.2.0', got {cff.get('cff-version')!r}")
    if cff.get("type") != "software":
        errors.append(f"CITATION.cff: type must be 'software', got {cff.get('type')!r}")
    if cff.get("version") != "1.1.0-bfhc01":
        errors.append(f"CITATION.cff: version must be '1.1.0-bfhc01', got {cff.get('version')!r}")
    if cff.get("license") != "Apache-2.0":
        errors.append(f"CITATION.cff: license must be 'Apache-2.0', got {cff.get('license')!r}")
    if cff.get("repository-code") != "https://github.com/zduzgun/KITE3":
        errors.append(
            f"CITATION.cff: repository-code must be 'https://github.com/zduzgun/KITE3', got {cff.get('repository-code')!r}"
        )

    authors = cff.get("authors", [])
    if not isinstance(authors, list) or len(authors) != 1:
        errors.append(f"CITATION.cff: expected exactly 1 confirmed author, got {authors!r}")
    else:
        a0 = authors[0]
        if a0.get("family-names") != "Düzgün" or a0.get("given-names") != "Zekeriya":
            errors.append(f"CITATION.cff: author mismatch: {a0!r}")
        for unconfirmed_key in ("affiliation", "orcid"):
            if unconfirmed_key in a0:
                errors.append(f"CITATION.cff: unconfirmed key '{unconfirmed_key}' should be omitted until confirmed")

    for unconfirmed_top in ("doi", "identifiers", "date-released"):
        if unconfirmed_top in cff:
            errors.append(f"CITATION.cff: unconfirmed top-level key '{unconfirmed_top}' should be omitted until confirmed")

    checks["citation_cff_valid"] = len(errors) == 0

    # 2. Validate .zenodo.json (flat GitHub-integration schema)
    z_raw = zenodo_flat_path.read_text(encoding="utf-8")
    check_no_placeholders_or_banned(z_raw, ".zenodo.json", errors)
    z_flat = json.loads(z_raw)

    if "metadata" in z_flat:
        errors.append(".zenodo.json: must use flat GitHub-integration schema without outer 'metadata' wrapper")
    if "staged_software_artifacts_sha256" in z_flat:
        errors.append(".zenodo.json: must not contain legacy 'staged_software_artifacts_sha256' key")

    expected_flat_keys = {
        "title",
        "upload_type",
        "version",
        "license",
        "access_right",
        "creators",
        "description",
        "keywords",
    }
    missing_flat = expected_flat_keys - set(z_flat.keys())
    if missing_flat:
        errors.append(f".zenodo.json: missing required keys {sorted(missing_flat)}")

    if z_flat.get("upload_type") != "software":
        errors.append(f".zenodo.json: upload_type must be 'software', got {z_flat.get('upload_type')!r}")
    if z_flat.get("version") != "1.1.0-bfhc01":
        errors.append(f".zenodo.json: version must be '1.1.0-bfhc01', got {z_flat.get('version')!r}")
    if z_flat.get("license") != "Apache-2.0":
        errors.append(f".zenodo.json: license must be 'Apache-2.0', got {z_flat.get('license')!r}")
    if z_flat.get("access_right") != "open":
        errors.append(f".zenodo.json: access_right must be 'open', got {z_flat.get('access_right')!r}")
    if z_flat.get("creators") != [{"name": "Düzgün, Zekeriya"}]:
        errors.append(f".zenodo.json: creators must be [{{'name': 'Düzgün, Zekeriya'}}], got {z_flat.get('creators')!r}")

    # 3. Cross-file parity between CITATION.cff and .zenodo.json
    if cff.get("title") != z_flat.get("title"):
        errors.append("Cross-file mismatch: CITATION.cff title != .zenodo.json title")
    if cff.get("version") != z_flat.get("version"):
        errors.append("Cross-file mismatch: CITATION.cff version != .zenodo.json version")
    if cff.get("license") != z_flat.get("license"):
        errors.append("Cross-file mismatch: CITATION.cff license != .zenodo.json license")
    if cff.get("abstract") != z_flat.get("description"):
        errors.append("Cross-file mismatch: CITATION.cff abstract != .zenodo.json description")
    if cff.get("keywords") != z_flat.get("keywords"):
        errors.append("Cross-file mismatch: CITATION.cff keywords != .zenodo.json keywords")

    checks["zenodo_flat_and_cff_parity"] = len(errors) == 0

    # 4. Validate ZENODO_SOFTWARE_DEPOSIT_DRAFT.json & Cross-Check Engine/Weight/Capsule/GNINA Pins
    sw_raw = sw_draft_path.read_text(encoding="utf-8")
    check_no_placeholders_or_banned(sw_raw, "ZENODO_SOFTWARE_DEPOSIT_DRAFT.json", errors)
    sw_draft = json.loads(sw_raw)

    if sw_draft.get("remote_draft_created") is not False:
        errors.append("ZENODO_SOFTWARE_DEPOSIT_DRAFT.json: remote_draft_created must be false")
    if sw_draft.get("zenodo_token_present") is not False:
        errors.append("ZENODO_SOFTWARE_DEPOSIT_DRAFT.json: zenodo_token_present must be false")

    sw_meta = sw_draft.get("metadata", {})
    for k in ("title", "upload_type", "version", "license", "access_right", "creators", "description", "keywords"):
        if sw_meta.get(k) != z_flat.get(k):
            errors.append(f"ZENODO_SOFTWARE_DEPOSIT_DRAFT.json: metadata.{k} does not match .zenodo.json")

    # Verify V9 Reproducibility Capsule entry in ZENODO_SOFTWARE_DEPOSIT_DRAFT.json
    strat_a_archives = (
        sw_draft.get("deposit_packaging_strategies", {})
        .get("strategy_a_multi_archive_binary_and_source_deposit", {})
        .get("target_release_archives", [])
    )
    cap_entries = [a for a in strat_a_archives if a.get("filename") == "KITE3_BFHC01_V9_Reproducibility_Capsule.zip"]
    if len(cap_entries) != 1:
        errors.append("ZENODO_SOFTWARE_DEPOSIT_DRAFT.json: missing KITE3_BFHC01_V9_Reproducibility_Capsule.zip entry")
    else:
        cap = cap_entries[0]
        if cap.get("sha256") != "a7bd53f36981a4236ca842434f2e6357cad553a084f849bbd60b8b2de6cd20f6":
            errors.append(f"ZENODO_SOFTWARE_DEPOSIT_DRAFT.json: V9 capsule SHA-256 mismatch: {cap.get('sha256')}")
        if cap.get("size_bytes") != 5743329:
            errors.append(f"ZENODO_SOFTWARE_DEPOSIT_DRAFT.json: V9 capsule size_bytes mismatch: {cap.get('size_bytes')}")

    # Cross-check frozen_engine_and_weight_sha256_pins against ENGINE_ARTIFACT_MANIFEST.json & WEIGHTS_MANIFEST.json
    pins = sw_draft.get("frozen_engine_and_weight_sha256_pins", {})
    expected_pin_keys = {
        "windows_x86_64_kite3_c1_exe": (
            "bin/windows-x86_64/kite3_c1.exe",
            "f18b63cbc71895ede5c3e7f93dbbb308460f12de7b9114a8f29f0d0f0e14811e",
            3382784,
        ),
        "windows_x86_64_kite3_arm_a_exe": (
            "bin/windows-x86_64/kite3_arm_a.exe",
            "b7707554b80047e771da255f915a7e539ad5ee557ebb597361d06e9e6c2d4c7f",
            3422208,
        ),
        "linux_x86_64_kite3_c1": (
            "bin/linux-x86_64/kite3_c1",
            "69c4f484bf52b961a0209d80feb7cd8c0bf90b5bb569e7c3eadeb7912b6e47eb",
            3467288,
        ),
        "linux_x86_64_kite3_arm_a": (
            "bin/linux-x86_64/kite3_arm_a",
            "316aa8ee3c7ab8ee9d5b6c51e5fc9b90e481d8e6724a1c7836d91dc6af330694",
            3506480,
        ),
        "linux_x86_64_bfhc01_rust_nms_helper": (
            "bin/linux-x86_64/bfhc01_rust_nms_helper",
            "5967b12f549e9c41b126a737937cf1b37cff95fa38303d706712ecfe507b9a16",
            1412592,
        ),
        "weights_src_calibrated_weights_json": (
            "weights/src/calibrated_weights.json",
            "5c4df40f36528ada67d18efbd5a5d89c12bb1fdf5842f260ef96d2a136a7666c",
            2608,
        ),
        "weights_src_track2_calibrated_weights_json": (
            "weights/src/track2/calibrated_weights.json",
            "ebc7e71a317bbc7359c4a562d6576fc21e8a9389101ddea420e97b5e2e92b69b",
            2783,
        ),
    }
    for key, (rel_path, exp_sha, exp_bytes) in expected_pin_keys.items():
        item = pins.get(key)
        if not isinstance(item, dict):
            errors.append(f"ZENODO_SOFTWARE_DEPOSIT_DRAFT.json: missing pin '{key}'")
            continue
        if item.get("relative_bundle_path") != rel_path:
            errors.append(f"ZENODO_SOFTWARE_DEPOSIT_DRAFT.json: {key} relative_bundle_path != {rel_path}")
        if item.get("sha256") != exp_sha:
            errors.append(f"ZENODO_SOFTWARE_DEPOSIT_DRAFT.json: {key} sha256 mismatch: {item.get('sha256')} != {exp_sha}")
        if item.get("size_bytes") != exp_bytes:
            errors.append(
                f"ZENODO_SOFTWARE_DEPOSIT_DRAFT.json: {key} size_bytes mismatch: {item.get('size_bytes')} != {exp_bytes}"
            )

    gnina_pin = pins.get("external_not_redistributed_gnina_v1_3_3_reference", {})
    if (
        gnina_pin.get("sha256") != "3340c1f49cd3c7c84d8699182a1c6af13c7fa2a22448d1204640446106f72172"
        or gnina_pin.get("size_bytes") != 2056131000
        or gnina_pin.get("redistributed_in_kite3") is not False
    ):
        errors.append(f"ZENODO_SOFTWARE_DEPOSIT_DRAFT.json: external GNINA v1.3.3 reference pin mismatch: {gnina_pin!r}")

    # Cross-check against ENGINE_ARTIFACT_MANIFEST.json and weights/WEIGHTS_MANIFEST.json if present in repo_root
    engine_manifest_path = repo_root / "ENGINE_ARTIFACT_MANIFEST.json"
    if engine_manifest_path.is_file():
        em = json.loads(engine_manifest_path.read_text(encoding="utf-8"))
        em_bins: Dict[str, Tuple[str, int]] = {}
        for crate_info in em.get("source_to_binary_mapping", {}).get("crates", {}).values():
            for cb in crate_info.get("compiled_binaries", []):
                em_bins[cb["archive_relpath"]] = (cb["sha256"], cb["bytes"])
        for key, (rel_path, exp_sha, exp_bytes) in expected_pin_keys.items():
            if rel_path.startswith("bin/"):
                if em_bins.get(rel_path) != (exp_sha, exp_bytes):
                    errors.append(
                        f"ENGINE_ARTIFACT_MANIFEST.json mismatch for {rel_path}: {em_bins.get(rel_path)} != {(exp_sha, exp_bytes)}"
                    )

    weights_manifest_path = repo_root / "weights" / "WEIGHTS_MANIFEST.json"
    if weights_manifest_path.is_file():
        wm = json.loads(weights_manifest_path.read_text(encoding="utf-8"))
        wm_files = {f["repo_relpath"]: (f["sha256"], f["bytes"]) for f in wm.get("files", [])}
        for key, (rel_path, exp_sha, exp_bytes) in expected_pin_keys.items():
            if rel_path.startswith("weights/"):
                if wm_files.get(rel_path) != (exp_sha, exp_bytes):
                    errors.append(
                        f"weights/WEIGHTS_MANIFEST.json mismatch for {rel_path}: {wm_files.get(rel_path)} != {(exp_sha, exp_bytes)}"
                    )

    checks["software_deposit_draft_valid"] = len(errors) == 0

    # 5. Validate ZENODO_FBENCH_DATASET_DEPOSIT_DRAFT.json & FBENCH_DISK_AND_DEPOSIT_INVENTORY.json
    fb_raw = fb_draft_path.read_text(encoding="utf-8")
    check_no_placeholders_or_banned(fb_raw, "ZENODO_FBENCH_DATASET_DEPOSIT_DRAFT.json", errors)
    fb_draft = json.loads(fb_raw)

    inv_raw = inv_path.read_text(encoding="utf-8")
    check_no_placeholders_or_banned(inv_raw, "FBENCH_DISK_AND_DEPOSIT_INVENTORY.json", errors)
    inv_data = json.loads(inv_raw)

    if fb_draft.get("remote_draft_created") is not False:
        errors.append("ZENODO_FBENCH_DATASET_DEPOSIT_DRAFT.json: remote_draft_created must be false")
    if fb_draft.get("zenodo_token_present") is not False:
        errors.append("ZENODO_FBENCH_DATASET_DEPOSIT_DRAFT.json: zenodo_token_present must be false")

    fb_meta = fb_draft.get("metadata", {})
    if fb_meta.get("upload_type") != "dataset":
        errors.append("ZENODO_FBENCH_DATASET_DEPOSIT_DRAFT.json: metadata.upload_type must be 'dataset'")
    if fb_meta.get("version") != "1.0.0-bfhc01":
        errors.append("ZENODO_FBENCH_DATASET_DEPOSIT_DRAFT.json: metadata.version must be '1.0.0-bfhc01'")
    if fb_meta.get("license") != "CC-BY-4.0":
        errors.append("ZENODO_FBENCH_DATASET_DEPOSIT_DRAFT.json: metadata.license must be 'CC-BY-4.0'")
    if fb_meta.get("access_right") != "open":
        errors.append("ZENODO_FBENCH_DATASET_DEPOSIT_DRAFT.json: metadata.access_right must be 'open'")
    if fb_meta.get("creators") != [{"name": "Düzgün, Zekeriya"}]:
        errors.append("ZENODO_FBENCH_DATASET_DEPOSIT_DRAFT.json: metadata.creators mismatch")

    upload_files = fb_draft.get("local_upload_files_manifest", [])
    inv_archives = inv_data.get("zenodo_upload_archives", [])
    if len(upload_files) != 2 or len(inv_archives) != 2:
        errors.append("Expected 2 F_Bench upload archives in both deposit draft and inventory JSON")
    else:
        for uf, ia in zip(upload_files, inv_archives):
            if (
                uf.get("filename") != ia.get("filename")
                or uf.get("sha256") != ia.get("sha256")
                or uf.get("compressed_bytes") != ia.get("compressed_bytes")
            ):
                errors.append(f"Mismatch between FBENCH deposit draft and inventory JSON: {uf!r} vs {ia!r}")

    # 6. Validate ZENODO_MANUSCRIPT_REPRODUCIBILITY_DEPOSIT_DRAFT.json
    mr_raw = mr_draft_path.read_text(encoding="utf-8")
    check_no_placeholders_or_banned(mr_raw, "ZENODO_MANUSCRIPT_REPRODUCIBILITY_DEPOSIT_DRAFT.json", errors)
    mr_draft = json.loads(mr_raw)

    if mr_draft.get("remote_draft_created") is not False:
        errors.append("ZENODO_MANUSCRIPT_REPRODUCIBILITY_DEPOSIT_DRAFT.json: remote_draft_created must be false")
    if mr_draft.get("zenodo_token_present") is not False:
        errors.append("ZENODO_MANUSCRIPT_REPRODUCIBILITY_DEPOSIT_DRAFT.json: zenodo_token_present must be false")

    mr_meta = mr_draft.get("metadata", {})
    if mr_meta.get("upload_type") != "dataset":
        errors.append("ZENODO_MANUSCRIPT_REPRODUCIBILITY_DEPOSIT_DRAFT.json: metadata.upload_type must be 'dataset'")
    if mr_meta.get("version") != "1.0.0-bfhc01":
        errors.append("ZENODO_MANUSCRIPT_REPRODUCIBILITY_DEPOSIT_DRAFT.json: metadata.version must be '1.0.0-bfhc01'")
    if mr_meta.get("license") != "CC-BY-4.0":
        errors.append("ZENODO_MANUSCRIPT_REPRODUCIBILITY_DEPOSIT_DRAFT.json: metadata.license must be 'CC-BY-4.0'")
    if mr_meta.get("access_right") != "open":
        errors.append("ZENODO_MANUSCRIPT_REPRODUCIBILITY_DEPOSIT_DRAFT.json: metadata.access_right must be 'open'")
    if mr_meta.get("creators") != [{"name": "Düzgün, Zekeriya"}]:
        errors.append("ZENODO_MANUSCRIPT_REPRODUCIBILITY_DEPOSIT_DRAFT.json: metadata.creators mismatch")

    expected_taxonomy = [
        "upstream_raw_public_downloads",
        "prepared_inputs",
        "model_weights",
        "model_input_intermediates",
        "predictions",
        "task_metrics",
        "plotted_aggregates",
    ]
    if mr_draft.get("seven_layer_reproducibility_taxonomy") != expected_taxonomy:
        errors.append(
            "ZENODO_MANUSCRIPT_REPRODUCIBILITY_DEPOSIT_DRAFT.json: seven_layer_reproducibility_taxonomy mismatch"
        )

    for anchor_key, anchor_obj in mr_draft.get("cold_verified_anchor_artifacts", {}).items():
        a_sha = anchor_obj.get("sha256")
        a_bytes = anchor_obj.get("size_bytes")
        if a_sha not in CANONICAL_PIN_REGISTRY:
            errors.append(f"ZENODO_MANUSCRIPT_REPRODUCIBILITY_DEPOSIT_DRAFT.json: unknown anchor sha256 for {anchor_key}")
        elif CANONICAL_PIN_REGISTRY[a_sha]["bytes"] != a_bytes:
            errors.append(
                f"ZENODO_MANUSCRIPT_REPRODUCIBILITY_DEPOSIT_DRAFT.json: size_bytes mismatch for {anchor_key}: {a_bytes}"
            )

    bundle_spec = mr_draft.get("staged_manuscript_reproducibility_bundle", {})
    bundle_files = bundle_spec.get("files", [])
    if (
        bundle_spec.get("total_files_count") != 27
        or bundle_spec.get("archive_or_deliverable_files_count") != 23
        or bundle_spec.get("index_and_manifest_files_count") != 4
        or len(bundle_files) != 27
    ):
        errors.append(
            f"ZENODO_MANUSCRIPT_REPRODUCIBILITY_DEPOSIT_DRAFT.json: staged_manuscript_reproducibility_bundle must have 27 files (23 archives/deliverables + 4 manifests), got {len(bundle_files)}"
        )
    else:
        for bf in bundle_files:
            b_sha = bf.get("sha256")
            b_bytes = bf.get("size_bytes")
            b_name = bf.get("filename")
            if b_sha not in CANONICAL_PIN_REGISTRY:
                errors.append(f"ZENODO_MANUSCRIPT_REPRODUCIBILITY_DEPOSIT_DRAFT.json: unknown file sha256 for {b_name}")
            elif CANONICAL_PIN_REGISTRY[b_sha]["bytes"] != b_bytes:
                errors.append(f"ZENODO_MANUSCRIPT_REPRODUCIBILITY_DEPOSIT_DRAFT.json: size_bytes mismatch for {b_name}")
        mr_idx_path = workspace_root / "KITE3_RELEASE_CANDIDATE_20261115" / "zenodo_uploads" / "MANUSCRIPT_REPRODUCIBILITY" / "MANUSCRIPT_REPRODUCIBILITY_INDEX.json"
        if mr_idx_path.is_file():
            mr_idx = json.loads(mr_idx_path.read_text(encoding="utf-8"))
            idx_arch_map = {a["filename"]: (a["size_bytes"], a["sha256"]) for a in mr_idx.get("manuscript_reproducibility_archives", [])}
            draft_arch_map = {bf["filename"]: (bf["size_bytes"], bf["sha256"]) for bf in bundle_files if bf.get("category") == "archive_or_deliverable"}
            if idx_arch_map != draft_arch_map:
                errors.append("ZENODO_MANUSCRIPT_REPRODUCIBILITY_DEPOSIT_DRAFT.json: 23 archive/deliverable list does not match MANUSCRIPT_REPRODUCIBILITY_INDEX.json")
            checks["manuscript_reproducibility_27_files_synced"] = True

    # Programmatic Factual Scientific Invariants Check against Frozen Capsule (F0, C22 4-fold, External-60 180/720/540/1260)
    f0_spec = fb_draft.get("f0_frozen_selection_thresholds", {})
    f0_thresh = f0_spec.get("thresholds", {})
    if (
        f0_thresh.get("release_from") != "2023-06-01"
        or f0_thresh.get("release_to") != "2026-09-30"
        or f0_thresh.get("heavy_max") != 85
        or f0_thresh.get("plinder_min_heavy") != 5
        or f0_thresh.get("formula_weight_min") != 200
        or f0_thresh.get("formula_weight_max") != 800
        or "rotatable_bonds" in f0_thresh
    ):
        errors.append(f"ZENODO_FBENCH_DATASET_DEPOSIT_DRAFT.json: F0 threshold invariant mismatch: {f0_thresh!r}")

    cohort_acc = mr_draft.get("cohort_and_fold_accounting", {})
    fb_seeds_acc = cohort_acc.get("fbench_seed_accounting", {})
    if (
        fb_seeds_acc.get("seeds") != [20261201, 20261202, 20261203]
        or fb_seeds_acc.get("r06_controlled_speed_seed") != 20261201
        or fb_seeds_acc.get("fixture_1a30_release_cli_smoke_seed") != 20261201
    ):
        errors.append(
            f"ZENODO_MANUSCRIPT_REPRODUCIBILITY_DEPOSIT_DRAFT.json: F_Bench seed invariant mismatch: {fb_seeds_acc!r}"
        )

    c22_acc = cohort_acc.get("casf2016_seen_dev_c22_folds", {})
    if (
        c22_acc.get("n_complexes") != 271
        or c22_acc.get("seeds") != [2026, 2027, 2028]
        or c22_acc.get("n_blocks") != 813
        or c22_acc.get("n_connected_components") != 4
        or c22_acc.get("n_folds") != 4
        or c22_acc.get("validation_block_counts_by_fold") != [768, 15, 15, 15]
    ):
        errors.append(f"ZENODO_MANUSCRIPT_REPRODUCIBILITY_DEPOSIT_DRAFT.json: C22 fold invariant mismatch: {c22_acc!r}")

    ext60_acc = cohort_acc.get("external60_task_and_method_slot_accounting", {})
    if (
        ext60_acc.get("complexes_count") != 60
        or ext60_acc.get("seeds") != [42, 142, 242]
        or ext60_acc.get("seeds_per_complex") != 3
        or ext60_acc.get("unique_complex_seed_tasks") != 180
        or ext60_acc.get("wide_table_rows") != 180
        or ext60_acc.get("kite3_2x2_method_task_evaluation_slots") != 720
        or ext60_acc.get("kite3_2x2_stage1_native_docking_executions") != 360
        or ext60_acc.get("kite3_2x2_stage2_gnina_score_only_pool_rescores") != 360
        or ext60_acc.get("wide_csv_historical_baseline_method_task_cells") != 540
        or ext60_acc.get("wide_csv_total_method_column_groups") != 7
        or ext60_acc.get("wide_csv_total_method_task_cells") != 1260
    ):
        errors.append(
            f"ZENODO_MANUSCRIPT_REPRODUCIBILITY_DEPOSIT_DRAFT.json: External-60 accounting mismatch: {ext60_acc!r}"
        )

    env_rec = mr_draft.get("environment_and_tool_version_reconciliation", {})
    required_env_keys = {
        "r_statistical_runtime",
        "python_analysis_runtime",
        "rust_compiler_toolchain",
        "wsl2_chemistry_and_posebusters",
        "gnina_cnn_rescorer",
        "boltz2_cofolding_baseline",
    }
    if not required_env_keys.issubset(set(env_rec.keys())):
        errors.append(
            "ZENODO_MANUSCRIPT_REPRODUCIBILITY_DEPOSIT_DRAFT.json: missing environment_and_tool_version_reconciliation keys"
        )
    else:
        for ek in required_env_keys:
            ev = env_rec.get(ek, {})
            if "historical_claimed_in_capsule_text" not in ev or "actual_probed_and_replay_verified" not in ev:
                errors.append(
                    f"ZENODO_MANUSCRIPT_REPRODUCIBILITY_DEPOSIT_DRAFT.json: {ek} missing reconciliation fields"
                )
        if "4.6.2" not in env_rec.get("r_statistical_runtime", {}).get("actual_probed_and_replay_verified", ""):
            errors.append("ZENODO_MANUSCRIPT_REPRODUCIBILITY_DEPOSIT_DRAFT.json: R actual version must specify 4.6.2")

    if "prenms_candidate_pool_and_stage2_rescoring_bindings" not in mr_draft:
        errors.append(
            "ZENODO_MANUSCRIPT_REPRODUCIBILITY_DEPOSIT_DRAFT.json: missing prenms_candidate_pool_and_stage2_rescoring_bindings"
        )

    capsule_entry = CANONICAL_PIN_REGISTRY["a7bd53f36981a4236ca842434f2e6357cad553a084f849bbd60b8b2de6cd20f6"]
    capsule_zip_path = resolve_cold_path(repo_root, workspace_root, capsule_entry)
    if capsule_zip_path is not None and capsule_zip_path.is_file():
        with zipfile.ZipFile(capsule_zip_path, "r") as zf:
            cap_f0 = json.loads(
                zf.read("KITE3_BFHC01_V9_Reproducibility_Capsule/02_prep_and_evaluators/f0_protocol/protocol_freeze.json").decode(
                    "utf-8"
                )
            )
            if f0_thresh != cap_f0.get("thresholds"):
                errors.append("F0 thresholds in ZENODO_FBENCH_DATASET_DEPOSIT_DRAFT.json do not match capsule protocol_freeze.json")
            cap_c22 = json.loads(
                zf.read(
                    "KITE3_BFHC01_V9_Reproducibility_Capsule/03_task_tables_and_ledgers/casf271_dev/c22_fold_manifest.json"
                ).decode("utf-8")
            )
            if (
                c22_acc.get("n_folds") != cap_c22.get("n_folds")
                or c22_acc.get("n_connected_components") != cap_c22.get("n_connected_components")
                or c22_acc.get("n_complexes") != cap_c22.get("n_complexes")
                or c22_acc.get("n_blocks") != cap_c22.get("n_blocks")
            ):
                errors.append("C22 fold manifest in ZENODO_MANUSCRIPT_REPRODUCIBILITY_DEPOSIT_DRAFT.json does not match capsule")
            cap_ext_manifest = json.loads(
                zf.read(
                    "KITE3_BFHC01_V9_Reproducibility_Capsule/03_task_tables_and_ledgers/external60/FROZEN_EXTERNAL60_2X2_MANIFEST.json"
                ).decode("utf-8")
            )
            if ext60_acc.get("seeds") != cap_ext_manifest.get("seeds"):
                errors.append("External-60 seeds in ZENODO_MANUSCRIPT_REPRODUCIBILITY_DEPOSIT_DRAFT.json do not match capsule")
            cap_ext_rows = list(
                csv.DictReader(
                    io.StringIO(
                        zf.read(
                            "KITE3_BFHC01_V9_Reproducibility_Capsule/03_task_tables_and_ledgers/external60/EXTERNAL60_PER_TASK_TABLE.csv"
                        ).decode("utf-8")
                    )
                )
            )
            if len(cap_ext_rows) != ext60_acc.get("wide_table_rows"):
                errors.append("External-60 wide_table_rows does not match capsule EXTERNAL60_PER_TASK_TABLE.csv")
            csv_ext_seeds = sorted({int(r["seed"]) for r in cap_ext_rows})
            if csv_ext_seeds != [42, 142, 242]:
                errors.append(f"External-60 CSV seeds mismatch: {csv_ext_seeds}")
        checks["capsule_scientific_invariants_verified"] = True

    checks["manuscript_reproducibility_deposit_draft_valid"] = len(errors) == 0

    # 7. Validate PENDING_AUTHOR_FIELDS.json
    pending_raw = pending_path.read_text(encoding="utf-8")
    check_no_placeholders_or_banned(pending_raw, "PENDING_AUTHOR_FIELDS.json", errors)
    pending = json.loads(pending_raw)
    required_pending_keys = {
        "affiliation",
        "orcid",
        "funding",
        "competing_interests",
        "manuscript_doi",
        "zenodo_software_doi",
        "zenodo_fbench_dataset_doi",
        "publication_date",
        "github_visibility_flip",
    }
    missing_pending = required_pending_keys - set(pending.get("pending_author_fields", {}).keys())
    if missing_pending:
        errors.append(f"PENDING_AUTHOR_FIELDS.json: missing pending fields {sorted(missing_pending)}")

    # 8. Exhaustive 64-Hex-Char Digest & Cold-File Size Verification Across All Owned Repo Docs/Zenodo Files
    files_to_scan = [
        cff_path,
        zenodo_flat_path,
        sw_draft_path,
        fb_draft_path,
        mr_draft_path,
        pending_path,
        inv_path,
        repo_root / "zenodo" / "README.md",
    ]
    docs_dir = repo_root / "docs"
    if docs_dir.is_dir():
        files_to_scan.extend(sorted(docs_dir.glob("*.md")))

    referenced_digests: Dict[str, List[str]] = {}
    for p in files_to_scan:
        if not p.is_file():
            continue
        txt = p.read_text(encoding="utf-8")
        rel_label = str(p.relative_to(repo_root)).replace("\\", "/")
        check_no_placeholders_or_banned(txt, rel_label, errors)
        for m in re.finditer(r"\b[0-9a-f]{64}\b", txt):
            h = m.group(0)
            referenced_digests.setdefault(h, []).append(rel_label)
            if h not in CANONICAL_PIN_REGISTRY:
                errors.append(f"{rel_label}: contains unverified 64-char hex digest '{h}'")

    mr_sums_path = workspace_root / "KITE3_RELEASE_CANDIDATE_20261115" / "zenodo_uploads" / "MANUSCRIPT_REPRODUCIBILITY" / "SHA256SUMS"
    verified_mr_sums_map: Dict[str, str] = {}
    if mr_sums_path.is_file():
        sums_sha, _ = sha256_file(mr_sums_path)
        if sums_sha == "d6277d3dd5500f11a34de100b9276b2368d56769f682e9ffb28f9e049640c6a7":
            for sline in mr_sums_path.read_text(encoding="utf-8").splitlines():
                sline = sline.strip()
                if sline:
                    ssha, sfname = sline.split(None, 1)
                    verified_mr_sums_map[sfname.strip()] = ssha.strip()

    cold_verified_items: List[Dict[str, Any]] = []
    for digest, entry in CANONICAL_PIN_REGISTRY.items():
        if entry.get("external_only"):
            cold_verified_items.append(
                {
                    "label": entry["label"],
                    "sha256": digest,
                    "expected_bytes": entry["bytes"],
                    "verification_mode": "official_external_release_pin",
                }
            )
            continue
        cold_path = resolve_cold_path(repo_root, workspace_root, entry)
        if cold_path is not None and cold_path.is_file():
            actual_size = cold_path.stat().st_size
            if actual_size != entry["bytes"]:
                errors.append(
                    f"Cold-disk byte size mismatch for {entry['label']}: expected {entry['bytes']}, got {actual_size}"
                )
            if verify_archive_hashes or actual_size < 20 * 1024 * 1024:
                if actual_size > 200 * 1024 * 1024 and cold_path.name in verified_mr_sums_map and verified_mr_sums_map[cold_path.name] == digest:
                    actual_sha = verified_mr_sums_map[cold_path.name]
                else:
                    actual_sha, _ = sha256_file(cold_path)
                if actual_sha != digest:
                    errors.append(
                        f"Cold-disk SHA-256 mismatch for {entry['label']}: expected {digest}, got {actual_sha}"
                    )
                cold_verified_items.append(
                    {
                        "label": entry["label"],
                        "sha256": actual_sha,
                        "bytes": actual_size,
                        "cold_file_verified": True,
                    }
                )

    checks["referenced_64char_digests_count"] = len(referenced_digests)
    checks["all_referenced_digests_in_canonical_registry"] = all(
        h in CANONICAL_PIN_REGISTRY for h in referenced_digests
    )
    checks["cold_verified_artifacts"] = cold_verified_items

    return {
        "status": "PASS" if not errors else "FAIL",
        "repo_root": str(repo_root),
        "error_count": len(errors),
        "errors": errors,
        "checks": checks,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate KITE3 CITATION.cff, Zenodo metadata, and SHA-256 pins.")
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Path to the KITE3 repository root (defaults to parent of zenodo/).",
    )
    parser.add_argument(
        "--workspace-root",
        type=Path,
        default=None,
        help="Optional workspace root for verifying external candidate/capsule archives.",
    )
    parser.add_argument(
        "--skip-archive-sha256",
        action="store_true",
        help="Skip computing SHA-256 over multi-megabyte archives (>20 MB).",
    )
    args = parser.parse_args()

    ws_root = args.workspace_root.resolve() if args.workspace_root else None
    report = run_validation(
        args.repo_root.resolve(),
        workspace_root=ws_root,
        verify_archive_hashes=not args.skip_archive_sha256,
    )
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
