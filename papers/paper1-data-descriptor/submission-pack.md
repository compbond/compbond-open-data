# CompBond Paper 1 — Academic Submission & Archival Pack (`v2026.12.7`)

All fields below are synchronized directly with `outputs/paper1_metrics.json` (release `v2026.12.7`, CompBond Schema `2.3.0`), `manuscript-rdj.{docx,pdf,tex,md}`, and `manuscript-working-paper.{pdf,tex,md}`.

---

## 1. Release Archival Workflow (GitHub Release → Zenodo Auto-Mint)

1. Push commit and annotated Git tag `v2026.12.7` to `https://github.com/compbond/compbond-open-data`.
2. Publish the GitHub Release for `v2026.12.7` (paste the `v2026.12.7` section from `CHANGELOG.md`); Zenodo's GitHub webhook will automatically mint a new version-specific DOI under permanent **Concept DOI `10.5281/zenodo.24745495`** (superseding `v2026.12.6` DOI `10.5281/zenodo.24890049`).
3. Once Zenodo mints the `v2026.12.7` Version DOI, add it to `CITATION.cff` (`identifiers`) and `README.md`.

---

## 2. Primary Peer-Reviewed Journal: *Research Data Journal for the Humanities and Social Sciences* (RDJ)

- **Publisher / Platform:** International Institute of Social History (IISH / IISG) & Data Archiving and Networked Services (DANS) via **Openjournals.nl** — `https://researchdatajournal.org/`
- **Business Model:** Diamond Open Access (**$0 APC** for authors and readers; CC BY 4.0)
- **Manuscript Files to Upload:**
  - Primary submission file (editable manuscript per RDJ author guidelines): `manuscript-rdj.docx`
  - Reference typeset PDF: `manuscript-rdj.pdf`
  - Synchronized APA 7 LaTeX source & BibTeX: `manuscript-rdj.tex`, `references.bib`
  - High-resolution figures (366-DPI PNG + lossless SVG/PDF): `figures/fig1_*.{png,svg,pdf}`, `figures/fig2_*.{png,svg,pdf}`, `figures/fig3_*.{png,svg,pdf}`
- **Compliance Verification:**
  - Abstract: **182 words** (limit: ≤ 200 words)
  - Body (Sections 1–5 incl. Tables 1–2 & Declarations): **2,092 words** (entire manuscript excl. References: **2,384 words** in `.docx` / **2,448 words** in Markdown; limit: ≤ 2,500 words)
  - Citation style: **APA 7** (`biblatex` `style=apa` in `.tex`; APA 7 hanging indent in `.docx` and `.pdf`)
  - Keywords (6; limit 2–8): `workers' compensation; commercial surety bonds; FAIR open data; BLS QCEW; occupational injury statistics; state regulatory panels`
  - Repository DOI: `https://doi.org/10.5281/zenodo.24745495` (permanently archived on Zenodo, open CC BY 4.0 data / MIT code)

### Ready-to-Paste RDJ Cover Letter

