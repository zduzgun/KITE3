# Release Governance, Metadata Integrity, and Pending Author Fields

> **Private archive · 13 December 2026.** No standalone KITE3 release or deposit is authorized. Historical build records, reproduction instructions and archive descriptions do not authorize distribution. See [LICENSE](../LICENSE). The legacy Zenodo/CFF validator expects an open Apache release and is incompatible with the private policy. Preserve the existing archives as historical records. Do not upload them.

## 1. Zero-Invention & Zero-Placeholder Policy

All machine-readable citation and archival files at the repository root (`CITATION.cff` and `.zenodo.json`) and in `zenodo/` (`ZENODO_SOFTWARE_DEPOSIT_DRAFT.json` and `ZENODO_FBENCH_DATASET_DEPOSIT_DRAFT.json`) adhere to two strict rules:

1. **Zero Unverified Invention:** No co-authors, institutional affiliations, ORCID identifiers, funding grant numbers, Conflict of Interest (COI) texts, DOIs, or publication dates have been guessed or inferred from local environment paths.
2. **Zero Invalid Placeholders in Live Schema Files:** Earlier internal staging drafts (`CITATION_DRAFT.cff`, `ZENODO_SOFTWARE_METADATA_DRAFT.json`, `ZENODO_FBENCH_DATASET_METADATA_DRAFT.json`) contained bracketed placeholder strings inside `orcid`, `doi`, `repository-code`, and `related_identifiers` fields, as well as a non-standard outer `"metadata"` + `"staged_software_artifacts_sha256"` wrapper that Zenodo's GitHub webhook integration rejects if renamed directly to `.zenodo.json`.
   - In this release package, `CITATION.cff` (CFF `1.2.0`) and `.zenodo.json` (Zenodo flat GitHub-integration schema) contain **only confirmed, schema-valid values today** and omit optional unconfirmed fields.
   - All pending author fields are tracked cleanly in `zenodo/PENDING_AUTHOR_FIELDS.json`.

## 2. Synchronized Root Metadata (`CITATION.cff` and `.zenodo.json`)

When both `.zenodo.json` and `CITATION.cff` exist in a GitHub repository, **Zenodo prioritizes `.zenodo.json` over `CITATION.cff`** ([Zenodo Official Documentation](https://help.zenodo.org/docs/github/describe-software/)). To prevent metadata drift between GitHub's "Cite this repository" widget (`CITATION.cff`) and Zenodo's archival ingest (`.zenodo.json`), both files are synchronized across all shared fields:

| Field | `CITATION.cff` | `.zenodo.json` |
| :--- | :--- | :--- |
| **Title** | `KITE3: Budgeted Conformational Search and Pre-NMS Pose Selection for Protein-Ligand Docking` | `KITE3: Budgeted Conformational Search and Pre-NMS Pose Selection for Protein-Ligand Docking` |
| **Type** | `type: software` | `"upload_type": "software"` |
| **Version** | `version: "1.1.0-bfhc01"` | `"version": "1.1.0-bfhc01"` |
| **Software policy** | Private, no public license | Closed, no deposit |
| **Sole Author** | `family-names: "Düzgün"`, `given-names: "Zekeriya"` | `"creators": [{"name": "Düzgün, Zekeriya"}]` |
| **Repository** | `repository-code: "https://github.com/zduzgun/KITE3"` | Linked via GitHub release / REST metadata |
| **Keywords** | 7 identical keywords | 7 identical keywords |

You can verify schema validity, cross-file metadata parity, and the absence of placeholder tokens at any time by running:

```bash
python zenodo/validate_zenodo_and_cff.py
```

## 3. Repository Separation Boundary (`zduzgun/KITE3` vs `zduzgun/kite2` and `zduzgun/kite-judge`)

- **`zduzgun/KITE3`** is the dedicated repository for KITE3 (`v1.1.0-bfhc01`).
- Existing private repositories **`zduzgun/kite2`** and **`zduzgun/kite-judge`** belong to distinct earlier projects/infrastructure and are **never** repurposed, overwritten, or converted into KITE3.
- No automated GitHub Actions release/publication workflow is included; all remote git pushes, tag creation, visibility changes, and Zenodo DOI reservations remain under manual author control.

## 4. Checklist of Pending Fields (`zenodo/PENDING_AUTHOR_FIELDS.json`)

Before camera-ready manuscript submission and public Zenodo/GitHub release, the author may populate the following optional/post-minting fields recorded in `zenodo/PENDING_AUTHOR_FIELDS.json`:

1. **`affiliation`**: Official university/institution and department name for Zekeriya Düzgün in `CITATION.cff` (`authors[0].affiliation`), `.zenodo.json` (`creators[0].affiliation`), and both Zenodo deposit drafts.
2. **`orcid`**: Confirmed 16-digit ORCID (`https://orcid.org/<orcid-id>` in `CITATION.cff`; `<orcid-id>` in `.zenodo.json` and Zenodo deposit drafts).
3. **`funding`**: Grant numbers / funder identifiers (or explicit declaration of no external funding) in manuscript declarations and Zenodo `grants` metadata.
4. **`competing_interests`**: Conflict of Interest (COI) statement in the manuscript declarations section.
5. **`zenodo_software_doi`** & **`zenodo_fbench_dataset_doi`**: Pre-reserved DOIs (`10.5281/zenodo.<id>`) from Zenodo draft deposits, cross-linked via `related_identifiers` (`compiles` / `isCompiledBy`) between the KITE3 software record (private) and the `F_Bench` dataset record (`CC-BY-4.0`).
6. **`manuscript_doi`**: Preprint or journal article DOI linked via `isSupplementTo` in Zenodo and `preferred-citation` in `CITATION.cff`.
7. **`publication_date`**: Exact ISO release date (`YYYY-MM-DD`) added as `date-released` in `CITATION.cff` and `publication_date` in `.zenodo.json` upon publication.
8. **`github_visibility_flip`**: Creation/push of `https://github.com/zduzgun/KITE3`, attachment of the three release archives (`kite3-v1.1.0-bfhc01-windows-x86_64.zip`, `kite3-v1.1.0-bfhc01-linux-x86_64.tar.gz`, `kite3-v1.1.0-bfhc01-source.zip`), and visibility transition to public when approved by the author.

## 5. Important Zenodo Archival Notes (GitHub Webhook vs Manual Multi-File Deposit)

- **GitHub-Zenodo Webhook Behavior:** Zenodo's automatic GitHub webhook archives only the GitHub auto-generated source tarball/zipball of the tagged commit; it does **not** automatically ingest binary release assets (`kite3-v1.1.0-bfhc01-windows-x86_64.zip` and `kite3-v1.1.0-bfhc01-linux-x86_64.tar.gz`) attached to a GitHub Release.
- **Software Heritage (SWH) Requirement:** Per [Zenodo's Manual Software Upload Guide](https://help.zenodo.org/docs/github/archive-software/manual-upload/), if Software Heritage source-code ingestion is desired on a manual Zenodo software record, the record must contain a single compressed source archive (`kite3-v1.1.0-bfhc01-source.zip`). If precompiled Windows/Linux binary bundles (`kite3-v1.1.0-bfhc01-windows-x86_64.zip` and `kite3-v1.1.0-bfhc01-linux-x86_64.tar.gz`) are uploaded alongside the source archive in the same Zenodo software deposit, Zenodo stores all three files under the software DOI, whereas GitHub Releases + Zenodo GitHub webhook can be used if single-archive SWH ingestion is preferred. Both options are documented in `zenodo/ZENODO_SOFTWARE_DEPOSIT_DRAFT.json`.
