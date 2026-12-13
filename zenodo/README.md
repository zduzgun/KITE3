# Zenodo Deposit Drafts & Metadata Validation (`zenodo/`)

> **Private archive · 13 December 2026.** No standalone KITE3 release or deposit is authorized. Historical build records, reproduction instructions and archive descriptions do not authorize distribution. See [LICENSE](../LICENSE). The legacy Zenodo/CFF validator expects an open Apache release and is incompatible with the private policy. Preserve the existing archives as historical records. Do not upload them.

This directory preserves historical local Zenodo REST API deposit drafts, the `F_Bench` disk and deposit inventory, the pending author metadata governance ledger, and the automated schema/consistency validator for **KITE3 (`v1.1.0-bfhc01`)** and **`F_Bench` (`v1.0.0-bfhc01`)**.

---

## 1. Governance Status (`remote_draft_created: false`)

- **No Remote Drafts Created Yet:** None of the three Zenodo records (the KITE3 software deposit, the `F_Bench` dataset deposit, or the Complete Manuscript Reproducibility Bundle deposit) has been uploaded to Zenodo yet (`"remote_draft_created": false`, `"zenodo_token_present": false`).
- **Zero Invalid Placeholders:** Root `CITATION.cff`, root `.zenodo.json`, `zenodo/ZENODO_SOFTWARE_DEPOSIT_DRAFT.json`, `zenodo/ZENODO_FBENCH_DATASET_DEPOSIT_DRAFT.json`, and `zenodo/ZENODO_MANUSCRIPT_REPRODUCIBILITY_DEPOSIT_DRAFT.json` contain **zero** bracketed placeholder tokens. Optional fields awaiting author confirmation (`affiliation`, `orcid`, `grants`, `publication_date`, reserved DOIs) are omitted from the live metadata schemas and tracked in `zenodo/PENDING_AUTHOR_FIELDS.json` and `docs/RELEASE_GOVERNANCE_AND_PENDING_FIELDS.md`.

---

## 2. Schema Separation: Root `.zenodo.json` vs REST API Deposit Drafts

Zenodo uses two distinct JSON layouts depending on how a record is created:

1. **Root `.zenodo.json` (Flat GitHub-Integration Schema):**
   - Read automatically by Zenodo's GitHub webhook when a GitHub Release is published on `https://github.com/zduzgun/KITE3`.
   - Top-level keys are `title`, `upload_type`, `version`, `license`, `access_right`, `creators`, `description`, and `keywords` (with **no** outer `"metadata"` wrapper).
   - When both `.zenodo.json` and `CITATION.cff` exist in a repository, Zenodo prioritizes `.zenodo.json`; both files are kept 100% consistent and validated via `zenodo/validate_zenodo_and_cff.py`.
2. **`zenodo/ZENODO_SOFTWARE_DEPOSIT_DRAFT.json`, `zenodo/ZENODO_FBENCH_DATASET_DEPOSIT_DRAFT.json` & `zenodo/ZENODO_MANUSCRIPT_REPRODUCIBILITY_DEPOSIT_DRAFT.json` (REST API Schema):**
   - Designed for `POST /api/deposit/depositions` or `PUT /api/deposit/depositions/:id`, which require a top-level `{"metadata": {...}}` object.
   - Cleanly separates the `"metadata"` payload from `"local_upload_files_manifest"` / `"cold_verified_anchor_artifacts"` so non-Zenodo keys are never sent to the Zenodo metadata endpoint.

---

## 3. Contents of `zenodo/`

| File | Description |
|---|---|
| `ZENODO_SOFTWARE_DEPOSIT_DRAFT.json` | Inactive local draft for the **KITE3 (`v1.1.0-bfhc01`)** software record (`upload_type: "software"`, `access_right: "closed"`), including both multi-archive and single-archive (`SWHID`) packaging strategies and SHA-256 pins for the 5 frozen binaries and 2 weight files. |
| `ZENODO_FBENCH_DATASET_DEPOSIT_DRAFT.json` | Validated local Zenodo REST API draft for the **`F_Bench` (`v1.0.0-bfhc01`)** dataset record (`upload_type: "dataset"`, `license: "CC-BY-4.0"`), referencing the two upload-ready archives (`2.58 MB` manifests/curation zip + `113.62 MB` prepared inputs tarball for all `1,396` runnable complexes). |
| `ZENODO_MANUSCRIPT_REPRODUCIBILITY_DEPOSIT_DRAFT.json` | Validated local Zenodo REST API draft for the **Complete V9 Manuscript Reproducibility Bundle (`v1.0.0-bfhc01`)** (`upload_type: "dataset"`, `license: "CC-BY-4.0"`), linking the 7-layer data taxonomy (`MANUSCRIPT_REPRODUCIBILITY_INDEX.{json,md}` and `DATA_AND_RESULT_REPRODUCTION_MAP.{json,md}`) and cold-verified anchor archives. |
| `FBENCH_DISK_AND_DEPOSIT_INVENTORY.json` | Complete read-only disk inventory of `KITE/BENCH_F_KOMPLEKSLER`, `KITE/data/bench_f`, `KITE/artifacts/20261010T*`, and V9 audit directories with exact file counts, byte sizes, and bundled-vs-not-bundled disclosures. |
| `PENDING_AUTHOR_FIELDS.json` | Machine-readable ledger of confirmed fields vs optional pending author declarations (`affiliation`, `orcid`, `funding`, `competing_interests`, `manuscript_doi`, `zenodo_software_doi`, `zenodo_fbench_dataset_doi`, `publication_date`, `github_visibility_flip`). |
| `validate_zenodo_and_cff.py` | Standalone Python 3.9+ validator checking `CITATION.cff`, `.zenodo.json`, all three Zenodo deposit drafts, and all cold-disk SHA-256/byte-size pins. |

---

## 4. Running the Metadata Validator

From the repository root:

```bash
python zenodo/validate_zenodo_and_cff.py
```
