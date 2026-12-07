# CompBond Paper 1 — Academic Submission & Archival Pack (`v2026.12.7`)

All fields below are synchronized directly with `outputs/paper1_metrics.json` (release `v2026.12.7`, CompBond Schema `2.3.0`), `manuscript-rdj.{docx,pdf,tex,md}`, and `manuscript-working-paper.{pdf,tex,md}`.

---

## 1. Release Archival Status (Published & Verified Live)

1. **GitHub Release `v2026.12.7`:** Published (`https://github.com/compbond/compbond-open-data/releases/tag/v2026.12.7`, anchored at commit `5101947`).
2. **Zenodo Permanent DOIs (Verified HTTP 200 Live):**
   - **Concept DOI (always resolves to latest release):** [`10.5281/zenodo.24745495`](https://doi.org/10.5281/zenodo.24745495) → redirects to `https://zenodo.org/records/24917465`
   - **Release `v2026.12.7` Version DOI:** [`10.5281/zenodo.24917465`](https://doi.org/10.5281/zenodo.24917465) (recorded in `CITATION.cff`, `README.md`, `CHANGELOG.md`, `references.bib`, and both Paper 1 manuscripts).

---

## 2. Primary Peer-Reviewed Journal: *Research Data Journal for the Humanities and Social Sciences* (RDJ)

- **Publisher / Platform:** International Institute of Social History (IISH / IISG) & Data Archiving and Networked Services (DANS) via **Openjournals.nl** — `https://researchdatajournal.org/`
- **Business Model:** Diamond Open Access (**$0 APC** for authors and readers; CC BY 4.0)
- **Manuscript Files to Upload:**
  - Primary submission file (editable manuscript per RDJ author guidelines): `manuscript-rdj.docx`
  - Reference typeset PDF (7 pages): `manuscript-rdj.pdf`
  - Synchronized APA 7 LaTeX source & BibTeX (22/22 verified keys): `manuscript-rdj.tex`, `references.bib`
  - High-resolution figures (366-DPI PNG + lossless SVG/PDF): `figures/fig1_*.{png,svg,pdf}`, `figures/fig2_*.{png,svg,pdf}`, `figures/fig3_*.{png,svg,pdf}`
- **Compliance Verification:**
  - Abstract: **174 words** (limit: ≤ 200 words)
  - Entire manuscript excl. References: **2,445 words** in `.docx` (`2,027` prose + `418` table words; **2,445 words** in Markdown excl. table delimiters; limit: ≤ 2,500 words)
  - Citation style: **APA 7** (`biblatex` `style=apa` in `.tex`, 22/22 verified references; APA 7 hanging indent in `.docx` and `.pdf`)
  - Keywords (6; limit 2–8): `workers' compensation; commercial surety bonds; financial responsibility; FAIR open data; BLS QCEW; occupational injury statistics`
  - Repository DOI: Concept DOI `https://doi.org/10.5281/zenodo.24745495` · v2026.12.7 Version DOI `https://doi.org/10.5281/zenodo.24917465` (permanently archived on Zenodo, open CC BY 4.0 data / MIT code)

### Ready-to-Paste RDJ Cover Letter

> Dear Editors of the *Research Data Journal for the Humanities and Social Sciences*,
>
> Please find enclosed our Data Paper manuscript entitled *"A Relational Dataset of U.S. State Workers' Compensation Statutes, Commercial Surety Mandates, BLS QCEW Wages, and National Industry Injury Rates (2019–2026)"* for consideration in *RDJ*.
>
> The manuscript documents **CompBond Open Data v2026.12.7** (CompBond Schema 2.3.0), permanently archived on Zenodo (Concept DOI: `https://doi.org/10.5281/zenodo.24745495`; Release v2026.12.7 Version DOI: `https://doi.org/10.5281/zenodo.24917465`) and mirrored on GitHub (`https://github.com/compbond/compbond-open-data`) under a dual license: CC BY 4.0 for the relational data compilation, schemas, derived indicators, documentation, and Tier 4 tables (explicitly noting that underlying U.S. federal statistics, enacted statutes, and Oregon agency reports reside in the public domain), and the MIT License for all open-source collectors, validators, and replication scripts.
>
> Framed around mandated financial-responsibility and statutory risk-transfer regimes addressing asymmetric information and the judgment-proof problem (Shavell, 1986), the release spans 11 core CSV/JSON tables (1,075 observations, 239 typed fields, 9 declared foreign keys, 11 Draft 2020-12 JSON Schemas, Frictionless Data Package v2 metadata, and 22 SHA-256 verified files) organized under a four-tier epistemic taxonomy separating (i) Tier 1 official U.S. BLS QCEW and national 46-NAICS SOII series rebuilt via zero-API-key Node.js collectors, (ii) Tier 2 primary 2026 statutory schedules with exact-cent `52/12` monthly-to-weekly caps, 5-spendable vs. 45-gross wage-base coding (reflecting Rhode Island's January 1, 2022 repeal under R.I. Gen. Laws § 28-33-17), and audited commercial surety bounds, (iii) Tier 3 verbatim Oregon DCBS CY 2024 constant-mix rankings (Report 440-2083), and (iv) Tier 4 author-curated editorial class-code priors plus an atomic 1NF 46-pair NAICS-to-class-code bridge. The paper transparently documents two-sided quarterly BLS QCEW wage seasonality (Q1 bonus spikes vs. Q2 seasonal under-measurement), cap-binding thresholds relative to 1972 National Commission Recommendation R3.8, size-dependent CIPSEA selection across all 40 `null`-encoded construction cells, and silent inner-join bridge attrition (30.2% unmapped leaf industries; 58.1% drop under `direct_trade_match`). Every table, statistical test, and vector figure reproduces end-to-end via Python 3 standard library (`replicate_paper1.py`).
>
> This manuscript is original, has not been published in a peer-reviewed journal, and is not under consideration elsewhere (a companion extended working paper is deposited as an open preprint on Zenodo/OSF/SSRN). All competing interests are fully disclosed: the author founded Prepflora Ltd (UK Company No. 17274007), which operates CompBond (`compbond.com`); all Tier 1–3 records derive exclusively from public `.gov`/`.gov.uk` sources and BLS open APIs with zero proprietary carrier or copyrighted NCCI manual data.
>
> Sincerely,  
> Shuo Yang (ORCID: 0009-0006-5709-4716)  
> Independent Researcher & Managing Editor, CompBond Research Desk, Prepflora Ltd, London, United Kingdom  
> research@compbond.com

---

## 3. Working Paper & Preprint Deposit (Zenodo, OSF Preprints / SocArXiv, SSRN — $0)

Upload **`manuscript-working-paper.pdf`** (17 pages, full methodology, 6 Booktabs tables including Appendices A–B, 3 vector figures, 22 APA 7 references, and Python/R/DuckDB reproduction recipes):

### 3.1 Zenodo Working Paper Deposit (Bidirectional DOI Linking)
- **Upload Type:** `Publication` → `Working paper`
- **File:** `manuscript-working-paper.pdf`
- **Title:** `A Relational Dataset of U.S. State Workers' Compensation Statutes, Commercial Surety Mandates, BLS QCEW Wages, and National Industry Injury Rates (2019–2026)`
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

- [x] Publish GitHub Release `v2026.12.7`, verify `https://doi.org/10.5281/zenodo.24745495` resolves to `https://zenodo.org/records/24917465`, and record Version DOI `10.5281/zenodo.24917465` in `CITATION.cff`, `README.md`, `CHANGELOG.md`, and Paper 1 manuscripts.
- [ ] Deposit `manuscript-working-paper.pdf` on Zenodo (`describes` → `10.5281/zenodo.24745495`), OSF Preprints / SocArXiv, and SSRN.
- [ ] Add reciprocal `isDescribedBy` link on the Zenodo dataset record.
- [ ] Submit `manuscript-rdj.docx` (+ `manuscript-rdj.pdf` + 366-DPI figures) to RDJ at `https://researchdatajournal.org/`.
- [ ] Link both the Zenodo dataset DOI (`10.5281/zenodo.24745495`) and the Paper 1 preprint DOI inside ORCID (`0009-0006-5709-4716`) Works so Google Scholar, OpenAlex, and Crossref/DataCite resolve the full author graph automatically.
