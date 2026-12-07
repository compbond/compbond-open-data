#!/usr/bin/env python3
"""
Academic Typesetting Compiler for CompBond Paper 1 (PDF, APA 7 LaTeX, RDJ DOCX)
===============================================================================
Single-source-of-truth compiler that transforms `manuscript-rdj.md` and
`manuscript-working-paper.md` into:
  1. Journal-ready typeset PDFs (`manuscript-rdj.pdf`, `manuscript-working-paper.pdf`)
     with Booktabs three-line tables, APA 7 hanging-indent bibliography, typographic
     math, running headers, page numbers, and lossless embedded vector SVGs.
  2. 100%-parity, pure 7-bit ASCII, true APA 7 (`biblatex` `style=apa`) LaTeX sources
     (`manuscript-rdj.tex`, `manuscript-working-paper.tex`) synchronized with
     `references.bib` and `figures/fig*.pdf`.
  3. Native OpenXML Word submission file (`manuscript-rdj.docx`) formatted per RDJ /
     Openjournals.nl author guidelines with embedded 366-DPI PNG figures, Booktabs
     tables, and APA 7 hanging-indent references.

Requirements: Python 3.9+ standard library only (+ Google Chrome for PDF output).
License: MIT License.
"""

from __future__ import annotations

import html
import re
import shutil
import struct
import subprocess
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from xml.sax.saxutils import escape as xml_escape

PAPER_DIR = Path(__file__).resolve().parent


def find_chrome() -> str:
    candidates = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
    ]
    for c in candidates:
        if c and Path(c).exists():
            return str(c)
    raise RuntimeError("Google Chrome / Chromium not found for PDF rendering.")


# ---------------------------------------------------------------------------
# 1. HTML / PDF Typesetter
# ---------------------------------------------------------------------------

def render_math_expr(expr: str) -> str:
    """Convert clean LaTeX inline/display math expressions into typographic HTML."""
    s = expr.strip()
    has_frac = r"\frac" in s
    s = re.sub(r"\\operatorname\{([^}]+)\}", r'<span class="math-op">\1</span>', s)
    s = re.sub(r"\\text\{([^}]+)\}", r'<span class="math-rm">\1</span>', s)
    s = s.replace(r"\hat{\beta}", "<i>&beta;&#770;</i>")
    s = re.sub(
        r"\\frac\{([^}]+)\}\{([^}]+)\}",
        r'<span class="math-frac"><span class="num">\1</span><span class="den">\2</span></span>',
        s,
    )
    if has_frac:
        s = s.replace(r"\left(", '<span class="math-bigp">(</span>').replace(r"\right)", '<span class="math-bigp">)</span>')
    else:
        s = s.replace(r"\left(", "(").replace(r"\right)", ")")
    s = s.replace(r"\!", "").replace(r"\,", "&thinsp;")
    s = re.sub(r"\s*\\times\s*", " &times; ", s)
    replacements = [
        (r"\div", "&divide;"),
        (r"\le", "&le;"),
        (r"\ge", "&ge;"),
        (r"\beta", "<i>&beta;</i>"),
        (r"\rho", "<i>&rho;</i>"),
        (r"\mu", "<i>&mu;</i>"),
        (r"\dots", "&hellip;"),
        (r"\$", "$"),
    ]
    for k, v in replacements:
        s = s.replace(k, v)
    s = re.sub(r"_\{([^}]+)\}", r"<sub>\1</sub>", s)
    s = re.sub(r"\^\{([^}]+)\}", lambda m: "<sup>" + m.group(1).replace("-", "&minus;") + "</sup>", s)
    s = re.sub(r"_([A-Za-z0-9]+)", r"<sub>\1</sub>", s)
    s = re.sub(r"\^(-?[0-9]+)", lambda m: "<sup>" + m.group(1).replace("-", "&minus;") + "</sup>", s)
    parts = re.split(r"(<[^>]+>|&[a-zA-Z0-9#]+;)", s)
    out = []
    for p in parts:
        if p.startswith("<") or p.startswith("&"):
            out.append(p)
        else:
            p = re.sub(r"\b(n|r|R|t|p|U|z|H|N|SE)\b", r"<i>\1</i>", p)
            # True typographic minus sign for numeric/symbolic negatives
            p = re.sub(r"(^|[\s=(])-(?=[0-9])", r"\1&minus;", p)
            out.append(p)
    return '<span class="math">' + "".join(out) + "</span>"


def inline_md(text: str, soft_break_code: bool = False) -> str:
    """Convert inline markdown + LaTeX math + links + code to clean HTML."""
    code_slots: List[str] = []

    def _code(m: re.Match[str]) -> str:
        esc_code = html.escape(m.group(1))
        if soft_break_code:
            esc_code = esc_code.replace("_", "_<wbr>")
        code_slots.append(f"<code>{esc_code}</code>")
        return f"\x00CODE{len(code_slots)-1}\x00"

    t = re.sub(r"`([^`]+)`", _code, text)

    math_slots: List[str] = []

    def _math(m: re.Match[str]) -> str:
        math_slots.append(render_math_expr(m.group(1)))
        return f"\x00MATH{len(math_slots)-1}\x00"

    # Match inline math spans; negative lookahead (?![0-9\s]) guarantees currency like $15k or $1,297.00 NEVER opens a math span
    t = re.sub(r"(?<!\\)\$(?![0-9\s])((?:[A-Za-z])|(?:\\\$|[^$\n])*?(?:[\\=_^<>]|\\times|\\beta|\\rho|\\div)(?:\\\$|[^$\n])*?)\$", _math, t)

    t = html.escape(t)
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r'<a href="\2">\1</a>', t)
    t = re.sub(r"(?<!href=\")(?<!>)(https?://[^\s<)]+)", r'<a href="\1">\1</a>', t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"\*(.+?)\*", r"<em>\1</em>", t)
    # Use true typographic minus sign for negative decimals in prose (outside URLs/tags)
    t = re.sub(r"(?<=[\s=(])-(?=[0-9]+\.[0-9])", "&minus;", t)
    # Prevent hyphenation of proper name CompBond (outside HTML tags)
    t = "".join(
        seg if seg.startswith("<") else seg.replace("CompBond", '<span class="nowrap">CompBond</span>')
        for seg in re.split(r"(<[^>]+>)", t)
    )

    for i, mhtml in enumerate(math_slots):
        t = t.replace(f"\x00MATH{i}\x00", mhtml)
    for i, chtml in enumerate(code_slots):
        t = t.replace(f"\x00CODE{i}\x00", chtml)
    return t


