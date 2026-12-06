# Paper 1 Zero-Budget (`$0 APC`) Multi-Track Submission Pack (`v2026.12.6`)

> **Paper Title:** *A Harmonized Relational Cross-State Dataset of U.S. Workers' Compensation Statutory Schedules, Commercial Surety Mandates, BLS QCEW Wages, and OSHA Injury Incidence (2019–2026)*  
> **Author:** Shuo Yang (ORCID: `0009-0006-5709-4716`), Independent Researcher & Managing Editor, CompBond Research Desk, Prepflora Ltd (UK Company No. `17274007`)  
> **Dataset Concept DOI:** `10.5281/zenodo.24745495` · **Release `v2026.12.6` Version DOI:** `10.5281/zenodo.24890049`  
> **Total Publication Cost:** **`$0.00` (100% Diamond OA + Free Preprint Archives)**

---

## Track 1: *Research Data Journal for the Humanities and Social Sciences* (RDJ · Diamond OA, `$0 APC`)

- **Submission Portal:** `https://researchdatajournal.org/` (or Brill / Openjournals.nl OJS portal linked from RDJ Author Guidelines)
- **Files to Upload:**
  - Manuscript PDF: `manuscript-rdj.pdf` (and/or `manuscript-rdj.md` / `manuscript-rdj.tex` + `references.bib`)
  - High-Resolution Figures (300 DPI): `figures/fig1_relational_er_epistemic_architecture.png`, `figures/fig2_cross_table_validation_adequacy_dcbs.png`, `figures/fig3_missingness_cipsea_soii_coverage.png` (vector `.svg` & `.pdf` also available)
- **Word Count Compliance Check:**
  - Abstract: **170 words** (`<= 200` limit ✅)
  - Body prose (excl. tables): **1,473 words** (`<= 2,500` limit ✅)
  - Body incl. Tables 1–2 & Declarations: **2,010 words** (`<= 2,500` limit ✅)
  - Citation Style: **APA 7** ✅ (100% Crossref/official-verified DOIs & URLs)
- **Keywords (6):** `workers' compensation; commercial surety bonds; FAIR open data; BLS QCEW; occupational injury statistics; state regulatory panels`
- **JEL Codes:** `C81, G22, J28, K23`

### Ready-to-Paste RDJ Cover Letter
> Dear Editors of the *Research Data Journal for the Humanities and Social Sciences*,
>
> Please consider for publication our data paper titled *"A Harmonized Relational Cross-State Dataset of U.S. Workers' Compensation Statutory Schedules, Commercial Surety Mandates, BLS QCEW Wages, and OSHA Injury Incidence (2019–2026)"*, documenting **CompBond Open Data v2026.12.6** archived permanently at Zenodo (`https://doi.org/10.5281/zenodo.24745495`; Version `v2026.12.6`: `https://doi.org/10.5281/zenodo.24890049`) under CC BY 4.0.
>
> Empirical research on U.S. workplace injury compensation and commercial surety regulation is impeded by extreme institutional fragmentation across 50 state statutory regimes, three actuarial bureau models (35 NCCI, 11 independent bureaus, 4 monopolistic funds), and more than 150 licensing agencies. Our dataset harmonizes 11 core CSV/JSON tables (1,075 observations, 239 typed fields, 9 declared foreign keys, 22 SHA-256 verified files) under an explicit four-tier epistemic taxonomy separating official zero-API-key BLS statistical panels (Tier 1), exact-cent primary statutory schedules (Tier 2), verbatim Oregon DCBS Report 440-2083 rate rankings (Tier 3), and non-copyright heuristic benchmarks plus an atomic 1NF NAICS-to-class-code bridge (Tier 4). All 40 BLS CIPSEA privacy-suppressed construction cells and 1 SOII RSE-suppressed cell are explicitly coded `null`, and every table, statistical diagnostic, and vector figure in the manuscript reproduces end-to-end via our zero-dependency Python 3 replication script (`replicate_paper1.py`).
>
> This manuscript strictly adheres to RDJ's 2,500-word ceiling, 200-word abstract cap, and APA 7 formatting guidelines. It has not been published in another peer-reviewed journal, though a longer companion technical working paper is being deposited as a preprint on OSF Preprints, SSRN, and Zenodo to link directly to the archived dataset. Full competing-interests disclosure is included in the Declarations section.
>
> Thank you for your time and consideration.
>
> Sincerely,  
> Shuo Yang (ORCID: 0009-0006-5709-4716)  
> CompBond Research Desk, Prepflora Ltd (London, UK)  
> research@compbond.com