> Dear Editors of the *Research Data Journal for the Humanities and Social Sciences*,
>
> Please find enclosed our Data Paper manuscript entitled *"A Harmonized Relational Cross-State Dataset of U.S. Workers' Compensation Statutory Schedules, Commercial Surety Mandates, BLS QCEW Wages, and OSHA Injury Incidence (2019–2026)"* for consideration in *RDJ*.
>
> The manuscript documents **CompBond Open Data v2026.12.7** (CompBond Schema 2.3.0), permanently archived on Zenodo (Concept DOI: `https://doi.org/10.5281/zenodo.24745495`) and mirrored on GitHub (`https://github.com/compbond/compbond-open-data`) under a dual license: CC BY 4.0 for the relational data compilation, schemas, derived indicators, documentation, and Tier 4 tables (explicitly noting that underlying U.S. federal statistics, enacted statutes, and Oregon agency reports reside in the public domain), and the MIT License for all open-source collectors, validators, and replication scripts.
>
> Across 11 harmonized CSV/JSON tables (1,075 observations, 239 typed fields, 9 declared foreign keys, 11 Draft 2020-12 JSON Schemas, Frictionless Data Package v2 metadata, and 22 SHA-256 verified files), the dataset enforces a transparent four-tier epistemic provenance taxonomy separating (i) Tier 1 official U.S. BLS QCEW and unified 46-NAICS SOII series rebuilt via zero-API-key Node.js collectors, (ii) Tier 2 primary 2026 statutory schedules with exact-cent `52/12` monthly-to-weekly caps, corrected 5-spendable vs. 45-gross wage-base coding (reflecting Rhode Island's January 1, 2022 repeal under R.I. Gen. Laws § 28-33-17), and audited commercial surety bounds, (iii) Tier 3 verbatim Oregon DCBS CY 2024 constant-mix rankings (Report 440-2083), and (iv) Tier 4 non-copyright public benchmark intervals plus an atomic 1NF 46-pair NAICS-to-class-code bridge. All 40 BLS CIPSEA privacy-suppressed construction cells and 1 SOII RSE cell are encoded strictly as `null`, and every table, statistical test (including exact combinatorial permutation tests and MacKinnon–White HC3 intervals), and vector figure reproduces end-to-end via Python 3 standard library (`replicate_paper1.py`).
>
> This manuscript is original, has not been published in a peer-reviewed journal, and is not under consideration elsewhere (a companion extended working paper is deposited as an open preprint on Zenodo/OSF/SSRN). All competing interests are fully disclosed: the author founded Prepflora Ltd (UK Company No. 17274007), which operates CompBond (`compbond.com`); all Tier 1–3 records derive exclusively from public `.gov`/`.gov.uk` sources and BLS open APIs with zero proprietary carrier or NCCI manual data.
>
> Sincerely,  
> Shuo Yang (ORCID: 0009-0006-5709-4716)  
> Independent Researcher & Managing Editor, CompBond Research Desk, Prepflora Ltd, London, United Kingdom  
> research@compbond.com

---

## 3. Working Paper & Preprint Deposit (Zenodo, OSF Preprints / SocArXiv, SSRN — $0)

Upload **`manuscript-working-paper.pdf`** (15 pages, full methodology, 4 Booktabs tables, 3 publication-grade vector figures, Python/R/DuckDB reproduction recipes, and Appendix A audit log):

### 3.1 Zenodo Working Paper Deposit (Bidirectional DOI Linking)
- **Upload Type:** `Publication` → `Working paper`
- **File:** `manuscript-working-paper.pdf`
- **Title:** `A Harmonized Relational Cross-State Dataset of U.S. Workers' Compensation Statutory Schedules, Commercial Surety Mandates, BLS QCEW Wages, and OSHA Injury Incidence (2019–2026)`
- **Creator:** `Yang, Shuo` · ORCID `0009-0006-5709-4716` · Affiliation `Prepflora Ltd (CompBond Research Desk)`
- **License:** `CC BY 4.0`
- **Related Identifiers (critical for DataCite citation graph):**
  - `10.5281/zenodo.24745495` — Relation: `describes` — Resource type: `Dataset`
  - `https://github.com/compbond/compbond-open-data` — Relation: `isSupplementedBy` — Resource type: `Software`
- **Reciprocal Link:** After Zenodo mints the Paper 1 Working Paper DOI (`10.5281/zenodo.<PAPER1_ID>`), edit the dataset record (`10.5281/zenodo.24745495`) and add `10.5281/zenodo.<PAPER1_ID>` with relation `isDescribedBy` (`Publication / Working paper`).

### 3.2 OSF Preprints / SocArXiv ($0)
- **File:** `manuscript-working-paper.pdf`
- **License:** `CC BY 4.0`
- **Subjects:** `Social and Behavioral Sciences > Economics > Labor Economics`; `Public Economics`; `Law > Administrative Law`; `Epidemiology > Occupational Health`
- **Supplemental Data Link:** `https://doi.org/10.5281/zenodo.24745495`

### 3.3 SSRN eLibrary ($0)
- **File:** `manuscript-working-paper.pdf`
- **JEL Codes:** `C81, G22, J28, J31, K23, L51`
- **Suggested eJournals:** `Labor: Personnel Economics & Workplace Safety eJournal`; `Insurance & Actuarial Science eJournal`; `Law & Economics: Public Law & Regulation eJournal`; `Econometric Modeling: Data & Measurement eJournal`

---

## 4. ORCID & Academic Indexing Sync Checklist

- [ ] Publish GitHub Release `v2026.12.7` and record newly minted Zenodo `v2026.12.7` Version DOI in `CITATION.cff` and `README.md`.
- [ ] Deposit `manuscript-working-paper.pdf` on Zenodo (`describes` → `10.5281/zenodo.24745495`), OSF Preprints / SocArXiv, and SSRN.
- [ ] Add reciprocal `isDescribedBy` link on the Zenodo dataset record.
- [ ] Submit `manuscript-rdj.docx` (+ `manuscript-rdj.pdf` + 366-DPI figures) to RDJ at `https://researchdatajournal.org/`.
- [ ] Link both the Zenodo dataset DOI (`10.5281/zenodo.24745495`) and the Paper 1 preprint DOI inside ORCID (`0009-0006-5709-4716`) Works so Google Scholar, OpenAlex, and Crossref/DataCite resolve the full author graph automatically.
