#!/usr/bin/env python3
"""
Academic Publication-Grade PDF Typesetter for CompBond Paper 1
==============================================================
Compiles `manuscript-rdj.md` (Version A) and `manuscript-working-paper.md`
(Version B) into journal-ready PDFs with Booktabs three-line tables,
APA 7 hanging-indent bibliography, typographic math rendering, running
headers, page numbers, and lossless embedded CAVS 2.0 vector SVG figures.

Uses Python 3 standard library + Headless Chrome (no pdflatex required).
"""

from __future__ import annotations

import html
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import List, Optional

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


def render_math_expr(expr: str) -> str:
    """Convert clean LaTeX inline/display math expressions into typographic HTML."""
    s = expr.strip()
    # Replace \operatorname{...} and \text{...}
    s = re.sub(r"\\operatorname\{([^}]+)\}", r'<span class="math-op">\1</span>', s)
    s = re.sub(r"\\text\{([^}]+)\}", r'<span class="math-rm">\1</span>', s)
    # Replace \hat{\beta}
    s = s.replace(r"\hat{\beta}", "<i>&beta;&#770;</i>")
    # Replace \frac{a}{b}
    s = re.sub(
        r"\\frac\{([^}]+)\}\{([^}]+)\}",
        r'<span class="math-frac"><span class="num">\1</span><span class="den">\2</span></span>',
        s,
    )
    # Remove sizing delimiters
    s = s.replace(r"\left(", "(").replace(r"\right)", ")").replace(r"\!", "")
    # Greek & operators
    replacements = [
        (r"\times", "&times;"),
        (r"\div", "&divide;"),
        (r"\le", "&le;"),
        (r"\ge", "&ge;"),
        (r"\beta", "<i>&beta;</i>"),
        (r"\rho", "<i>&rho;</i>"),
        (r"\mu", "<i>&mu;</i>"),
        (r"\dots", "&hellip;"),
    ]
    for k, v in replacements:
        s = s.replace(k, v)
    # Subscripts & superscripts with braces _{...}, ^{...}
    s = re.sub(r"_\{([^}]+)\}", r"<sub>\1</sub>", s)
    s = re.sub(r"\^\{([^}]+)\}", r"<sup>\1</sup>", s)
    s = re.sub(r"_([A-Za-z0-9]+)", r"<sub>\1</sub>", s)
    s = re.sub(r"\^([0-9]+)", r"<sup>\1</sup>", s)
    # Italicize standalone math variable letters outside HTML tags
    parts = re.split(r"(<[^>]+>|&[a-zA-Z0-9#]+;)", s)
    out = []
    for p in parts:
        if p.startswith("<") or p.startswith("&"):
            out.append(p)
        else:
            p = re.sub(r"\b(n|r|R|t|p|U|z|H|N|SE)\b", r"<i>\1</i>", p)
            out.append(p)
    return '<span class="math">' + "".join(out) + "</span>"


def inline_md(text: str) -> str:
    """Convert inline markdown + LaTeX math + links + code to clean HTML."""
    # Protect inline code first
    code_slots: List[str] = []

    def _code(m: re.Match[str]) -> str:
        code_slots.append(f"<code>{html.escape(m.group(1))}</code>")
        return f"\x00CODE{len(code_slots)-1}\x00"

    t = re.sub(r"`([^`]+)`", _code, text)

    # Protect inline math $...$ (avoid matching currency like $50,000 or $1.30)
    math_slots: List[str] = []

    def _math(m: re.Match[str]) -> str:
        inner = m.group(1)
        math_slots.append(render_math_expr(inner))
        return f"\x00MATH{len(math_slots)-1}\x00"

    # Match genuine math spans containing \, =, _, ^, or single italic vars like $n = 50$
    t = re.sub(r"\$([^$\n]*?(?:[\\=_^<>]|\\times|\\beta|\\rho|\\div)[^$\n]*?)\$", _math, t)

    # Escape HTML safely
    t = html.escape(t)

    # Markdown links [label](url)
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r'<a href="\2">\1</a>', t)
    # Bare https URLs (inside References, etc.)
    t = re.sub(r"(?<!href=\")(?<!>)(https?://[^\s<)]+)", r'<a href="\1">\1</a>', t)

    # Bold & italic
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"\*(.+?)\*", r"<em>\1</em>", t)

    # Restore math & code slots
    for i, mhtml in enumerate(math_slots):
        t = t.replace(f"\x00MATH{i}\x00", mhtml)
    for i, chtml in enumerate(code_slots):
        t = t.replace(f"\x00CODE{i}\x00", chtml)
    return t