---

## Track 2: OSF Preprints / SocArXiv (`$0` · Instant Preprint DOI + Google Scholar / OpenAlex Indexing)

- **Portal:** `https://osf.io/preprints/socarxiv` (or OSF Preprints general social sciences)
- **File to Upload:** `manuscript-working-paper.pdf`
- **License:** CC BY 4.0 International
- **Subjects:** `Social and Behavioral Sciences > Economics > Labor Economics`; `Law > Administrative Law`; `Public Policy > Social Policy`
- **Supplemental Project Link:** `https://github.com/compbond/compbond-open-data` and `https://doi.org/10.5281/zenodo.24745495`
- **Abstract:** Copy the Abstract from `manuscript-working-paper.md`.

---

## Track 3: SSRN (`$0` · Risk Management & Insurance + Law & Economics Distribution)

- **Portal:** `https://hq.ssrn.com/`
- **File to Upload:** `manuscript-working-paper.pdf`
- **Target eJournals (select during submission):**
  1. *Risk Management & Insurance eJournal*
  2. *Labor: Personnel Economics, Compensation & Benefits eJournal*
  3. *Law & Economics: Public Law & Regulation eJournal*
  4. *Econometrics: Data Collection & Data Estimation Methodology eJournal*
- **JEL Classifications:** `C81`, `G22`, `J28`, `J31`, `K23`, `L51`
- **Author Affiliation Entry:** `Prepflora Ltd - CompBond Research Desk` (Independent Researcher; link ORCID `0009-0006-5709-4716`)

---

## Track 4: Zenodo Preprint Deposit (`$0` · Bidirectional `isDescribedBy` / `describes` Link)

- **Portal:** `https://zenodo.org/uploads/new`
- **Upload Type:** `Publication` → `Working paper`
- **File to Upload:** `manuscript-working-paper.pdf`
- **Related Identifiers (CRITICAL for DataCite Citation Graph):**
  - `10.5281/zenodo.24745495` → Relation: **`describes`** (Resource type: `Dataset`)
  - `10.5281/zenodo.24890049` → Relation: **`describes`** (Resource type: `Dataset`)
  - `https://github.com/compbond/compbond-open-data` → Relation: **`isSupplementedBy`** (Resource type: `Software`)
- **Post-Minting Back-Link:** Once Zenodo mints the Working Paper DOI (e.g., `10.5281/zenodo.XXXXXXXX`), add it to the Dataset record (`10.5281/zenodo.24890049`) with Relation **`isDescribedBy`** (Resource type: `Publication`).

---

## Post-Submission Authority Graph Sync Checklist

Once your first Preprint DOI (OSF / Zenodo) and SSRN Abstract ID are live:
1. **ORCID Works (`0009-0006-5709-4716`):** Verify Zenodo & OSF auto-push via DataCite/Crossref; manually add the SSRN Working Paper entry if not auto-synced.
2. **Google Scholar Profile:** Create/verify `Shuo Yang` scholar profile and confirm both the Dataset (`10.5281/zenodo.24745495`) and Paper 1 Working Paper appear cleanly.
3. **CompBond Website JSON-LD Sync:** Add the Paper 1 Preprint DOI + SSRN URL to `compbond/src/config/site.ts`, `/authors/shuoyang`, and `/open-data` (`ScholarlyArticle` / `Dataset.isBasedOn` / `citation`).
