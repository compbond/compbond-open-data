#!/usr/bin/env python3
"""
Academic Typesetting Compiler for Sister Paper B (PDF, Pure-ASCII APA 7 LaTeX, ISO 29500 DOCX)
==============================================================================================
Reuses the zero-dependency tri-format engine from Companion Paper A (`build_pdfs_paper4.py`)
to compile `manuscript-paper5.md` into:
  1. `manuscript-paper5.pdf`  — Journal-ready Booktabs PDF (0 raw-LaTeX, 0 stray-$ leaks)
  2. `manuscript-paper5.tex`  — Pure 7-bit ASCII APA 7 (`biblatex`) LaTeX (1:1 BibTeX parity)
  3. `manuscript-paper5.docx` — Native ISO/IEC 29500-1 OpenXML Word submission file
"""

from __future__ import annotations

import sys
from pathlib import Path

PAPER5_DIR = Path(__file__).resolve().parent
PAPER4_DIR = PAPER5_DIR.parent / "paper4-surety-asymmetry"
sys.path.insert(0, str(PAPER4_DIR))
sys.path.insert(0, str(PAPER5_DIR))

import build_pdfs_paper4 as bp4  # noqa: E402
import generate_tables_paper5 as gt5  # noqa: E402

# Point shared compiler root cleanly to Sister Paper B directory
bp4.PAPER_DIR = PAPER5_DIR

# Prepend Paper B's exact citation mappings (longest-first)
PAPER5_CITES = [
    ("(Shavell, 1984, 1986, 2005; Polinsky & Shavell, 2000; Pitchford, 1995; Boyd, 2002; Ben-Shahar & Logue, 2012)",
     r"\parencite{shavell1984liability,shavell1986judgment,shavell2005minimum,polinsky2000enforcement,pitchford1995lender,boyd2002financial,benshahar2012outsourcing}"),
    ("(Stigler, 1971; Peltzman, 1976; Kleiner, 2000, 2006; Djankov et al., 2002; Glaeser & Shleifer, 2003)",
     r"\parencite{stigler1971regulation,peltzman1976regulation,kleiner2000licensing,kleiner2006licensing,djankov2002entry,glaeser2003regulatory}"),
    ("(Squire, 2017; National Conference of State Legislatures, 2024; $\\rho = -0.364$, $p = 0.0093$)",
     r"(\cite{squire2017index,ncsl2024legislatures}; $\rho = -0.364$, $p = 0.0093$)"),
    ("($\\lambda_{\\text{tax}} = 1.30$; Ballard, Shoven, & Whalley, 1985)",
     r"($\lambda_{\text{tax}} = 1.30$; \cite{ballard1985mcpf})"),
    ("($\\lambda_{\\text{tax}} \\in [1.15, 1.35]$; Ballard, Shoven, & Whalley, 1985)",
     r"($\lambda_{\text{tax}} \in [1.15, 1.35]$; \cite{ballard1985mcpf})"),
    ("(MacKinnon & White, 1985)", r"\parencite{mackinnon1985hc3}"),
    ("Freedman–Lane (1983)", r"\textcite{freedman1983nonstochastic}"),
    ("(`CMVRC`, 2025)", r"(\texttt{CMVRC}, \citeyear{cmvrc2025report})"),
    ("(`MVDB`, 2024)", r"(\texttt{MVDB}, \citeyear{vamvdb2024mvtrf})"),
    ("California's Consumer Motor Vehicle Recovery Corporation (`CMVRC`, 2025)",
     r"California's \textcite{cmvrc2025report} (\texttt{CMVRC})"),
    ("Virginia's Motor Vehicle Dealer Board (`MVDB`, 2024)",
     r"Virginia's \textcite{vamvdb2024mvtrf} (\texttt{MVDB})"),
    ("Tax Foundation (2026)", r"\textcite{taxfoundation2026sales}"),
    ("FHFA (2026)", r"\textcite{fhfa2026hpi}"),
    ("NCSL (2024)", r"\textcite{ncsl2024legislatures}"),
    ("Squire (2017)", r"\textcite{squire2017index}"),
    ("Census CBP (2023)", r"\textcite{census2025cbp}"),
    ("CA CMVRC (2025)", r"\textcite{cmvrc2025report}"),
    ("VA MVDB (2024)", r"\textcite{vamvdb2024mvtrf}"),
    ("(CA CMVRC, 2025)", r"\parencite{cmvrc2025report}"),
    ("(VA MVDB, 2024)", r"\parencite{vamvdb2024mvtrf}"),
]
bp4.CITE_MAP = PAPER5_CITES + bp4.CITE_MAP


def main() -> None:
    gt5.inject_tables_into_manuscript()
    gt5.verify_zero_drift()
    chrome = bp4.find_chrome()
    bp4.md_to_apa7_tex(PAPER5_DIR / "manuscript-paper5.md", PAPER5_DIR / "manuscript-paper5.tex")
    bp4.compile_pdf(
        chrome,
        "manuscript-paper5.md",
        "manuscript-paper5.pdf",
        "Yang (2026) · Political Economy & Optimal Architecture of Statutory Surety",
        "LAW, ECONOMICS & REGULATORY ARCHITECTURE · COMPBOND RESEARCH PROGRAM",
    )
    bp4.build_paper4_docx(PAPER5_DIR / "manuscript-paper5.md", PAPER5_DIR / "manuscript-paper5.docx")


if __name__ == "__main__":
    main()