def md_to_academic_html(md_path: Path, running_title: str, version_badge: str) -> str:
    lines = md_path.read_text(encoding="utf-8").splitlines()
    title = ""
    meta_lines: List[str] = []
    body_blocks: List[str] = []

    i = 0
    # Parse title + frontmatter header lines up to first ---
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

    while i < len(lines):
        raw = lines[i]
        s = raw.strip()
        if not s or s == "---":
            i += 1
            continue

        # Display math $$...$$
        if s.startswith("$$") and s.endswith("$$") and len(s) > 4:
            expr = s[2:-2].strip()
            body_blocks.append(f'<div class="eq-block">{render_math_expr(expr)}</div>')
            i += 1
            continue

        # Headings
        if s.startswith("## "):
            flush_abstract()
            h = s[3:].strip()
            if h.lower() == "abstract":
                in_abstract = True
                i += 1
                continue
            in_references = h.lower() == "references"
            cls = ' class="ref-heading"' if in_references else ""
            body_blocks.append(f"<h2{cls}>{inline_md(h)}</h2>")
            i += 1
            continue
        if s.startswith("### "):
            flush_abstract()
            body_blocks.append(f"<h3>{inline_md(s[4:].strip())}</h3>")
            i += 1
            continue

        if in_abstract:
            if s.startswith("**Keywords:") or s.startswith("**JEL"):
                abstract_meta.append(s)
            else:
                abstract_paras.append(s)
            i += 1
            continue

        # Code block ```
        if s.startswith("```"):
            lang = s[3:].strip()
            code_lines: List[str] = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1  # skip closing ```
            body_blocks.append(
                f'<pre class="code-block" data-lang="{html.escape(lang)}"><code>{html.escape(chr(10).join(code_lines))}</code></pre>'
            )
            continue

        # Image ![caption](path)
        m_img = re.match(r"^!\[(.*?)\]\((.*?)\)$", s)
        if m_img:
            cap, rel_img = m_img.group(1), m_img.group(2)
            # Prefer lossless inline SVG if sibling .svg exists
            img_path = (PAPER_DIR / rel_img).resolve()
            svg_cand = img_path.with_suffix(".svg")
            if svg_cand.exists():
                svg_markup = svg_cand.read_text(encoding="utf-8")
                # Strip XML prolog for clean HTML5 inline SVG
                svg_markup = re.sub(r"<\?xml[^>]*\?>", "", svg_markup).strip()
                media_html = f'<div class="fig-svg">{svg_markup}</div>'
            else:
                media_html = f'<img src="{img_path.as_uri()}" alt="{html.escape(cap)}" />'
            body_blocks.append(
                f'<figure class="academic-figure">{media_html}'
                f"<figcaption>{inline_md(cap)}</figcaption></figure>"
            )
            i += 1
            continue

        # Markdown Table
        if s.startswith("|") and i + 1 < len(lines) and lines[i + 1].strip().startswith("|"):
            tbl_lines = [s]
            i += 1
            while i < len(lines) and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i].strip())
                i += 1
            # Optional table caption on next non-empty line (*Table N. ...*)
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

            nowrap_headers = {"tier", "epistemic tier", "rows", "cols", "fks", "states", "n", "fk", "period", "year"}
            col_nowrap = [
                (re.sub(r"[*_`]", "", h).strip().lower() in nowrap_headers) or (aligns[idx] == "right")
                for idx, h in enumerate(headers)
            ]
            nw_attr = ' class="nowrap"'

            thead = "<tr>" + "".join(
                f'<th style="text-align:{aligns[idx]}">{inline_md(h)}</th>'
                for idx, h in enumerate(headers)
            ) + "</tr>"
            tbody_rows = []
            for rln in tbl_lines[2:]:
                cells = [c.strip() for c in rln.strip("|").split("|")]
                is_total = any("Total" in c for c in cells[:1])
                tr_cls = ' class="total-row"' if is_total else ""
                tbody_rows.append(
                    f"<tr{tr_cls}>"
                    + "".join(
                        f'<td style="text-align:{aligns[idx] if idx < len(aligns) else "left"}"{nw_attr if (idx < len(col_nowrap) and col_nowrap[idx]) else ""}>{inline_md(c)}</td>'
                        for idx, c in enumerate(cells)
                    )
                    + "</tr>"
                )
            cap_tag = f'<div class="table-caption">{caption_html}</div>' if caption_html else ""
            body_blocks.append(
                f'<div class="table-wrap">{cap_tag}'
                f'<table class="booktabs"><thead>{thead}</thead><tbody>{"".join(tbody_rows)}</tbody></table></div>'
            )
            continue

        # Bullet list
        if s.startswith("- "):
            items = []
            while i < len(lines) and lines[i].strip().startswith("- "):
                segs: List[str] = [inline_md(lines[i].strip()[2:].strip())]
                i += 1
                # Continuation lines indented
                while i < len(lines) and lines[i].startswith("   ") and lines[i].strip() and not lines[i].strip().startswith("- "):
                    cont = lines[i].strip()
                    if cont.startswith("$$") and cont.endswith("$$"):
                        segs.append(f'<div class="eq-block">{render_math_expr(cont[2:-2])}</div>')
                    else:
                        segs.append(" " + inline_md(cont))
                    i += 1
                items.append(f"<li>{''.join(segs)}</li>")
            body_blocks.append("<ul>" + "".join(items) + "</ul>")
            continue

        # Numbered list
        if re.match(r"^\d+\.\s+", s):
            items = []
            while i < len(lines) and re.match(r"^\d+\.\s+", lines[i].strip()):
                segs: List[str] = [inline_md(re.sub(r"^\d+\.\s+", "", lines[i].strip()))]
                i += 1
                while i < len(lines) and lines[i].startswith("   ") and lines[i].strip() and not re.match(r"^\d+\.\s+", lines[i].strip()):
                    cont = lines[i].strip()
                    if cont.startswith("$$") and cont.endswith("$$"):
                        segs.append(f'<div class="eq-block">{render_math_expr(cont[2:-2])}</div>')
                    else:
                        segs.append(" " + inline_md(cont))
                    i += 1
                items.append(f"<li>{''.join(segs)}</li>")
            body_blocks.append("<ol>" + "".join(items) + "</ol>")
            continue

        # Reference paragraph or normal paragraph
        if in_references:
            body_blocks.append(f'<p class="ref-item">{inline_md(s)}</p>')
        else:
            # Keep bold lead-in labels attached to a following code block
            j_next = i + 1
            while j_next < len(lines) and not lines[j_next].strip():
                j_next += 1
            is_code_label = (
                j_next < len(lines)
                and lines[j_next].strip().startswith("```")
                and len(s) < 120
            )
            p_cls = ' class="code-label"' if is_code_label else ""
            body_blocks.append(f"<p{p_cls}>{inline_md(s)}</p>")
        i += 1

    flush_abstract()

    meta_html = "".join(f'<div class="meta-line">{inline_md(m)}</div>' for m in meta_lines)

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>{html.escape(title)}</title>
<style>
  @page {{
    size: letter;
    margin: 0.78in 0.78in 0.78in 0.78in;
    @top-left {{
      content: "{html.escape(running_title)}";
      font-family: -apple-system, "Helvetica Neue", Arial, sans-serif;
      font-size: 7.5pt;
      color: #5A6577;
      letter-spacing: 0.04em;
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
      font-size: 9pt;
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
    font-size: 9.7pt;
    line-height: 1.44;
    color: #1A202C;
    margin: 0;
    padding: 0;
    text-align: justify;
    hyphens: auto;
  }}
  .title-block {{
    border-top: 2.2pt solid #14263C;
    border-bottom: 1pt solid #D4CFC4;
    padding: 9pt 0 9pt 0;
    margin-bottom: 11pt;
    text-align: left;
  }}
  .version-kicker {{
    font-family: "SFMono-Regular", Menlo, monospace;
    font-size: 7.6pt;
    font-weight: 700;
    letter-spacing: 0.09em;
    text-transform: uppercase;
    color: #0F6A57;
    margin-bottom: 5pt;
  }}
  h1 {{
    font-family: Georgia, "Times New Roman", serif;
    font-size: 15.8pt;
    line-height: 1.22;
    font-weight: 700;
    color: #14263C;
    margin: 0 0 7pt 0;
    text-align: left;
  }}
  .meta-line {{
    font-family: -apple-system, "Helvetica Neue", Arial, sans-serif;
    font-size: 8.3pt;
    line-height: 1.38;
    color: #2D3748;
    margin: 1pt 0;
  }}
  .abstract-box {{
    background: #FAF9F6;
    border-left: 2.5pt solid #14263C;
    border-top: 0.6pt solid #E2DED5;
    border-right: 0.6pt solid #E2DED5;
    border-bottom: 0.6pt solid #E2DED5;
    padding: 9pt 12pt;
    margin: 0 0 12pt 0;
  }}
  .abstract-title {{
    font-family: -apple-system, "Helvetica Neue", Arial, sans-serif;
    font-size: 8.2pt;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #14263C;
    margin-bottom: 3.5pt;
  }}
  .abstract-box p {{
    font-size: 8.95pt;
    line-height: 1.40;
    margin: 0 0 4.5pt 0;
  }}
  .abstract-box p.abstract-meta {{
    font-family: -apple-system, "Helvetica Neue", Arial, sans-serif;
    font-size: 8.1pt;
    color: #2D3748;
    margin: 2.5pt 0 0 0;
    text-align: left;
  }}
  h2 {{
    font-family: Georgia, "Times New Roman", serif;
    font-size: 12.2pt;
    font-weight: 700;
    color: #14263C;
    border-bottom: 0.75pt solid #D4CFC4;
    padding-bottom: 2.5pt;
    margin: 15pt 0 7pt 0;
    break-after: avoid;
    text-align: left;
  }}
  h3 {{
    font-family: -apple-system, "Helvetica Neue", Arial, sans-serif;
    font-size: 10pt;
    font-weight: 700;
    color: #14263C;
    margin: 11pt 0 4pt 0;
    break-after: avoid;
    text-align: left;
  }}
  p {{ margin: 0 0 7pt 0; }}
  p.code-label {{
    margin: 7pt 0 3pt 0;
    break-after: avoid;
    page-break-after: avoid;
    text-align: left;
  }}
  ul, ol {{
    margin: 4pt 0 8pt 0;
    padding-left: 18pt;
  }}
  li {{
    margin-bottom: 4pt;
  }}
  a {{
    color: #14263C;
    text-decoration: underline;
    text-decoration-color: #9FB0C4;
    text-underline-offset: 1.5pt;
  }}
  code {{
    font-family: "SFMono-Regular", Menlo, Monaco, Consolas, monospace;
    font-size: 8.2pt;
    background: #F4F2EC;
    padding: 0.5pt 2.5pt;
    border-radius: 2pt;
    color: #14263C;
  }}
  pre.code-block {{
    font-family: "SFMono-Regular", Menlo, Monaco, Consolas, monospace;
    font-size: 7.5pt;
    line-height: 1.38;
    background: #FAF9F6;
    border: 0.75pt solid #D8D3C8;
    border-left: 2.2pt solid #0F6A57;
    padding: 7pt 9pt;
    margin: 7pt 0 10pt 0;
    white-space: pre-wrap;
    word-break: break-word;
    break-inside: avoid;
    text-align: left;
  }}
  pre.code-block code {{ background: none; padding: 0; font-size: 7.5pt; }}
  .table-wrap {{
    margin: 10pt 0 12pt 0;
    break-inside: avoid;
  }}
  .table-caption {{
    font-family: -apple-system, "Helvetica Neue", Arial, sans-serif;
    font-size: 8.5pt;
    font-weight: 600;
    color: #14263C;
    margin-bottom: 4pt;
    text-align: left;
  }}
  table.booktabs {{
    width: 100%;
    border-collapse: collapse;
    font-family: -apple-system, "Helvetica Neue", Arial, sans-serif;
    font-size: 7.8pt;
    line-height: 1.32;
    border-top: 1.5pt solid #14263C;
    border-bottom: 1.5pt solid #14263C;
  }}
  table.booktabs thead th {{
    background: #FAF9F6;
    color: #14263C;
    font-weight: 700;
    padding: 4.5pt 5pt;
    border-bottom: 0.9pt solid #14263C;
    vertical-align: bottom;
  }}
  table.booktabs tbody td {{
    padding: 3.6pt 5pt;
    border-bottom: 0.4pt solid #E6E2D9;
    vertical-align: top;
    text-align: left;
  }}
  table.booktabs th.nowrap,
  table.booktabs td.nowrap {{
    white-space: nowrap;
  }}
  table.booktabs tbody tr:nth-child(even) {{ background: #FCFBFA; }}
  table.booktabs tbody tr.total-row td {{
    border-top: 0.9pt solid #14263C;
    border-bottom: none;
    background: #F4F1EA;
    font-weight: 700;
  }}
  figure.academic-figure {{
    margin: 11pt 0 13pt 0;
    padding: 6pt 0 4pt 0;
    border-top: 0.6pt solid #E2DED5;
    border-bottom: 0.6pt solid #E2DED5;
    break-inside: avoid;
    text-align: center;
  }}
  figure.academic-figure .fig-svg svg,
  figure.academic-figure img {{
    width: 100%;
    height: auto;
    display: block;
    margin: 0 auto;
  }}
  figure.academic-figure figcaption {{
    font-family: -apple-system, "Helvetica Neue", Arial, sans-serif;
    font-size: 8.3pt;
    line-height: 1.38;
    color: #2D3748;
    margin-top: 5pt;
    text-align: left;
  }}
  .eq-block {{
    text-align: center;
    margin: 8pt 0;
    font-size: 10pt;
    break-inside: avoid;
  }}
  .math {{ font-family: Georgia, "Times New Roman", serif; }}
  .math-op, .math-rm {{ font-style: normal; font-size: 92%; }}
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
    font-size: 8.5pt;
    line-height: 1.34;
    padding-left: 0.34in;
    text-indent: -0.34in;
    margin-bottom: 3.4pt;
    text-align: left;
    word-break: break-word;
  }}
</style>
</head>
<body>
  <header class="title-block">
    <div class="version-kicker">{html.escape(version_badge)}</div>
    <h1>{inline_md(title)}</h1>
    {meta_html}
  </header>
  {"".join(body_blocks)}
</body>
</html>
"""


def compile_pdf(chrome: str, md_name: str, pdf_name: str, running_title: str, badge: str) -> Path:
    md_path = PAPER_DIR / md_name
    pdf_path = PAPER_DIR / pdf_name
    html_text = md_to_academic_html(md_path, running_title, badge)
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


def main() -> None:
    chrome = find_chrome()
    compile_pdf(
        chrome,
        "manuscript-rdj.md",
        "manuscript-rdj.pdf",
        "Yang (2026) · CompBond Open Data v2026.12.6 (RDJ Data Paper)",
        "VERSION A · RESEARCH DATA JOURNAL (RDJ) DATA PAPER · DIAMOND OA ($0 APC) · APA 7",
    )
    compile_pdf(
        chrome,
        "manuscript-working-paper.md",
        "manuscript-working-paper.pdf",
        "Yang (2026) · CompBond Open Data v2026.12.6 Working Paper",
        "VERSION B · FULL WORKING PAPER & TECHNICAL DATA DESCRIPTOR · SSRN / OSF / ZENODO",
    )


if __name__ == "__main__":
    main()