def md_to_academic_html(
    md_path: Path,
    running_title: str,
    header_kicker: str,
    compact_rdj: bool = False,
) -> str:
    lines = md_path.read_text(encoding="utf-8").splitlines()
    title = ""
    meta_lines: List[str] = []
    body_blocks: List[str] = []

    i = 0
    while i < len(lines):
        ln = lines[i].strip()
        if ln.startswith("# ") and not title:
            title = ln[2:].strip()
            i += 1
            continue
        if ln == "---":
            i += 1
            break
        if ln:
            meta_lines.append(ln)
        i += 1

    in_references = False
    in_abstract = False
    in_declarations = False
    decl_blocks: List[str] = []
    abstract_paras: List[str] = []
    abstract_meta: List[str] = []

    def flush_abstract() -> None:
        nonlocal in_abstract
        if not in_abstract:
            return
        in_abstract = False
        body_blocks.append(
            '<section class="abstract-box">'
            '<div class="abstract-title">Abstract</div>'
            + "".join(f"<p>{inline_md(p)}</p>" for p in abstract_paras)
            + "".join(f'<p class="abstract-meta">{inline_md(m)}</p>' for m in abstract_meta)
            + "</section>"
        )

    def flush_declarations() -> None:
        nonlocal in_declarations
        if not in_declarations:
            return
        in_declarations = False
        body_blocks.append('<section class="declarations-block">' + "".join(decl_blocks) + "</section>")
        decl_blocks.clear()

    def emit(block: str) -> None:
        if in_declarations:
            decl_blocks.append(block)
        else:
            body_blocks.append(block)

    while i < len(lines):
        raw = lines[i]
        s = raw.strip()
        if not s or s == "---":
            i += 1
            continue

        if s.startswith("$$") and s.endswith("$$") and len(s) > 4:
            emit(f'<div class="eq-block">{render_math_expr(s[2:-2].strip())}</div>')
            i += 1
            continue

        if s.startswith("## "):
            flush_abstract()
            flush_declarations()
            h = s[3:].strip()
            hl = h.lower()
            if hl == "abstract":
                in_abstract = True
                i += 1
                continue
            if hl == "declarations":
                in_declarations = True
                emit(f"<h2>{inline_md(h)}</h2>")
                i += 1
                continue
            in_references = hl == "references"
            if in_references:
                cls = ' class="ref-heading"'
            elif hl.startswith("appendix b"):
                cls = ' class="page-break-before"'
            else:
                cls = ""
            emit(f"<h2{cls}>{inline_md(h)}</h2>")
            i += 1
            continue
        if s.startswith("### "):
            flush_abstract()
            emit(f"<h3>{inline_md(s[4:].strip())}</h3>")
            i += 1
            continue

        if in_abstract:
            if s.startswith("**Keywords:") or s.startswith("**JEL"):
                abstract_meta.append(s)
            else:
                abstract_paras.append(s)
            i += 1
            continue

        if s.startswith("```"):
            lang = s[3:].strip()
            code_lines: List[str] = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            emit(
                f'<pre class="code-block" data-lang="{html.escape(lang)}"><code>{html.escape(chr(10).join(code_lines))}</code></pre>'
            )
            continue

        m_img = re.match(r"^!\[(.*?)\]\((.*?)\)$", s)
        if m_img:
            cap, rel_img = m_img.group(1), m_img.group(2)
            img_path = (PAPER_DIR / rel_img).resolve()
            svg_cand = img_path.with_suffix(".svg")
            if svg_cand.exists():
                svg_markup = svg_cand.read_text(encoding="utf-8")
                svg_markup = re.sub(r"<\?xml[^>]*\?>", "", svg_markup).strip()
                media_html = f'<div class="fig-svg">{svg_markup}</div>'
            else:
                media_html = f'<img src="{img_path.as_uri()}" alt="{html.escape(cap)}" />'
            emit(
                f'<figure class="academic-figure">{media_html}'
                f"<figcaption>{inline_md(cap)}</figcaption></figure>"
            )
            i += 1
            continue

        if s.startswith("|") and i + 1 < len(lines) and lines[i + 1].strip().startswith("|"):
            tbl_lines = [s]
            i += 1
            while i < len(lines) and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i].strip())
                i += 1
            caption_html = ""
            j = i
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines) and lines[j].strip().startswith("*Table "):
                caption_html = inline_md(lines[j].strip().strip("*"))
                i = j + 1

            headers = [c.strip() for c in tbl_lines[0].strip("|").split("|")]
            aligns_raw = [c.strip() for c in tbl_lines[1].strip("|").split("|")]
            aligns = []
            for a in aligns_raw:
                if a.endswith(":") and not a.startswith(":"):
                    aligns.append("right")
                elif a.startswith(":") and a.endswith(":"):
                    aligns.append("center")
                else:
                    aligns.append("left")

            nowrap_headers = {"tier", "epistemic tier", "rows", "cols", "fks", "states", "n", "fk", "period", "period type", "year", "metadata field"}
            col_nowrap = [
                (re.sub(r"[*_`]", "", h).strip().lower() in nowrap_headers) or (aligns[idx] == "right")
                for idx, h in enumerate(headers)
            ]
            nw_attr = ' class="nowrap"'

            thead = "<tr>" + "".join(
                f'<th style="text-align:{aligns[idx]}">{inline_md(h, soft_break_code=False)}</th>'
                for idx, h in enumerate(headers)
            ) + "</tr>"
            tbody_rows = []
            for rln in tbl_lines[2:]:
                cells = [c.strip() for c in rln.strip("|").split("|")]
                is_total = any("Total" in c or "All 50" in c for c in cells[:1])
                is_summary = any("States ≥ 100%" in c for c in cells[:1])
                tr_cls = ' class="total-row"' if is_total else (' class="summary-row"' if is_summary else "")
                tbody_rows.append(
                    f"<tr{tr_cls}>"
                    + "".join(
                        f'<td style="text-align:{aligns[idx] if idx < len(aligns) else "left"}"{nw_attr if (idx < len(col_nowrap) and col_nowrap[idx]) else ""}>{inline_md(c, soft_break_code=False)}</td>'
                        for idx, c in enumerate(cells)
                    )
                    + "</tr>"
                )
            cap_tag = f'<div class="table-caption">{caption_html}</div>' if caption_html else ""
            emit(
                f'<div class="table-wrap">{cap_tag}'
                f'<table class="booktabs"><thead>{thead}</thead><tbody>{"".join(tbody_rows)}</tbody></table></div>'
            )
            continue

        if s.startswith("- "):
            items = []
            while i < len(lines) and lines[i].strip().startswith("- "):
                segs: List[str] = [inline_md(lines[i].strip()[2:].strip())]
                i += 1
                while i < len(lines) and lines[i].startswith("   ") and lines[i].strip() and not lines[i].strip().startswith("- "):
                    cont = lines[i].strip()
                    if cont.startswith("$$") and cont.endswith("$$"):
                        segs.append(f'<div class="eq-block">{render_math_expr(cont[2:-2])}</div>')
                    else:
                        segs.append(" " + inline_md(cont))
                    i += 1
                items.append(f"<li>{''.join(segs)}</li>")
            emit("<ul>" + "".join(items) + "</ul>")
            continue

        if re.match(r"^\d+\.\s+", s):
            items = []
            while i < len(lines) and re.match(r"^\d+\.\s+", lines[i].strip()):
                segs = [inline_md(re.sub(r"^\d+\.\s+", "", lines[i].strip()))]
                i += 1
                while i < len(lines) and lines[i].startswith("   ") and lines[i].strip() and not re.match(r"^\d+\.\s+", lines[i].strip()):
                    cont = lines[i].strip()
                    if cont.startswith("$$") and cont.endswith("$$"):
                        segs.append(f'<div class="eq-block">{render_math_expr(cont[2:-2])}</div>')
                    else:
                        segs.append(" " + inline_md(cont))
                    i += 1
                items.append(f"<li>{''.join(segs)}</li>")
            emit("<ol>" + "".join(items) + "</ol>")
            continue

        if in_references:
            emit(f'<p class="ref-item">{inline_md(s)}</p>')
        else:
            j_next = i + 1
            while j_next < len(lines) and not lines[j_next].strip():
                j_next += 1
            next_s = lines[j_next].strip() if j_next < len(lines) else ""
            is_code_label = next_s.startswith("```") and len(s) < 120
            is_lead_in = (
                is_code_label
                or (len(s) < 225 and s.endswith(":"))
                or (len(s) < 175 and (next_s.startswith("![") or next_s.startswith("### ") or next_s.startswith("|")))
            )
            p_cls = ' class="code-label"' if is_code_label else (' class="lead-in"' if is_lead_in else "")
            emit(f"<p{p_cls}>{inline_md(s)}</p>")
        i += 1

    flush_abstract()
    flush_declarations()

    meta_html = "".join(f'<div class="meta-line">{inline_md(m)}</div>' for m in meta_lines)
    # Keep year ranges like (2019–2026) unbroken on a single line in the title
    title_html = re.sub(
        r"(\(\d{4}[–-]\d{4}\))",
        r'<span class="nowrap">\1</span>',
        inline_md(title),
    )
    # Slightly tighter typography for RDJ so all 22 APA 7 references fit cleanly on 7 balanced pages (zero orphan page 8)
    margin_in = "0.68in" if compact_rdj else "0.70in"
    body_pt = "9.15pt" if compact_rdj else "9.45pt"
    body_lh = "1.36" if compact_rdj else "1.40"
    fig_max_w = "94%" if compact_rdj else "98%"
    ref_pt = "7.9pt" if compact_rdj else "7.55pt"
    ref_lh = "1.23" if compact_rdj else "1.19"
    ref_mb = "2.0pt" if compact_rdj else "1.4pt"
    decl_pt = "9.0pt" if compact_rdj else "8.65pt"
    decl_lh = "1.34" if compact_rdj else "1.30"

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>{html.escape(title)}</title>
<style>
  @page {{
    size: letter;
    margin: {margin_in};
    @top-left {{
      content: "{html.escape(running_title)}";
      font-family: -apple-system, "Helvetica Neue", Arial, sans-serif;
      font-size: 7.4pt;
      color: #5A6577;
      letter-spacing: 0.03em;
    }}
    @top-right {{
      content: "DOI: 10.5281/zenodo.24745495";
      font-family: "SFMono-Regular", Menlo, monospace;
      font-size: 7.2pt;
      color: #5A6577;
    }}
    @bottom-center {{
      content: counter(page);
      font-family: Georgia, "Times New Roman", serif;
      font-size: 8.8pt;
      color: #2D3748;
    }}
  }}
  @page :first {{
    @top-left {{ content: none; }}
    @top-right {{ content: none; }}
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: Georgia, "Times New Roman", Times, serif;
    font-size: {body_pt};
    line-height: {body_lh};
    color: #1A202C;
    margin: 0;
    padding: 0;
    text-align: justify;
    hyphens: auto;
    orphans: 3;
    widows: 3;
  }}
  .title-block {{
    border-top: 2.2pt solid #14263C;
    border-bottom: 0.9pt solid #D4CFC4;
    padding: 8pt 0 8pt 0;
    margin-bottom: 10pt;
    text-align: left;
  }}
  .header-kicker {{
    font-family: -apple-system, "Helvetica Neue", Arial, sans-serif;
    font-size: 7.5pt;
    font-weight: 700;
    letter-spacing: 0.09em;
    text-transform: uppercase;
    color: #0F6A57;
    margin-bottom: 4pt;
  }}
  h1 {{
    font-family: Georgia, "Times New Roman", serif;
    font-size: 15.2pt;
    line-height: 1.22;
    font-weight: 700;
    color: #14263C;
    margin: 0 0 6pt 0;
    text-align: left;
  }}
  .meta-line {{
    font-family: -apple-system, "Helvetica Neue", Arial, sans-serif;
    font-size: 8.2pt;
    line-height: 1.36;
    color: #2D3748;
    margin: 1pt 0;
  }}
  .abstract-box {{
    background: #FAF9F6;
    border-left: 2.4pt solid #14263C;
    border-top: 0.6pt solid #E2DED5;
    border-right: 0.6pt solid #E2DED5;
    border-bottom: 0.6pt solid #E2DED5;
    padding: 8.5pt 11pt;
    margin: 0 0 11pt 0;
  }}
  .abstract-title {{
    font-family: -apple-system, "Helvetica Neue", Arial, sans-serif;
    font-size: 8.0pt;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #14263C;
    margin-bottom: 3pt;
  }}
  .abstract-box p {{
    font-size: 8.85pt;
    line-height: 1.39;
    margin: 0 0 4pt 0;
  }}
  .abstract-box p.abstract-meta {{
    font-family: -apple-system, "Helvetica Neue", Arial, sans-serif;
    font-size: 8.0pt;
    color: #2D3748;
    margin: 2pt 0 0 0;
    text-align: left;
  }}
  h2 {{
    font-family: Georgia, "Times New Roman", serif;
    font-size: 11.8pt;
    font-weight: 700;
    color: #14263C;
    border-bottom: 0.75pt solid #D4CFC4;
    padding-bottom: 2pt;
    margin: 13pt 0 6pt 0;
    break-after: avoid;
    page-break-after: avoid;
    text-align: left;
  }}
  h2.page-break-before {{
    break-before: page;
    page-break-before: always;
    margin-top: 0;
  }}
  h3 {{
    font-family: -apple-system, "Helvetica Neue", Arial, sans-serif;
    font-size: 9.7pt;
    font-weight: 700;
    color: #14263C;
    margin: 10pt 0 3.5pt 0;
    break-after: avoid;
    page-break-after: avoid;
    text-align: left;
  }}
  p {{ margin: 0 0 6.2pt 0; }}
  p.code-label {{
    margin: 6pt 0 2.5pt 0;
    break-after: avoid;
    page-break-after: avoid;
    text-align: left;
  }}
  p.lead-in {{
    break-after: avoid;
    page-break-after: avoid;
  }}
  .nowrap {{ white-space: nowrap; }}
  .declarations-block {{
    break-inside: avoid;
    page-break-inside: avoid;
  }}
  .declarations-block p {{
    font-size: {decl_pt};
    line-height: {decl_lh};
    margin-bottom: 4pt;
    text-align: left;
  }}
  ul, ol {{
    margin: 3.5pt 0 7pt 0;
    padding-left: 17pt;
  }}
  li {{
    margin-bottom: 3.5pt;
  }}
  a {{
    color: #14263C;
    text-decoration: underline;
    text-decoration-color: #9FB0C4;
    text-underline-offset: 1.4pt;
    overflow-wrap: anywhere;
    hyphens: none;
    -webkit-hyphens: none;
  }}
  sub, sup {{
    font-size: 72%;
    line-height: 0;
    position: relative;
    vertical-align: baseline;
  }}
  sup {{ top: -0.42em; }}
  sub {{ bottom: -0.22em; }}
  /* Subtle academic monospace for genuine code/filenames only (no heavy grey pills) */
  code {{
    font-family: "SFMono-Regular", Menlo, Monaco, Consolas, monospace;
    font-size: 8.1pt;
    color: #1B3654;
    background: none;
    padding: 0;
    hyphens: none;
    -webkit-hyphens: none;
  }}
  pre.code-block {{
    font-family: "SFMono-Regular", Menlo, Monaco, Consolas, monospace;
    font-size: 7.4pt;
    line-height: 1.36;
    background: #FAF9F6;
    border: 0.7pt solid #D8D3C8;
    border-left: 2.2pt solid #0F6A57;
    padding: 6.5pt 8.5pt;
    margin: 5pt 0 8.5pt 0;
    white-space: pre-wrap;
    word-break: break-word;
    break-inside: avoid;
    text-align: left;
  }}
  pre.code-block code {{ background: none; padding: 0; font-size: 7.4pt; color: #1A202C; }}
  .table-wrap {{
    margin: 8.5pt 0 10.5pt 0;
    break-inside: avoid;
  }}
  .table-caption {{
    font-family: -apple-system, "Helvetica Neue", Arial, sans-serif;
    font-size: 8.3pt;
    font-weight: 600;
    color: #14263C;
    margin-bottom: 3.5pt;
    text-align: left;
  }}
  table.booktabs {{
    width: 100%;
    border-collapse: collapse;
    font-family: -apple-system, "Helvetica Neue", Arial, sans-serif;
    font-size: 7.7pt;
    line-height: 1.30;
    border-top: 1.5pt solid #14263C;
    border-bottom: 1.5pt solid #14263C;
  }}
  table.booktabs thead th {{
    background: #FAF9F6;
    color: #14263C;
    font-weight: 700;
    padding: 4pt 4.5pt;
    border-bottom: 0.9pt solid #14263C;
    vertical-align: bottom;
    hyphens: none;
    -webkit-hyphens: none;
  }}
  table.booktabs tbody td {{
    padding: 3.2pt 4.5pt;
    border-bottom: 0.4pt solid #E6E2D9;
    vertical-align: top;
    text-align: left;
    hyphens: none;
    -webkit-hyphens: none;
  }}
  table.booktabs td.nowrap {{
    white-space: nowrap;
  }}
  table.booktabs code {{
    white-space: nowrap;
  }}
  table.booktabs tbody tr:nth-child(even) {{ background: #FCFBFA; }}
  table.booktabs tbody tr.total-row td {{
    border-top: 0.9pt solid #14263C;
    border-bottom: none;
    background: #F4F1EA;
    font-weight: 700;
  }}
  table.booktabs tbody tr.summary-row td {{
    border-top: 0.4pt solid #D4CFC4;
    border-bottom: none;
    background: #F4F1EA;
    font-weight: 700;
  }}
  figure.academic-figure {{
    margin: 8pt 0 10pt 0;
    padding: 4.5pt 0 3.5pt 0;
    border-top: 0.6pt solid #E2DED5;
    border-bottom: 0.6pt solid #E2DED5;
    break-inside: avoid;
    text-align: center;
  }}
  figure.academic-figure .fig-svg svg,
  figure.academic-figure img {{
    width: {fig_max_w};
    height: auto;
    display: block;
    margin: 0 auto;
  }}
  figure.academic-figure figcaption {{
    font-family: -apple-system, "Helvetica Neue", Arial, sans-serif;
    font-size: 8.1pt;
    line-height: 1.35;
    color: #2D3748;
    margin-top: 4pt;
    text-align: left;
  }}
  .eq-block {{
    text-align: center;
    margin: 7pt 0;
    font-size: 9.8pt;
    break-inside: avoid;
  }}
  .math {{ font-family: Georgia, "Times New Roman", serif; }}
  .math-op, .math-rm {{ font-style: normal; font-size: 92%; }}
  .math-bigp {{
    font-family: Georgia, "Times New Roman", serif;
    font-size: 2.15em;
    font-weight: 300;
    line-height: 0.8;
    vertical-align: middle;
    margin: 0 1pt;
    color: #1A202C;
  }}
  .math-frac {{
    display: inline-flex;
    flex-direction: column;
    align-items: center;
    vertical-align: middle;
    margin: 0 2pt;
    font-size: 88%;
    line-height: 1.15;
  }}
  .math-frac .num {{ border-bottom: 0.7pt solid #1A202C; padding: 0 3pt 1pt 3pt; }}
  .math-frac .den {{ padding: 1pt 3pt 0 3pt; }}
  p.ref-item {{
    font-size: {ref_pt};
    line-height: {ref_lh};
    padding-left: 0.32in;
    text-indent: -0.32in;
    margin-bottom: {ref_mb};
    text-align: left;
    word-break: break-word;
  }}
</style>
</head>
<body>
  <header class="title-block">
    <div class="header-kicker">{html.escape(header_kicker)}</div>
    <h1>{title_html}</h1>
    {meta_html}
  </header>
  {"".join(body_blocks)}
</body>
</html>
"""


def compile_pdf(
    chrome: str,
    md_name: str,
    pdf_name: str,
    running_title: str,
    kicker: str,
    compact_rdj: bool = False,
) -> Path:
    md_path = PAPER_DIR / md_name
    pdf_path = PAPER_DIR / pdf_name
    html_text = md_to_academic_html(md_path, running_title, kicker, compact_rdj=compact_rdj)
    # Automated leak guard: fail immediately if any raw LaTeX command leaks into rendered HTML prose
    leaked = re.findall(r"\\(?:times|div|beta|rho|hat|text|operatorname|left|right|le\b|ge\b|,|!)", html_text)
    if leaked:
        raise ValueError(f"Raw LaTeX leaked into HTML for {md_name}: {leaked[:10]}")
    with tempfile.TemporaryDirectory() as td:
        hpath = Path(td) / "paper.html"
        hpath.write_text(html_text, encoding="utf-8")
        subprocess.run(
            [
                chrome,
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                "--no-pdf-header-footer",
                f"--print-to-pdf={pdf_path}",
                hpath.as_uri(),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    kb = pdf_path.stat().st_size / 1024.0
    print(f"Built {pdf_name} ({kb:.1f} KB)")
    return pdf_path


# ---------------------------------------------------------------------------
# 2. Pure 7-bit ASCII APA 7 (biblatex) LaTeX Compiler (100% MD Parity)
# ---------------------------------------------------------------------------

# Author-year citation text -> verified references.bib key map (22 entries)
CITE_MAP: List[Tuple[str, str]] = [
    ("(Bronchetti & McInerney, 2012; Gruber & Krueger, 1991; Guo & Burton, 2010; Krueger, 1990; Meyer et al., 1995)", r"\parencite{bronchetti2012revisiting,gruber1991incidence,guo2010workers,krueger1990incentive,meyer1995duration}"),
    ("(Bronchetti & McInerney, 2012; Gruber & Krueger, 1991; Guo & Burton, 2010; Krueger, 1990)", r"\parencite{bronchetti2012revisiting,gruber1991incidence,guo2010workers,krueger1990incentive}"),
    ("(Krueger, 1990; Gruber & Krueger, 1991; Meyer et al., 1995)", r"\parencite{krueger1990incentive,gruber1991incidence,meyer1995duration}"),
    ("(Krueger, 1990; Gruber & Krueger, 1991)", r"\parencite{krueger1990incentive,gruber1991incidence}"),
    ("(Krueger, 1990; Meyer et al., 1995)", r"\parencite{krueger1990incentive,meyer1995duration}"),
    ("(Guo & Burton, 2010; Bronchetti & McInerney, 2012)", r"\parencite{guo2010workers,bronchetti2012revisiting}"),
    ("(Boden & Ozonoff, 2008; Ruser, 2008)", r"\parencite{boden2008capture,ruser2008examining}"),
    ("(cf. Kleiner, 2000; Shavell, 1986)", r"\parencite[cf.][]{kleiner2000licensing,shavell1986judgment}"),
    ("(Codd, 1970; Wickham, 2014)", r"\parencite{codd1970relational,wickham2014tidy}"),
    ("(National Commission on State Workmen's Compensation Laws, 1972)", r"\parencite{natcomm1972report}"),
    ("National Commission on State Workmen's Compensation Laws (1972)", r"\textcite{natcomm1972report}"),
    ("(Shavell, 1986)", r"\parencite{shavell1986judgment}"),
    ("(Kleiner, 2000)", r"\parencite{kleiner2000licensing}"),
    ("(Meyer et al., 1995)", r"\parencite{meyer1995duration}"),
    ("(Murphy & Welch, 2026)", r"\parencite{nasi2026wc}"),
    ("(Oregon Department of Consumer and Business Services, 2024)", r"\parencite{oregondcbs2024}"),
    ("(Yang & CompBond Research Desk, 2026)", r"\parencite{yang2026compbond}"),
    ("(Wilkinson et al., 2016)", r"\parencite{wilkinson2016fair}"),
    ("(Gebru et al., 2021)", r"\parencite{gebru2021datasheets}"),
    ("(Codd, 1970)", r"\parencite{codd1970relational}"),
    ("(Wickham, 2014)", r"\parencite{wickham2014tidy}"),
    ("(Open Knowledge Foundation, 2024)", r"\parencite{frictionless2024}"),
    ("(U.S. Bureau of Labor Statistics, 2026a)", r"\parencite{blsqcew2026}"),
    ("(U.S. Bureau of Labor Statistics, 2026b)", r"\parencite{blssoii2026}"),
    ("(Kronmal, 1993)", r"\parencite{kronmal1993spurious}"),
    ("MacKinnon–White (1985)", r"\textcite{mackinnon1985hc3}"),
    ("; MacKinnon & White, 1985)", r"; \cite{mackinnon1985hc3})"),
    ("; Open Knowledge Foundation, 2024)", r"; \cite{frictionless2024})"),
    ("; Oregon Department of Consumer and Business Services, 2024)", r"; \cite{oregondcbs2024})"),
    ("; U.S. Bureau of Labor Statistics, 2026a)", r"; \cite{blsqcew2026})"),
    ("; U.S. Bureau of Labor Statistics, 2026b)", r"; \cite{blssoii2026})"),
]


def ascii_latex_escape(text: str, in_code: bool = False) -> str:
    """Translate text (outside math) to pure 7-bit ASCII LaTeX with zero raw Unicode."""
    s = text
    if in_code:
        # Escape LaTeX specials inside \texttt{...}
        repls = [
            ("\\", r"\textbackslash{}"),
            ("{", r"\{"),
            ("}", r"\}"),
            ("_", r"\_"),
            ("%", r"\%"),
            ("#", r"\#"),
            ("$", r"\$"),
            ("&", r"\&"),
            ("~", r"\textasciitilde{}"),
            ("^", r"\textasciicircum{}"),
            ("×", "x"),
            ("÷", "/"),
            ("↔", "<->"),
            ("→", "->"),
            ("–", "-"),
            ("−", "-"),
            ("—", "--"),
            ("·", "."),
            ("≤", "<="),
            ("≥", ">="),
            ("§", "Sec."),
            ("’", "'"),
            ("“", '"'),
            ("”", '"'),
        ]
        for k, v in repls:
            s = s.replace(k, v)
        return s

    # Normal text outside math/code
    s = s.replace("\\", r"\textbackslash{}")
    for ch, rep in [
        ("&", r"\&"),
        ("%", r"\%"),
        ("$", r"\$"),
        ("#", r"\#"),
        ("_", r"\_"),
        ("{", r"\{"),
        ("}", r"\}"),
        ("~", r"\textasciitilde{}"),
        ("^", r"\textasciicircum{}"),
    ]:
        s = s.replace(ch, rep)

    uni_map = [
        ("§§", r"\S\S\,"),
        ("§", r"\S\,"),
        ("£", r"\pounds{}"),
        ("—", "---"),
        ("–", "--"),
        ("−", "$-$"),
        ("·", r"\textperiodcentered{}"),
        ("×", r"$\times$"),
        ("÷", r"$\div$"),
        ("↔", r"$\leftrightarrow$"),
        ("→", r"$\to$"),
        ("≤", r"$\le$"),
        ("≥", r"$\ge$"),
        ("β", r"$\beta$"),
        ("ρ", r"$\rho$"),
        ("μ", r"$\mu$"),
        ("é", r"\'e"),
        ("è", r"\`e"),
        ("’", "'"),
        ("‘", "`"),
        ("“", "``"),
        ("”", "''"),
        ("…", r"\ldots{}"),
    ]
    for k, v in uni_map:
        s = s.replace(k, v)
    return s


def inline_md_to_tex(text: str, use_biblatex_cites: bool = True, convert_xrefs: bool = True) -> str:
    """Convert inline markdown + math + links + citations + Figure/Table xrefs into pure 7-bit ASCII LaTeX."""
    slots: List[str] = []

    def put(tex_frag: str) -> str:
        slots.append(tex_frag)
        return f"\x00TEX{len(slots)-1}\x00"

    t = text
    # 1. Inline code
    def _code(m: re.Match[str]) -> str:
        return put(r"\texttt{" + ascii_latex_escape(m.group(1), in_code=True) + "}")

    t = re.sub(r"`([^`]+)`", _code, t)

    # 2. Inline math $...$
    def _math(m: re.Match[str]) -> str:
        inner = m.group(1)
        # Ensure math interior is pure 7-bit ASCII too
        inner = inner.replace("×", r"\times ").replace("÷", r"\div ").replace("–", "-").replace("−", "-").replace("≤", r"\le ").replace("≥", r"\ge ")
        return put("$" + inner + "$")

    t = re.sub(r"(?<!\\)\$(?![0-9\s])((?:[A-Za-z])|(?:\\\$|[^$\n])*?(?:[\\=_^<>]|\\times|\\beta|\\rho|\\div)(?:\\\$|[^$\n])*?)\$", _math, t)

    # 3. Markdown links [label](url)
    def _link(m: re.Match[str]) -> str:
        lbl, url = m.group(1), m.group(2)
        if lbl == url:
            return put(r"\url{" + url + "}")
        return put(r"\href{" + url + "}{" + ascii_latex_escape(lbl) + "}")

    t = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", _link, t)

    # 4. Bare URLs
    def _bare_url(m: re.Match[str]) -> str:
        u = m.group(1)
        trail = ""
        while u and u[-1] in ".,;:)":
            trail = u[-1] + trail
            u = u[:-1]
        return put(r"\url{" + u + "}") + trail

    t = re.sub(r"(https?://[^\s<]+)", _bare_url, t)

    # 5. APA 7 biblatex citations
    if use_biblatex_cites:
        for pat, cmd in CITE_MAP:
            if pat in t:
                t = t.replace(pat, put(cmd))

    # 5b. Internal Figure/Table cross-references -> \ref{...} (excluding Oregon DCBS "Table 1 (pp. 11–12)")
    if convert_xrefs:
        t = re.sub(r"\bFigure\s+([1-3])\b", lambda m: put(f"Figure~\\ref{{fig:p1fig{m.group(1)}}}"), t)
        t = re.sub(r"\bTable\s+([1-6])\b(?!\s*\(pp\.)", lambda m: put(f"Table~\\ref{{tab:p1tbl{m.group(1)}}}"), t)

    # 6. Bold & italic markers -> temporary sentinels before escaping
    t = re.sub(r"\*\*(.+?)\*\*", lambda m: "\x01BSTART\x01" + m.group(1) + "\x01BEND\x01", t)
    t = re.sub(r"\*(.+?)\*", lambda m: "\x01ISTART\x01" + m.group(1) + "\x01IEND\x01", t)

    # 7. Escape remaining prose to pure 7-bit ASCII LaTeX
    t = ascii_latex_escape(t, in_code=False)

    # 8. Restore bold/italic & protected slots
    t = t.replace("\x01BSTART\x01", r"\textbf{").replace("\x01BEND\x01", "}")
    t = t.replace("\x01ISTART\x01", r"\emph{").replace("\x01IEND\x01", "}")
    for idx, frag in enumerate(slots):
        t = t.replace(f"\x00TEX{idx}\x00", frag)
    return t


def md_to_apa7_tex(md_path: Path, tex_path: Path, doc_subtitle: str) -> None:
    """Generate 100%-parity, pure 7-bit ASCII, true APA 7 biblatex LaTeX from Markdown."""
    lines = md_path.read_text(encoding="utf-8").splitlines()
    title = ""
    i = 0
    while i < len(lines):
        ln = lines[i].strip()
        if ln.startswith("# ") and not title:
            title = ln[2:].strip()
            i += 1
            continue
        if ln == "---":
            i += 1
            break
        i += 1

    abstract_paras: List[str] = []
    keywords_txt = ""
    jel_txt = ""
    body_tex: List[str] = []
    in_abstract = False
    in_references = False
    fig_num = 0
    tbl_num = 0

    while i < len(lines):
        s = lines[i].strip()
        if not s or s == "---":
            i += 1
            continue

        if s.startswith("## "):
            h = s[3:].strip()
            hl = h.lower()
            in_abstract = hl == "abstract"
            if in_abstract:
                i += 1
                continue
            if hl == "references":
                in_references = True
                break
            in_references = False
            # Strip leading section numbers ("1. ", "2. ") since LaTeX numbers sections automatically;
            # keep unnumbered sections (\section*) for Repository Overview, Declarations, Appendix A
            if re.match(r"^\d+\.\s+", h):
                clean_h = re.sub(r"^\d+\.\s+", "", h)
                body_tex.append(f"\\section{{{inline_md_to_tex(clean_h, use_biblatex_cites=False, convert_xrefs=False)}}}")
            else:
                body_tex.append(f"\\section*{{{inline_md_to_tex(h, use_biblatex_cites=False, convert_xrefs=False)}}}")
            i += 1
            continue

        if s.startswith("### "):
            h = re.sub(r"^\d+\.\d+\s+", "", s[4:].strip())
            body_tex.append(f"\\subsection{{{inline_md_to_tex(h, use_biblatex_cites=False, convert_xrefs=False)}}}")
            i += 1
            continue

        if in_abstract:
            if s.startswith("**Keywords:**"):
                keywords_txt = s.replace("**Keywords:**", "").strip()
            elif s.startswith("**JEL Classification:**"):
                jel_txt = s.replace("**JEL Classification:**", "").strip()
            else:
                abstract_paras.append(s)
            i += 1
            continue

        if s.startswith("$$") and s.endswith("$$") and len(s) > 4:
            eq_inner = s[2:-2].strip().replace("×", r"\times ").replace("÷", r"\div ")
            body_tex.append("\\begin{equation}\n  " + eq_inner + "\n\\end{equation}")
            i += 1
            continue

        if s.startswith("```"):
            lang = s[3:].strip().capitalize() or "Text"
            code_lines: List[str] = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                # Replace any non-ASCII in code comments cleanly
                code_lines.append(
                    lines[i].replace("—", "--").replace("–", "-").replace("↔", "<->").replace("→", "->")
                )
                i += 1
            i += 1
            body_tex.append(
                "\\begin{lstlisting}\n" + "\n".join(code_lines) + "\n\\end{lstlisting}"
            )
            continue

        m_img = re.match(r"^!\[(.*?)\]\((.*?)\)$", s)
        if m_img:
            fig_num += 1
            cap, rel_img = m_img.group(1), m_img.group(2)
            # Strip leading "Figure N. " since LaTeX caption generates Figure N:
            cap_clean = re.sub(r"^Figure\s+\d+\.\s*", "", cap)
            pdf_rel = str(Path(rel_img).with_suffix(".pdf"))
            body_tex.append(
                "\\begin{figure}[htbp]\n"
                "  \\centering\n"
                f"  \\includegraphics[width=\\textwidth]{{{pdf_rel}}}\n"
                f"  \\caption{{{inline_md_to_tex(cap_clean, convert_xrefs=False)}}}\n"
                f"  \\label{{fig:p1fig{fig_num}}}\n"
                "\\end{figure}"
            )
            i += 1
            continue

        if s.startswith("|") and i + 1 < len(lines) and lines[i + 1].strip().startswith("|"):
            tbl_lines = [s]
            i += 1
            while i < len(lines) and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i].strip())
                i += 1
            cap_txt = ""
            j = i
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines) and lines[j].strip().startswith("*Table "):
                cap_txt = re.sub(r"^Table\s+\d+\.\s*", "", lines[j].strip().strip("*"))
                i = j + 1

            headers = [c.strip() for c in tbl_lines[0].strip("|").split("|")]
            aligns_raw = [c.strip() for c in tbl_lines[1].strip("|").split("|")]
            ncols = len(headers)
            # Weighted tabularx column ratios so dense tables (7-col inventory, 5-col alignment, 6-col SAWW) never hit Overfull \hbox
            is_inventory_7col = ncols == 7 and "table" in headers[0].lower()
            is_alignment_5col = ncols == 5 and "core table" in headers[0].lower()
            col_spec_parts: List[str] = []
            x_indices: List[int] = []
            for idx_c, (h, a) in enumerate(zip(headers, aligns_raw)):
                hl = h.lower()
                if is_inventory_7col and idx_c == 0:
                    col_spec_parts.append(r">{\raggedright\arraybackslash}p{1.42in}")
                elif is_alignment_5col and idx_c == 0:
                    col_spec_parts.append(r">{\raggedright\arraybackslash}p{1.32in}")
                elif is_alignment_5col and idx_c >= 1:
                    col_spec_parts.append("X")
                    x_indices.append(idx_c)
                elif a.endswith(":") and not a.startswith(":"):
                    col_spec_parts.append("r")
                elif ncols == 2 and idx_c == 1:
                    col_spec_parts.append("X")
                    x_indices.append(idx_c)
                elif any(k in hl for k in ("scope", "provenance", "verified", "jurisdictions", "result", "primary key")):
                    col_spec_parts.append("X")
                    x_indices.append(idx_c)
                else:
                    col_spec_parts.append("l")
            if not x_indices:
                # If trailing columns are right-aligned numbers (e.g., Table 3, Table 5), flex col 0 instead of numeric col
                target_x = 0 if col_spec_parts[-1] == "r" else (ncols - 1)
                col_spec_parts[target_x] = "X"
                x_indices.append(target_x)
            if len(x_indices) == 4:
                # 4 X columns in Table 6 (Reference Window, Scope, Missingness, Recommended Use)
                weights = [0.85, 0.85, 1.15, 1.15]
                for xi, w in zip(x_indices, weights):
                    col_spec_parts[xi] = f">{{\\hsize={w:.2f}\\hsize\\raggedright\\arraybackslash}}X"
            elif len(x_indices) == 2:
                # 2 X columns: weight narrower first (Scope / Primary Key) = 0.72, wider second (Result / Provenance) = 1.28
                col_spec_parts[x_indices[0]] = r">{\hsize=0.72\hsize\raggedright\arraybackslash}X"
                col_spec_parts[x_indices[1]] = r">{\hsize=1.28\hsize\raggedright\arraybackslash}X"
            elif len(x_indices) == 1:
                col_spec_parts[x_indices[0]] = r">{\raggedright\arraybackslash}X"
            col_spec = "".join(col_spec_parts)

            tex_rows: List[str] = []
            tex_rows.append(" & ".join(r"\textbf{" + inline_md_to_tex(h, use_biblatex_cites=False, convert_xrefs=False) + "}" for h in headers) + r" \\")
            tex_rows.append(r"\midrule")
            for rln in tbl_lines[2:]:
                cells = [c.strip() for c in rln.strip("|").split("|")]
                is_total = any("Total" in c or "All 50" in c for c in cells[:1])
                if is_total:
                    tex_rows.append(r"\midrule")
                tex_rows.append(" & ".join(inline_md_to_tex(c, convert_xrefs=False) for c in cells) + r" \\")

            tbl_size_cmd = "  \\scriptsize\n  \\setlength{\\tabcolsep}{4pt}\n" if (is_inventory_7col or is_alignment_5col) else "  \\footnotesize\n"
            if cap_txt:
                tbl_num += 1
                body_tex.append(
                    "\\begin{table}[htbp]\n"
                    "  \\centering\n"
                    f"{tbl_size_cmd}"
                    f"  \\caption{{{inline_md_to_tex(cap_txt, convert_xrefs=False)}}}\n"
                    f"  \\label{{tab:p1tbl{tbl_num}}}\n"
                    f"  \\begin{{tabularx}}{{\\textwidth}}{{{col_spec}}}\n"
                    "    \\toprule\n"
                    + "\n".join("    " + r for r in tex_rows)
                    + "\n    \\bottomrule\n"
                    "  \\end{tabularx}\n"
                    "\\end{table}"
                )
            else:
                # Unnumbered metadata summary table (never emit \label without \caption!)
                body_tex.append(
                    "\\begin{center}\n"
                    "  \\footnotesize\n"
                    f"  \\begin{{tabularx}}{{\\textwidth}}{{{col_spec}}}\n"
                    "    \\toprule\n"
                    + "\n".join("    " + r for r in tex_rows)
                    + "\n    \\bottomrule\n"
                    "  \\end{tabularx}\n"
                    "\\end{center}"
                )
            continue

        if s.startswith("- "):
            items = []
            while i < len(lines) and lines[i].strip().startswith("- "):
                segs = [inline_md_to_tex(lines[i].strip()[2:].strip())]
                i += 1
                while i < len(lines) and lines[i].startswith("   ") and lines[i].strip() and not lines[i].strip().startswith("- "):
                    cont = lines[i].strip()
                    if cont.startswith("$$") and cont.endswith("$$"):
                        segs.append("\n  \\begin{equation}\n    " + cont[2:-2].strip() + "\n  \\end{equation}")
                    else:
                        segs.append(" " + inline_md_to_tex(cont))
                    i += 1
                items.append("  \\item " + "".join(segs))
            body_tex.append("\\begin{itemize}\n" + "\n".join(items) + "\n\\end{itemize}")
            continue

        if re.match(r"^\d+\.\s+", s):
            items = []
            while i < len(lines) and re.match(r"^\d+\.\s+", lines[i].strip()):
                segs = [inline_md_to_tex(re.sub(r"^\d+\.\s+", "", lines[i].strip()))]
                i += 1
                while i < len(lines) and lines[i].startswith("   ") and lines[i].strip() and not re.match(r"^\d+\.\s+", lines[i].strip()):
                    cont = lines[i].strip()
                    if cont.startswith("$$") and cont.endswith("$$"):
                        segs.append("\n  \\begin{equation}\n    " + cont[2:-2].strip() + "\n  \\end{equation}")
                    else:
                        segs.append(" " + inline_md_to_tex(cont))
                    i += 1
                items.append("  \\item " + "".join(segs))
            body_tex.append("\\begin{enumerate}\n" + "\n".join(items) + "\n\\end{enumerate}")
            continue

        body_tex.append(inline_md_to_tex(s))
        i += 1

    abs_tex = "\n\n".join(inline_md_to_tex(p) for p in abstract_paras)
    body_joined = "\n\n".join(body_tex)
    tex_doc = f"""% !TEX program = pdflatex
% !BIB program = biber
% Synchronized 100%-parity pure-ASCII APA 7 LaTeX source generated from {md_path.name}
% Compile with: pdflatex -> biber -> pdflatex -> pdflatex
\\documentclass[11pt,letterpaper]{{article}}

\\usepackage[T1]{{fontenc}}
\\usepackage[utf8]{{inputenc}}
\\usepackage[american]{{babel}}
\\usepackage{{csquotes}}
\\usepackage{{geometry}}
\\geometry{{margin=0.9in}}
\\usepackage{{newtxtext,newtxmath}}
\\usepackage{{amsmath}}
\\usepackage{{booktabs,tabularx,array}}
\\usepackage{{graphicx}}
\\usepackage{{microtype}}
\\usepackage{{xcolor}}
\\usepackage{{listings}}
\\usepackage[style=apa,backend=biber]{{biblatex}}
\\addbibresource{{references.bib}}
\\usepackage[hidelinks]{{hyperref}}

\\lstset{{
  basicstyle=\\ttfamily\\footnotesize,
  backgroundcolor=\\color{{black!3}},
  frame=leftline,
  rulecolor=\\color{{teal!70!black}},
  breaklines=true,
  columns=fullflexible,
  aboveskip=6pt,
  belowskip=8pt
}}

\\title{{\\textbf{{{inline_md_to_tex(title, use_biblatex_cites=False, convert_xrefs=False)}}}}}
\\author{{%
  Shuo Yang\\thanks{{ORCID: \\href{{https://orcid.org/0009-0006-5709-4716}}{{0009-0006-5709-4716}}. Correspondence: \\texttt{{research@compbond.com}}. {ascii_latex_escape(doc_subtitle)}}} \\\\
  \\small Independent Researcher \\& Managing Editor, CompBond Research Desk \\\\
  \\small Prepflora Ltd (UK Company No. 17274007), London, United Kingdom
}}
\\date{{December 6, 2026}}

\\begin{{document}}
\\maketitle

\\begin{{abstract}}
{abs_tex}

\\vspace{{4pt}}
\\noindent\\textbf{{Keywords:}} {inline_md_to_tex(keywords_txt, use_biblatex_cites=False, convert_xrefs=False)} \\\\
\\noindent\\textbf{{JEL Classification:}} {inline_md_to_tex(jel_txt, use_biblatex_cites=False, convert_xrefs=False)}
\\end{{abstract}}

{body_joined}

\\printbibliography
\\end{{document}}
"""
    # Strict pure 7-bit ASCII gate so standard pdflatex never hits Unicode inputenc errors
    non_ascii = [(idx + 1, ch, hex(ord(ch))) for idx, ch in enumerate(tex_doc) if ord(ch) >= 128]
    if non_ascii:
        raise ValueError(f"Non-ASCII characters leaked into {tex_path.name}: {non_ascii[:10]}")

    # Verify all cited biblatex keys exist in references.bib
    bib_keys = set(re.findall(r"@\w+\{([^,\s]+),", (PAPER_DIR / "references.bib").read_text(encoding="utf-8")))
    cited_keys: set[str] = set()
    for m in re.finditer(r"\\(?:parencite|textcite|cite)\{([^}]+)\}", tex_doc):
        for k in m.group(1).split(","):
            cited_keys.add(k.strip())
    missing_keys = cited_keys - bib_keys
    if missing_keys:
        raise ValueError(f"Undefined citation keys in {tex_path.name}: {sorted(missing_keys)}")

    # Verify all internal \ref{...} resolve to declared \label{...}
    labels = set(re.findall(r"\\label\{([^}]+)\}", tex_doc))
    refs = set(re.findall(r"\\ref\{([^}]+)\}", tex_doc))
    missing_refs = refs - labels
    if missing_refs or not refs:
        raise ValueError(f"Cross-reference error in {tex_path.name}: refs={sorted(refs)}, labels={sorted(labels)}")

    # Verify balanced environments
    begins = re.findall(r"\\begin\{([^}]+)\}", tex_doc)
    ends = re.findall(r"\\end\{([^}]+)\}", tex_doc)
    if len(begins) != len(ends) or sorted(begins) != sorted(ends):
        raise ValueError(f"Unbalanced LaTeX environments in {tex_path.name}: begins={begins} vs ends={ends}")

    tex_path.write_text(tex_doc, encoding="utf-8")
    print(f"Built {tex_path.name} ({tex_path.stat().st_size / 1024.0:.1f} KB, 100% 7-bit ASCII, {len(cited_keys)} biblatex keys, {len(refs)}/{len(labels)} xrefs)")


# ---------------------------------------------------------------------------
# 3. Pure-Python Native OOXML (.docx) Generator for RDJ / Openjournals.nl
# ---------------------------------------------------------------------------

def _png_dimensions(png_path: Path) -> Tuple[int, int]:
    data = png_path.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", f"Not a valid PNG: {png_path}"
    w, h = struct.unpack(">II", data[16:24])
    return w, h


def _docx_runs(text: str, base_size_half_pt: int = 21, italic_all: bool = False, bold_all: bool = False, color: Optional[str] = None) -> str:
    """Convert inline markdown + math into clean WordprocessingML <w:r> elements."""
    # Convert inline LaTeX math to readable typographic Unicode for Word
    def _clean_math(m: re.Match[str]) -> str:
        s = m.group(1)
        s = re.sub(r"\\operatorname\{([^}]+)\}", r"\1", s)
        s = re.sub(r"\\text\{([^}]+)\}", r"\1", s)
        s = s.replace(r"\hat{\beta}", "β̂").replace(r"\beta", "β").replace(r"\rho", "ρ").replace(r"\mu", "μ")
        s = s.replace(r"\times", "×").replace(r"\div", "÷").replace(r"\le", "≤").replace(r"\ge", "≥")
        s = s.replace(r"\left(", "(").replace(r"\right)", ")").replace(r"\!", "").replace(r"\,", " ").replace(r"\$", "$")
        s = re.sub(r"\_\{([^}]+)\}", r"_\1", s)
        s = re.sub(r"\^\{([^}]+)\}", r"^\1", s)
        s = re.sub(r"(^|[\s=(^])-(?=[0-9])", r"\1−", s)
        return s

    t = re.sub(r"(?<!\\)\$(?![0-9\s])((?:[A-Za-z])|(?:\\\$|[^$\n])*?(?:[\\=_^<>]|\\times|\\beta|\\rho|\\div)(?:\\\$|[^$\n])*?)\$", _clean_math, text)
    # Strip markdown link syntax [label](url) -> label (url) if different, else url
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", lambda m: m.group(1) if m.group(1) == m.group(2) or m.group(2).endswith(m.group(1)) else f"{m.group(1)} ({m.group(2)})", t)
    t = re.sub(r"(?<=[\s=(])-(?=[0-9]+\.[0-9])", "−", t)

    # Tokenize **bold**, *italic*, `code`
    tokens = re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)", t)
    out: List[str] = []
    for tok in tokens:
        if not tok:
            continue
        is_b = bold_all
        is_i = italic_all
        is_c = False
        val = tok
        if tok.startswith("**") and tok.endswith("**") and len(tok) > 4:
            is_b = True
            val = tok[2:-2]
        elif tok.startswith("*") and tok.endswith("*") and len(tok) > 2:
            is_i = True
            val = tok[1:-1]
        elif tok.startswith("`") and tok.endswith("`") and len(tok) > 2:
            is_c = True
            val = tok[1:-1]

        rpr = []
        if is_c:
            rpr.append('<w:rFonts w:ascii="Consolas" w:hAnsi="Consolas"/>')
            rpr.append(f'<w:sz w:val="{max(16, base_size_half_pt - 2)}"/>')
            rpr.append('<w:color w:val="1B3654"/>')
        else:
            rpr.append('<w:rFonts w:ascii="Georgia" w:hAnsi="Georgia"/>')
            rpr.append(f'<w:sz w:val="{base_size_half_pt}"/>')
            if color:
                rpr.append(f'<w:color w:val="{color}"/>')
        if is_b:
            rpr.append("<w:b/>")
        if is_i:
            rpr.append("<w:i/>")
        out.append(
            f'<w:r><w:rPr>{"".join(rpr)}</w:rPr>'
            f'<w:t xml:space="preserve">{xml_escape(val)}</w:t></w:r>'
        )
    return "".join(out)


def _docx_col_widths(ncols: int, total_dxa: int = 9360) -> List[int]:
    """Compute exact ISO/IEC 29500-1 <w:gridCol> widths summing to total_dxa (6.5 in)."""
    if ncols == 2:
        return [2400, total_dxa - 2400]
    if ncols == 4:
        # Metric | Scope | Verified Result | Tier
        return [2120, 1840, 4660, total_dxa - 2120 - 1840 - 4660]
    if ncols == 7:
        # Table Name | Tier | Rows | Cols | Primary Key | FKs | Scope
        return [2300, 620, 660, 560, 1760, 520, total_dxa - 2300 - 620 - 660 - 560 - 1760 - 520]
    base = total_dxa // ncols
    widths = [base] * ncols
    widths[-1] += total_dxa - sum(widths)
    return widths


def build_rdj_docx(md_path: Path, docx_path: Path) -> Path:
    """Build an ISO/IEC 29500-1 compliant OOXML .docx for RDJ / Openjournals.nl (1.0 in APA 7 margins, tblGrid, styles.xml)."""
    lines = md_path.read_text(encoding="utf-8").splitlines()
    body_xml: List[str] = []
    media_files: List[Tuple[str, str, Path]] = []  # (rId, target_name, path)
    img_counter = 0

    def add_para(
        text: str,
        ppr: str = "",
        style_id: str = "Normal",
        size: int = 21,
        italic: bool = False,
        bold: bool = False,
        color: Optional[str] = None,
    ) -> None:
        style_xml = f'<w:pStyle w:val="{style_id}"/>' if style_id else ""
        ppr_tag = f"<w:pPr>{style_xml}{ppr}</w:pPr>"
        body_xml.append(f"<w:p>{ppr_tag}{_docx_runs(text, size, italic, bold, color)}</w:p>")

    i = 0
    in_refs = False
    while i < len(lines):
        s = lines[i].strip()
        if not s or s == "---":
            i += 1
            continue

        if s.startswith("# "):
            add_para(s[2:].strip(), ppr='<w:spacing w:before="0" w:after="160"/>', style_id="Title", size=30, bold=True, color="14263C")
            i += 1
            continue

        if s.startswith("## "):
            h = s[3:].strip()
            in_refs = h.lower() == "references"
            add_para(
                h,
                ppr='<w:keepNext/><w:spacing w:before="240" w:after="100"/><w:pBdr><w:bottom w:val="single" w:sz="6" w:space="4" w:color="D4CFC4"/></w:pBdr>',
                style_id="Heading1",
                size=24,
                bold=True,
                color="14263C",
            )
            i += 1
            continue

        if s.startswith("### "):
            add_para(s[4:].strip(), ppr='<w:keepNext/><w:spacing w:before="180" w:after="80"/>', style_id="Heading2", size=21, bold=True, color="14263C")
            i += 1
            continue

        m_img = re.match(r"^!\[(.*?)\]\((.*?)\)$", s)
        if m_img:
            cap, rel_img = m_img.group(1), m_img.group(2)
            img_path = (PAPER_DIR / rel_img).resolve()
            img_counter += 1
            rid = f"rIdImg{img_counter}"
            media_name = f"media/fig{img_counter}.png"
            media_files.append((rid, media_name, img_path))
            pw, ph = _png_dimensions(img_path)
            # Fit cleanly to 6.5 inches (5943600 EMU — exact printable width for 1.0 in APA 7 margins)
            cx = 5943600
            cy = int(round(cx * (ph / pw)))
            body_xml.append(
                f'<w:p><w:pPr><w:pStyle w:val="Normal"/><w:jc w:val="center"/><w:keepNext/><w:spacing w:before="140" w:after="60"/></w:pPr>'
                f'<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0" '
                f'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing">'
                f'<wp:extent cx="{cx}" cy="{cy}"/>'
                f'<wp:docPr id="{img_counter}" name="Figure {img_counter}"/>'
                f'<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
                f'<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
                f'<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
                f'<pic:nvPicPr><pic:cNvPr id="{img_counter}" name="fig{img_counter}.png"/><pic:cNvPicPr/></pic:nvPicPr>'
                f'<pic:blipFill><a:blip r:embed="{rid}" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"/>'
                f'<a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
                f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
                f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
                f'</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>'
            )
            add_para(cap, ppr='<w:spacing w:before="40" w:after="160"/>', style_id="Caption", size=18, italic=True, color="2D3748")
            i += 1
            continue

        if s.startswith("|") and i + 1 < len(lines) and lines[i + 1].strip().startswith("|"):
            tbl_lines = [s]
            i += 1
            while i < len(lines) and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i].strip())
                i += 1
            cap_txt = ""
            j = i
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines) and lines[j].strip().startswith("*Table "):
                cap_txt = lines[j].strip().strip("*")
                i = j + 1
            if cap_txt:
                add_para(cap_txt, ppr='<w:keepNext/><w:spacing w:before="140" w:after="60"/>', style_id="Caption", size=19, bold=True, color="14263C")

            headers = [c.strip() for c in tbl_lines[0].strip("|").split("|")]
            col_ws = _docx_col_widths(len(headers), 9360)
            tbl_grid_xml = "<w:tblGrid>" + "".join(f'<w:gridCol w:w="{cw}"/>' for cw in col_ws) + "</w:tblGrid>"

            rows_xml: List[str] = []
            # Header row
            hdr_cells = "".join(
                f'<w:tc><w:tcPr><w:tcW w:w="{col_ws[c_idx]}" w:type="dxa"/>'
                '<w:shd w:val="clear" w:color="auto" w:fill="FAF9F6"/>'
                '<w:tcBorders><w:top w:val="single" w:sz="12" w:color="14263C"/><w:bottom w:val="single" w:sz="8" w:color="14263C"/></w:tcBorders></w:tcPr>'
                f'<w:p><w:pPr><w:pStyle w:val="Normal"/><w:spacing w:before="40" w:after="40"/></w:pPr>{_docx_runs(h, 17, bold_all=True, color="14263C")}</w:p></w:tc>'
                for c_idx, h in enumerate(headers)
            )
            rows_xml.append(f"<w:tr><w:trPr><w:tblHeader/><w:cantSplit/></w:trPr>{hdr_cells}</w:tr>")

            data_rows = tbl_lines[2:]
            for r_idx, rln in enumerate(data_rows):
                cells = [c.strip() for c in rln.strip("|").split("|")]
                is_last = r_idx == len(data_rows) - 1
                is_total = any("Total" in c for c in cells[:1])
                bdr_top = '<w:top w:val="single" w:sz="8" w:color="14263C"/>' if is_total else ""
                bdr_bot = '<w:bottom w:val="single" w:sz="12" w:color="14263C"/>' if is_last else '<w:bottom w:val="single" w:sz="4" w:color="E2DED5"/>'
                shd = '<w:shd w:val="clear" w:color="auto" w:fill="F4F1EA"/>' if is_total else ""
                rc = "".join(
                    f'<w:tc><w:tcPr><w:tcW w:w="{col_ws[c_idx] if c_idx < len(col_ws) else col_ws[-1]}" w:type="dxa"/>'
                    f'{shd}<w:tcBorders>{bdr_top}{bdr_bot}</w:tcBorders></w:tcPr>'
                    f'<w:p><w:pPr><w:pStyle w:val="Normal"/><w:spacing w:before="35" w:after="35"/></w:pPr>{_docx_runs(c, 16, bold_all=is_total)}</w:p></w:tc>'
                    for c_idx, c in enumerate(cells)
                )
                rows_xml.append(f"<w:tr><w:trPr><w:cantSplit/></w:trPr>{rc}</w:tr>")

            body_xml.append(
                '<w:tbl><w:tblPr><w:tblStyle w:val="TableGrid"/><w:tblW w:w="9360" w:type="dxa"/>'
                '<w:tblLayout w:type="fixed"/>'
                '<w:tblCellMar><w:top w:w="40" w:type="dxa"/><w:bottom w:w="40" w:type="dxa"/>'
                '<w:left w:w="80" w:type="dxa"/><w:right w:w="80" w:type="dxa"/></w:tblCellMar></w:tblPr>'
                + tbl_grid_xml
                + "".join(rows_xml)
                + "</w:tbl>"
            )
            body_xml.append('<w:p><w:pPr><w:pStyle w:val="Normal"/><w:spacing w:before="0" w:after="80"/></w:pPr></w:p>')
            continue

        if in_refs:
            add_para(s, ppr='<w:ind w:left="720" w:hanging="720"/><w:spacing w:before="0" w:after="80" w:line="260" w:lineRule="auto"/>', style_id="Normal", size=18)
        else:
            add_para(s, ppr='<w:spacing w:before="0" w:after="110" w:line="276" w:lineRule="auto"/>', style_id="Normal", size=20)
        i += 1

    # APA 7 standard 1.0-inch (1440 twips) margins on US Letter (12240 x 15840 twips)
    doc_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        "<w:body>"
        + "".join(body_xml)
        + '<w:sectPr><w:pgSz w:w="12240" w:h="15840"/>'
        '<w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" w:header="720" w:footer="720" w:gutter="0"/></w:sectPr>'
        "</w:body></w:document>"
    )

    styles_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        '<w:docDefaults>'
        '<w:rPrDefault><w:rPr><w:rFonts w:ascii="Georgia" w:hAnsi="Georgia" w:cs="Georgia"/><w:sz w:val="20"/><w:szCs w:val="20"/><w:lang w:val="en-US"/></w:rPr></w:rPrDefault>'
        '<w:pPrDefault><w:pPr><w:spacing w:after="110" w:line="276" w:lineRule="auto"/></w:pPr></w:pPrDefault>'
        '</w:docDefaults>'
        '<w:style w:type="paragraph" w:default="1" w:styleId="Normal">'
        '<w:name w:val="Normal"/><w:qFormat/>'
        '</w:style>'
        '<w:style w:type="paragraph" w:styleId="Title">'
        '<w:name w:val="Title"/><w:basedOn w:val="Normal"/><w:qFormat/>'
        '<w:pPr><w:spacing w:before="0" w:after="160"/></w:pPr>'
        '<w:rPr><w:b/><w:color w:val="14263C"/><w:sz w:val="30"/></w:rPr>'
        '</w:style>'
        '<w:style w:type="paragraph" w:styleId="Heading1">'
        '<w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/>'
        '<w:pPr><w:keepNext/><w:spacing w:before="240" w:after="100"/><w:outlineLvl w:val="0"/></w:pPr>'
        '<w:rPr><w:b/><w:color w:val="14263C"/><w:sz w:val="24"/></w:rPr>'
        '</w:style>'
        '<w:style w:type="paragraph" w:styleId="Heading2">'
        '<w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/>'
        '<w:pPr><w:keepNext/><w:spacing w:before="180" w:after="80"/><w:outlineLvl w:val="1"/></w:pPr>'
        '<w:rPr><w:b/><w:color w:val="14263C"/><w:sz w:val="21"/></w:rPr>'
        '</w:style>'
        '<w:style w:type="paragraph" w:styleId="Caption">'
        '<w:name w:val="caption"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/>'
        '<w:pPr><w:spacing w:before="40" w:after="120"/></w:pPr>'
        '<w:rPr><w:i/><w:color w:val="2D3748"/><w:sz w:val="18"/></w:rPr>'
        '</w:style>'
        '<w:style w:type="table" w:default="1" w:styleId="TableGrid">'
        '<w:name w:val="Table Grid"/>'
        '<w:tblPr><w:tblCellMar><w:top w:w="40" w:type="dxa"/><w:bottom w:w="40" w:type="dxa"/><w:left w:w="80" w:type="dxa"/><w:right w:w="80" w:type="dxa"/></w:tblCellMar></w:tblPr>'
        '</w:style>'
        '</w:styles>'
    )

    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Default Extension="png" ContentType="image/png"/>'
        '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
        '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
        "</Types>"
    )
    root_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
        "</Relationships>"
    )
    doc_rels_items = (
        '<Relationship Id="rIdStyles" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
        + "".join(
            f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="{mname}"/>'
            for rid, mname, _ in media_files
        )
    )
    doc_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        f"{doc_rels_items}</Relationships>"
    )

    with zipfile.ZipFile(docx_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", root_rels)
        zf.writestr("word/styles.xml", styles_xml)
        zf.writestr("word/document.xml", doc_xml)
        zf.writestr("word/_rels/document.xml.rels", doc_rels)
        for _, mname, mpath in media_files:
            zf.write(mpath, f"word/{mname}")

    # Automated ISO/IEC 29500-1 structural self-check on generated .docx
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    with zipfile.ZipFile(docx_path, "r") as zf:
        for xml_part in ("[Content_Types].xml", "_rels/.rels", "word/styles.xml", "word/document.xml", "word/_rels/document.xml.rels"):
            ET.fromstring(zf.read(xml_part))
        doc_root = ET.fromstring(zf.read("word/document.xml"))
        tbls = doc_root.findall(".//w:tbl", ns)
        for t_idx, tbl in enumerate(tbls, 1):
            grid = tbl.find("w:tblGrid", ns)
            if grid is None or not grid.findall("w:gridCol", ns):
                raise ValueError(f"DOCX table #{t_idx} missing mandatory ISO 29500 <w:tblGrid>!")
            for r_idx, tr in enumerate(tbl.findall("w:tr", ns), 1):
                if tr.find("w:trPr/w:cantSplit", ns) is None:
                    raise ValueError(f"DOCX table #{t_idx} row #{r_idx} missing <w:cantSplit/>!")

    print(f"Built {docx_path.name} ({docx_path.stat().st_size / 1024.0:.1f} KB, {len(media_files)} embedded 366-DPI PNG figures, {len(tbls)} ISO tblGrid+cantSplit tables, styles.xml, 1.0in APA 7 margins)")
    return docx_path


def main() -> None:
    chrome = find_chrome()

    # 1. Build 100%-parity pure-ASCII APA 7 LaTeX sources
    md_to_apa7_tex(
        PAPER_DIR / "manuscript-rdj.md",
        PAPER_DIR / "manuscript-rdj.tex",
        "Data Paper submitted to Research Data Journal for the Humanities and Social Sciences.",
    )
    md_to_apa7_tex(
        PAPER_DIR / "manuscript-working-paper.md",
        PAPER_DIR / "manuscript-working-paper.tex",
        "Working Paper and Technical Data Descriptor for CompBond Open Data v2026.12.7.",
    )

    # 2. Build clean publication-grade PDFs (zero internal draft tags!)
    compile_pdf(
        chrome,
        "manuscript-rdj.md",
        "manuscript-rdj.pdf",
        "Yang (2026) · CompBond Open Data v2026.12.7",
        "RESEARCH DATA JOURNAL FOR THE HUMANITIES AND SOCIAL SCIENCES · DATA PAPER",
        compact_rdj=True,
    )
    compile_pdf(
        chrome,
        "manuscript-working-paper.md",
        "manuscript-working-paper.pdf",
        "Yang (2026) · CompBond Open Data v2026.12.7 Working Paper",
        "WORKING PAPER & TECHNICAL DATA DESCRIPTOR · COMPBOND OPEN DATA v2026.12.7",
        compact_rdj=False,
    )

    # 3. Build native RDJ .docx manuscript
    build_rdj_docx(PAPER_DIR / "manuscript-rdj.md", PAPER_DIR / "manuscript-rdj.docx")


if __name__ == "__main__":
    main()
