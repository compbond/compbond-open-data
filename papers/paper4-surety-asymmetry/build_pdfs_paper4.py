#!/usr/bin/env python3
"""
Academic Typesetting Compiler for CompBond Paper 4 (PDF, Pure-ASCII APA 7 LaTeX, ISO 29500 DOCX)
=================================================================================================
Single-source-of-truth compiler transforming `manuscript-paper4.md` into:
  1. `manuscript-paper4.pdf` — Journal-ready Booktabs PDF via Headless Chrome with
     lossless inline vector SVGs, typographic math, formal Proposition boxes, APA 7
     hanging-indent bibliography, running headers, page numbers, and automated raw-LaTeX
     & stray-dollar leak guards.
  2. `manuscript-paper4.tex` — 100%-parity, pure 7-bit ASCII, true APA 7 (`biblatex`
     `style=apa`) LaTeX source with 100% 1-to-1 `references.bib` key parity and
     automated static syntax/brace/ASCII/citation verification.
  3. `manuscript-paper4.docx` — Native ISO/IEC 29500-1 OpenXML Word submission file
     (for JLE / JELS / Regulation & Governance / NAIC JIR portals) with embedded
     366-DPI PNGs, styled Proposition boxes, `<w:tblGrid>`/`<w:tblHeader/>`/`<w:cantSplit/>`
     Booktabs tables, `styles.xml`, and 1.0-inch APA 7 margins.

Zero third-party Python dependencies (Python 3.9+ stdlib + Headless Chrome).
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
from typing import List, Tuple
from xml.sax.saxutils import escape as xml_escape

PAPER_DIR = Path(__file__).resolve().parent


def find_chrome() -> str:
    for c in [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
    ]:
        if c and Path(c).exists():
            return str(c)
    raise RuntimeError("Google Chrome / Chromium not found for PDF rendering.")


# ---------------------------------------------------------------------------
# 1. Typographic HTML Math Engine & HTML/PDF Compiler
# ---------------------------------------------------------------------------

# Currency-safe unified inline math regex (shared across HTML/PDF, LaTeX, DOCX):
# Matches signed decimals ($+0.213$, $-0.0039$), bare math decimals ($0.152$),
# power-leading scientific notation ($10^{-6}\hat{\sigma}_{\Delta}^2 |C|$),
# digit-leading LaTeX expressions ($2 \times 2$, $0.1\zeta$, $0.1\zeta^*$),
# parenthesized math pairs ($(S,s)$), bracketed intervals ($[-0.031, +0.030]$, $[g-4, g-1]$),
# short binary exprs ($T - g$), single letters ($p$, $n$), and general non-digit LaTeX
# math expressions containing operators/commands.
# NEVER matches currency strings like $15,000, $50k, $1.5M, or spans across two currency amounts.
INLINE_MATH_RE = (
    r"(?<!\\)\$("
    r"[+\-\u2212]\d+(?:,\d{3})*(?:\.\d+)?"
    r"|\d+\.\d+"
    r"|\d+(?:\.\d+)?\^\{[^$\n]+\}[^$\n]*?(?<!\s)"
    r"|\d+(?:\.\d+)?\s*\\[A-Za-z]+[^$\n]*?(?<!\s)"
    r"|\d+/[A-Za-z](?:_[A-Za-z0-9]+)?"
    r"|[A-Za-z]+/[A-Za-z][^$\n]*?(?<!\s)"
    r"|[A-Za-z]+\([A-Za-z0-9+\-\u2212*,;\s]+\)"
    r"|\([A-Za-z0-9+\-\u2212,\s]+\)"
    r"|\[[A-Za-z0-9+\-\u2212.,\s]+\]"
    r"|[A-Za-z]\s*[+\-\u2212]\s*[A-Za-z0-9]+"
    r"|[A-Za-z]"
    r"|(?![0-9\s])[^$\n]*?(?:[\\=_^<>])[^$\n]*?(?<!\s)"
    r")\$"
)


def render_math_expr(expr: str) -> str:
    """Convert LaTeX inline/display math expressions into clean typographic HTML (zero raw LaTeX)."""
    s = expr.strip()
    if s == r"\times":
        return '<span class="math">&times;</span>'
    has_frac = r"\frac" in s
    # Handle \underbrace{...}_{...} cleanly (nested balanced braces)
    def _strip_underbrace(txt: str) -> str:
        while r"\underbrace{" in txt:
            idx = txt.find(r"\underbrace{")
            pos = idx + len(r"\underbrace{")
            depth = 1
            while pos < len(txt) and depth > 0:
                if txt[pos] == "{":
                    depth += 1
                elif txt[pos] == "}":
                    depth -= 1
                pos += 1
            inner = txt[idx + len(r"\underbrace{"):pos - 1]
            # Optional _{label}
            lbl = ""
            if pos + 1 < len(txt) and txt[pos:pos + 2] == "_{":
                lpos = pos + 2
                ldepth = 1
                while lpos < len(txt) and ldepth > 0:
                    if txt[lpos] == "{":
                        ldepth += 1
                    elif txt[lpos] == "}":
                        ldepth -= 1
                    lpos += 1
                lbl = txt[pos + 2:lpos - 1]
                pos = lpos
            rep = f'<span class="math-ub"><span class="ub-main">{inner}</span><span class="ub-lbl">{lbl}</span></span>' if lbl else inner
            txt = txt[:idx] + rep + txt[pos:]
        return txt

    s = _strip_underbrace(s)
    s = re.sub(r"\\operatorname\{([^}]+)\}", r'<span class="math-op">\1</span>', s)
    s = re.sub(r"\\text\{([^}]+)\}", lambda m: '<span class="math-rm">' + m.group(1).replace("--", "&ndash;") + "</span>", s)
    s = re.sub(r"\\mathbf\{([^}]+)\}", r'<span class="math-bf">\1</span>', s)
    s = re.sub(r"\\mathcal\{([A-Za-z])\}", r'<span class="math-cal">\1</span>', s)
    s = s.replace(r"\mathbb{R}", '<span class="math-bb">&#8477;</span>')
    s = s.replace(r"\mathbb{E}", '<span class="math-bb">&#120124;</span>')
    s = s.replace(r"\mathbb{1}", '<span class="math-bf">1</span>')
    s = s.replace(r"\widehat{", r"\hat{")

    # Composite accented variables using crisp centered CSS diacritics (no Georgia combining-mark gaps)
    s = s.replace(r"\bar{\tilde{Y}}", '<span class="math-bartilde"><i>Y</i></span>')
    s = s.replace(r"\tilde{Y}", '<span class="math-tilde"><i>Y</i></span>')
    s = s.replace(r"\tilde{L}", '<span class="math-tilde"><i>L</i></span>')
    s = re.sub(r"\\tilde\{([A-Za-z]+)\}", r'<span class="math-tilde"><i>\1</i></span>', s)
    s = s.replace(r"\hat{\Sigma}", '<span class="math-hat">&Sigma;</span>')
    s = s.replace(r"\hat{\rho}", '<span class="math-hat"><i>&rho;</i></span>')
    s = s.replace(r"\hat{\beta}", '<span class="math-hat"><i>&beta;</i></span>')
    s = s.replace(r"\hat{\gamma}", '<span class="math-hat"><i>&gamma;</i></span>')
    s = s.replace(r"\exp", '<span class="math-op">exp</span>')
    s = s.replace(r"\hat{\tau}", '<span class="math-hat"><i>&tau;</i></span>')
    s = s.replace(r"\hat{\omega}", '<span class="math-hat"><i>&omega;</i></span>')
    s = s.replace(r"\hat{\lambda}", '<span class="math-hat"><i>&lambda;</i></span>')
    s = s.replace(r"\hat{\sigma}", '<span class="math-hat"><i>&sigma;</i></span>')
    s = s.replace(r"\hat{\theta}", '<span class="math-hat"><i>&theta;</i></span>')
    s = s.replace(r"\hat{\delta}", '<span class="math-hat"><i>&delta;</i></span>')
    s = s.replace(r"\hat{\mu}", '<span class="math-hat"><i>&mu;</i></span>')
    s = s.replace(r"\hat{\eta}", '<span class="math-hat"><i>&eta;</i></span>')
    s = s.replace(r"\hat{\pi}", '<span class="math-hat"><i>&pi;</i></span>')
    s = s.replace(r"\tilde{\alpha}", '<span class="math-tilde"><i>&alpha;</i></span>')
    s = s.replace(r"\tilde{\Sigma}", '<span class="math-tilde">&Sigma;</span>')
    s = s.replace(r"\tilde{\epsilon}", '<span class="math-tilde"><i>&epsilon;</i></span>')
    s = re.sub(r"\\hat\{(<span class=\"math-rm\">[^<]+</span>)\}", r'<span class="math-hat math-hat-wide">\1</span>', s)
    s = re.sub(r"\\hat\{([A-Za-z]+)\}", r'<span class="math-hat"><i>\1</i></span>', s)

    # Overbar, underbar & dot
    s = s.replace(r"\bar{\theta}", '<span class="math-bar"><i>&theta;</i></span>')
    s = s.replace(r"\bar{\delta}", '<span class="math-bar"><i>&delta;</i></span>')
    s = s.replace(r"\bar{\kappa}", '<span class="math-bar"><i>&kappa;</i></span>')
    s = s.replace(r"\bar{\Pi}", '<span class="math-bar">&Pi;</span>')
    s = s.replace(r"\underline{\theta}", '<span class="math-ubar"><i>&theta;</i></span>')
    s = re.sub(r"\\bar\{([A-Za-z]+)\}", r'<span class="math-bar"><i>\1</i></span>', s)
    s = re.sub(r"\\underline\{([A-Za-z]+)\}", r'<span class="math-ubar"><i>\1</i></span>', s)
    s = re.sub(r"\\dot\{([A-Za-z]+)\}", r'<span class="math-dot"><i>\1</i></span>', s)

    # Balanced-brace Fractions (handles nested subscripts like K_{\text{leg}}, \bar{\Pi}_{\text{marg}}!)
    def _parse_fracs_html(txt: str) -> str:
        while r"\frac{" in txt:
            idx = txt.find(r"\frac{")
            pos = idx + len(r"\frac{")
            depth = 1
            while pos < len(txt) and depth > 0:
                if txt[pos] == "{":
                    depth += 1
                elif txt[pos] == "}":
                    depth -= 1
                pos += 1
            num = txt[idx + len(r"\frac{"):pos - 1]
            while pos < len(txt) and txt[pos] == " ":
                pos += 1
            if pos >= len(txt) or txt[pos] != "{":
                break
            dstart = pos + 1
            pos = dstart
            depth = 1
            while pos < len(txt) and depth > 0:
                if txt[pos] == "{":
                    depth += 1
                elif txt[pos] == "}":
                    depth -= 1
                pos += 1
            den = txt[dstart:pos - 1]
            rep = f'<span class="math-frac"><span class="num">{num}</span><span class="den">{den}</span></span>'
            txt = txt[:idx] + rep + txt[pos:]
        return txt

    s = _parse_fracs_html(s)

    s = (
        s.replace(r"\Big\{", "{").replace(r"\Big\}", "}")
        .replace(r"\Bigl\{", "{").replace(r"\Bigr\}", "}")
        .replace(r"\Bigl[", "[").replace(r"\Bigr]", "]")
        .replace(r"\Bigl(", "(").replace(r"\Bigr)", ")")
        .replace(r"\Big[", "[").replace(r"\Big]", "]")
        .replace(r"\Big(", "(").replace(r"\Big)", ")")
        .replace(r"\bigl[", "[").replace(r"\bigr]", "]")
        .replace(r"\bigl(", "(").replace(r"\bigr)", ")")
        .replace(r"\big[", "[").replace(r"\big]", "]")
        .replace(r"\big(", "(").replace(r"\big)", ")")
        .replace(r"\big|", "|").replace(r"\Big|", "|")
    )
    if has_frac:
        s = (
            s.replace(r"\left(", '<span class="math-bigp">(</span>')
            .replace(r"\right)", '<span class="math-bigp">)</span>')
            .replace(r"\left[", '<span class="math-bigp">[</span>')
            .replace(r"\right]", '<span class="math-bigp">]</span>')
            .replace(r"\left\{", '<span class="math-bigp">{</span>')
            .replace(r"\right\}", '<span class="math-bigp">}</span>')
        )
    else:
        s = (
            s.replace(r"\left(", "(")
            .replace(r"\right)", ")")
            .replace(r"\left[", "[")
            .replace(r"\right]", "]")
            .replace(r"\left\{", "{")
            .replace(r"\right\}", "}")
        )

    s = s.replace("{,}", ",").replace(r"\!", "").replace(r"\,", "&thinsp;").replace(r"\;", "&ensp;").replace(r"\qquad", "&emsp;&emsp;").replace(r"\quad", "&emsp;")
    s = re.sub(r"\s*\\times\s*", " &times; ", s)

    # Norms, operators, and symbols
    s = s.replace(r"\Vert", "&#8214;").replace(r"\|", "&#8214;")
    s = s.replace(r"\arg\min", '<span class="math-op">arg&thinsp;min</span>')
    s = s.replace(r"\min", '<span class="math-op">min</span>')
    s = s.replace(r"\max", '<span class="math-op">max</span>')
    s = s.replace(r"\lim", '<span class="math-op">lim</span>')
    s = s.replace(r"\Pr", '<span class="math-op">Pr</span>')
    s = s.replace(r"\sum", '<span class="math-sum">&sum;</span>')
    s = s.replace(r"\int", '<span class="math-sum">&int;</span>')

    replacements = [
        (r"\div", "&divide;"),
        (r"\ll", "&#8810;"),
        (r"\gg", "&#8811;"),
        (r"\le", "&le;"),
        (r"\ge", "&ge;"),
        (r"\ne", "&ne;"),
        (r"\pm", "&plusmn;"),
        (r"\equiv", "&equiv;"),
        (r"\implies", "&rArr;"),
        (r"\mapsto", "&#x21A6;"),
        (r"\sim", "&sim;"),
        (r"\approx", "&approx;"),
        (r"\propto", "&prop;"),
        (r"\subset", "&sub;"),
        (r"\succ", "&#8827;"),
        (r"\ast", "&#8727;"),
        (r"\setminus", "&#8726;"),
        (r"\mid", "|"),
        (r"\nabla", "&nabla;"),
        (r"\infty", "&infin;"),
        (r"\square", "&#9633;"),
        (r"\in", "&isin;"),
        (r"\to", "&rarr;"),
        (r"\rightarrow", "&rarr;"),
        (r"\downarrow", "&darr;"),
        (r"\uparrow", "&uarr;"),
        (r"\iff", "&hArr;"),
        (r"\cdot", "&middot;"),
        (r"\partial", "&part;"),
        (r"\Delta", "&Delta;"),
        (r"\Lambda", "&Lambda;"),
        (r"\Sigma", "&Sigma;"),
        (r"\Omega", "&Omega;"),
        (r"\Phi", "&Phi;"),
        (r"\phi", "<i>&phi;</i>"),
        (r"\psi", "<i>&psi;</i>"),
        (r"\eta", "<i>&eta;</i>"),
        (r"\Pi", "&Pi;"),
        (r"\chi", "<i>&chi;</i>"),
        (r"\varepsilon", "<i>&epsilon;</i>"),
        (r"\alpha", "<i>&alpha;</i>"),
        (r"\beta", "<i>&beta;</i>"),
        (r"\gamma", "<i>&gamma;</i>"),
        (r"\delta", "<i>&delta;</i>"),
        (r"\kappa", "<i>&kappa;</i>"),
        (r"\pi", "<i>&pi;</i>"),
        (r"\rho", "<i>&rho;</i>"),
        (r"\mu", "<i>&mu;</i>"),
        (r"\tau", "<i>&tau;</i>"),
        (r"\omega", "<i>&omega;</i>"),
        (r"\lambda", "<i>&lambda;</i>"),
        (r"\sigma", "<i>&sigma;</i>"),
        (r"\theta", "<i>&theta;</i>"),
        (r"\zeta", "<i>&zeta;</i>"),
        (r"\ell", "&#8467;"),
        (r"\ln", '<span class="math-op">ln</span>'),
        (r"\sqrt{3}", "&radic;3"),
        (r"\dots", "&hellip;"),
        (r"\{", "{"),
        (r"\}", "}"),
        (r"\%", "%"),
        (r"\$", "$"),
    ]
    for k, v in replacements:
        s = s.replace(k, v)

    # Subscripts & superscripts (multiple passes for nested/chained scripts; never mangle HTML tag attributes!)
    def _safe_minus(frag: str) -> str:
        return "".join(tok if tok.startswith("<") else tok.replace("-", "&minus;") for tok in re.split(r"(<[^>]+>)", frag))

    for _ in range(3):
        s = re.sub(r"_\{([^{}]+)\}", lambda m: "<sub>" + _safe_minus(m.group(1)) + "</sub>", s)
        s = re.sub(r"\^\{([^{}]+)\}", lambda m: "<sup>" + _safe_minus(m.group(1)) + "</sup>", s)
    s = re.sub(r"_([A-Za-z0-9]+|[+\-])", lambda m: "<sub>" + m.group(1).replace("-", "&minus;") + "</sub>", s)
    s = re.sub(r"\^(-?[0-9]+|\*+|[A-Za-z])", lambda m: "<sup>" + m.group(1).replace("-", "&minus;") + "</sup>", s)

    parts = re.split(r"(<[^>]+>|&[a-zA-Z0-9#]+;)", s)
    out = []
    for p in parts:
        if p.startswith("<") or p.startswith("&"):
            out.append(p)
        else:
            p = re.sub(r"\b(n|r|R|t|p|P|U|z|H|K|N|G|T|B|S|I|V|W|L|C|D|M|A|F|Y|X|a|b|d|f|u|v|w|x|h|k|s|g|e|i|j|c|q)\b", r"<i>\1</i>", p)
            p = re.sub(r"(^|[\s=(\[,])-(?=[0-9A-Za-z<])", r"\1&minus;", p)
            p = re.sub(r"(?<=[0-9A-Za-z>])-(?=[0-9A-Za-z<])", "&minus;", p)
            p = p.replace(" - ", " &minus; ").replace("\u2212", "&minus;")
            out.append(p)
    return '<span class="math">' + "".join(out) + "</span>"


def inline_md(text: str, soft_break_code: bool = False) -> str:
    """Convert inline markdown + LaTeX math + links + code to clean HTML."""
    code_slots: List[str] = []

    def _code(m: re.Match[str]) -> str:
        raw_code = m.group(1)
        esc_code = html.escape(raw_code)
        if soft_break_code or len(raw_code) >= 18:
            esc_code = esc_code.replace("/", "/<wbr>").replace("_", "_<wbr>")
        code_slots.append(f"<code>{esc_code}</code>")
        return f"\x00CODE{len(code_slots)-1}\x00"

    t = re.sub(r"`([^`]+)`", _code, text)

    math_slots: List[str] = []

    def _math(m: re.Match[str]) -> str:
        math_slots.append(render_math_expr(m.group(1)))
        return f"\x00MATH{len(math_slots)-1}\x00"

    t = re.sub(INLINE_MATH_RE, _math, t)

    t = html.escape(t)
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r'<a href="\2">\1</a>', t)
    t = re.sub(r"(?<!href=\")(?<!>)(https?://[^\s<)]+)", r'<a href="\1">\1</a>', t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"\*(.+?)\*", r"<em>\1</em>", t)
    t = re.sub(r"(?<=[\s=(\[,])-(?=[0-9]+\.[0-9])", "&minus;", t)
    t = "".join(
        seg if seg.startswith("<") else seg.replace("CompBond", '<span class="nowrap">CompBond</span>')
        for seg in re.split(r"(<[^>]+>)", t)
    )

    for i, mhtml in enumerate(math_slots):
        t = t.replace(f"\x00MATH{i}\x00", mhtml)
    for i, chtml in enumerate(code_slots):
        t = t.replace(f"\x00CODE{i}\x00", chtml)
    return t


def md_to_academic_html(md_path: Path, running_title: str, header_kicker: str) -> str:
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
    abstract_paras: List[str] = []

    def flush_abstract() -> None:
        nonlocal in_abstract
        if not in_abstract:
            return
        in_abstract = False
        body_blocks.append(
            '<section class="abstract-box">'
            '<div class="abstract-title">Abstract</div>'
            + "".join(f"<p>{inline_md(p)}</p>" for p in abstract_paras)
            + "</section>"
        )

    while i < len(lines):
        raw = lines[i]
        s = raw.strip()
        if not s or s == "---" or (s.startswith("<!--") and s.endswith("-->")):
            i += 1
            continue

        if s.startswith("$$") and s.endswith("$$") and len(s) > 4:
            body_blocks.append(f'<div class="eq-block">{render_math_expr(s[2:-2].strip())}</div>')
            i += 1
            continue

        if s.startswith("> "):
            bq_items = []
            while i < len(lines) and lines[i].strip().startswith("> "):
                b_txt = lines[i].strip()[2:].strip()
                if b_txt.startswith("$$") and b_txt.endswith("$$") and len(b_txt) > 4:
                    bq_items.append(f'<div class="eq-block">{render_math_expr(b_txt[2:-2].strip())}</div>')
                elif b_txt:
                    bq_items.append(f"<p>{inline_md(b_txt)}</p>")
                i += 1
            body_blocks.append('<blockquote class="prop-box">' + "".join(bq_items) + "</blockquote>")
            continue

        if s.startswith("## "):
            flush_abstract()
            h = s[3:].strip()
            hl = h.lower()
            if hl == "abstract":
                in_abstract = True
                i += 1
                continue
            in_references = hl == "references"
            cls = ' class="ref-heading"' if in_references else (' class="page-break-before"' if hl.startswith("appendix a") else "")
            body_blocks.append(f"<h2{cls}>{inline_md(h)}</h2>")
            i += 1
            continue

        if s.startswith("### "):
            flush_abstract()
            body_blocks.append(f"<h3>{inline_md(s[4:].strip())}</h3>")
            i += 1
            continue

        if in_abstract:
            abstract_paras.append(s)
            i += 1
            continue

        m_img = re.match(r"^!\[(.*?)\]\((.*?)\)$", s)
        if m_img:
            cap, rel_img = m_img.group(1), m_img.group(2)
            img_path = (PAPER_DIR / rel_img).resolve()
            svg_cand = img_path.with_suffix(".svg")
            if svg_cand.exists():
                svg_markup = re.sub(r"<\?xml[^>]*\?>", "", svg_cand.read_text(encoding="utf-8")).strip()
                media_html = f'<div class="fig-svg">{svg_markup}</div>'
            else:
                media_html = f'<img src="{img_path.as_uri()}" alt="{html.escape(cap)}" />'
            body_blocks.append(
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
            while j < len(lines) and (not lines[j].strip() or (lines[j].strip().startswith("<!--") and lines[j].strip().endswith("-->"))):
                j += 1
            if j < len(lines) and lines[j].strip().startswith("*Table "):
                caption_html = inline_md(lines[j].strip().strip("*"))
                i = j + 1

            headers = [c.strip() for c in tbl_lines[0].strip("|").split("|")]
            aligns_raw = [c.strip() for c in tbl_lines[1].strip("|").split("|")]
            aligns = [
                "right" if (a.endswith(":") and not a.startswith(":")) else ("center" if (a.startswith(":") and a.endswith(":")) else "left")
                for a in aligns_raw
            ]
            ncols = len(headers)
            dense_cls = " very-dense-table" if ncols >= 9 else (" dense-table" if ncols >= 7 else "")

            thead = "<tr>" + "".join(
                f'<th style="text-align:{aligns[idx]}">{inline_md(h)}</th>'
                for idx, h in enumerate(headers)
            ) + "</tr>"
            tbody_rows = []
            for rln in tbl_lines[2:]:
                cells = [c.strip() for c in rln.strip("|").split("|")]
                is_panel = len(cells) > 1 and cells[0].startswith("**Panel") and all(c == "" for c in cells[1:])
                is_subhead = len(cells) > 1 and cells[0].startswith("**Panel") and any(c != "" for c in cells[1:])
                if is_panel:
                    tbody_rows.append(f'<tr class="panel-row"><td colspan="{ncols}">{inline_md(cells[0])}</td></tr>')
                elif is_subhead:
                    tbody_rows.append(
                        '<tr class="subhead-row">'
                        + "".join(
                            f'<td style="text-align:{aligns[idx] if idx < len(aligns) else "left"}">{inline_md(c)}</td>'
                            for idx, c in enumerate(cells)
                        )
                        + "</tr>"
                    )
                else:
                    is_bold_row = (
                        cells[0].startswith("**Primary:")
                        or cells[0].startswith("**Size DDD")
                        or cells[0].startswith("**DDD ")
                        or cells[0].startswith("**All 50 States**")
                        or cells[0].startswith("None (Full")
                        or cells[0].startswith("**California (CBP")
                    )
                    tr_cls = ' class="highlight-row"' if is_bold_row else ""
                    tbody_rows.append(
                        f"<tr{tr_cls}>"
                        + "".join(
                            f'<td style="text-align:{aligns[idx] if idx < len(aligns) else "left"}">{inline_md(c)}</td>'
                            for idx, c in enumerate(cells)
                        )
                        + "</tr>"
                    )
            cap_tag = f'<div class="table-caption">{caption_html}</div>' if caption_html else ""
            body_blocks.append(
                f'<div class="table-wrap">{cap_tag}'
                f'<table class="booktabs{dense_cls}"><thead>{thead}</thead><tbody>{"".join(tbody_rows)}</tbody></table></div>'
            )
            continue

        if s.startswith("- "):
            items = []
            while i < len(lines) and lines[i].strip().startswith("- "):
                segs = [inline_md(lines[i].strip()[2:].strip())]
                i += 1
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
            body_blocks.append("<ol>" + "".join(items) + "</ol>")
            continue

        if in_references:
            body_blocks.append(f'<p class="ref-item">{inline_md(s)}</p>')
        else:
            body_blocks.append(f"<p>{inline_md(s)}</p>")
        i += 1

    flush_abstract()
    meta_html = "\n".join(f'<div class="meta-line">{inline_md(m)}</div>' for m in meta_lines)
    title_html = inline_md(title)

    running_title_css = running_title.replace("\\", "\\\\").replace('"', '\\"')
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>{html.escape(title)}</title>
<style>
  @page {{
    size: letter;
    margin: 0.82in 0.78in 0.82in 0.78in;
    @top-left {{
      content: "{running_title_css}";
      font-family: Georgia, "Times New Roman", serif;
      font-size: 7.8pt;
      color: #64748B;
      border-bottom: 0.4pt solid #CBD5E1;
      padding-bottom: 4pt;
      margin-bottom: 10pt;
    }}
    @top-right {{
      content: "Page " counter(page) " of " counter(pages);
      font-family: Georgia, "Times New Roman", serif;
      font-size: 7.8pt;
      color: #64748B;
      border-bottom: 0.4pt solid #CBD5E1;
      padding-bottom: 4pt;
      margin-bottom: 10pt;
    }}
  }}
  @page :first {{
    @top-left {{ content: none; border-bottom: none; }}
    @top-right {{ content: none; border-bottom: none; }}
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: Georgia, "Times New Roman", serif;
    font-size: 9.55pt;
    line-height: 1.43;
    color: #1A202C;
    margin: 0;
    padding: 0;
    text-align: justify;
    hyphens: auto;
    -webkit-hyphens: auto;
  }}
  a {{
    color: #1B365D;
    text-decoration: none;
    hyphens: none;
    -webkit-hyphens: none;
    overflow-wrap: anywhere;
  }}
  .nowrap {{ white-space: nowrap; }}
  header.title-block {{
    border-bottom: 1.5pt solid #1B365D;
    padding-bottom: 10pt;
    margin-bottom: 12pt;
    text-align: left;
    hyphens: none;
  }}
  .header-kicker {{
    font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
    font-size: 7.6pt;
    font-weight: 700;
    letter-spacing: 0.8pt;
    text-transform: uppercase;
    color: #0D7360;
    margin-bottom: 5pt;
  }}
  h1 {{
    font-size: 14.5pt;
    line-height: 1.24;
    color: #111827;
    margin: 0 0 8pt 0;
    font-weight: 700;
    text-align: left;
    hyphens: none;
  }}
  .meta-line {{
    font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
    font-size: 8.2pt;
    line-height: 1.38;
    color: #334155;
    margin: 1.5pt 0;
  }}
  .abstract-box {{
    background: #F8FAFC;
    border-left: 2.5pt solid #1B365D;
    padding: 9pt 12pt;
    margin: 10pt 0 13pt 0;
  }}
  .abstract-title {{
    font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
    font-size: 8.5pt;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.6pt;
    color: #1B365D;
    margin-bottom: 4pt;
  }}
  .abstract-box p {{
    font-size: 8.75pt;
    line-height: 1.37;
    margin: 0 0 4pt 0;
  }}
  blockquote.prop-box {{
    background: #FAFBFD;
    border-left: 2.4pt solid #1B365D;
    border-top: 0.4pt solid #E2E8F0;
    border-right: 0.4pt solid #E2E8F0;
    border-bottom: 0.4pt solid #E2E8F0;
    padding: 7pt 11pt;
    margin: 8pt 0 10pt 0;
    break-inside: avoid;
    page-break-inside: avoid;
  }}
  blockquote.prop-box p {{
    margin: 0 0 3.2pt 0;
    font-size: 9.25pt;
    line-height: 1.42;
    color: #111827;
  }}
  blockquote.prop-box p:last-child {{ margin-bottom: 0; }}
  .math-cal {{ font-family: "Times New Roman", Georgia, serif; font-style: italic; font-weight: 600; }}
  .math-ub {{
    display: inline-flex;
    flex-direction: column;
    align-items: center;
    vertical-align: middle;
    margin: 0 2pt;
  }}
  .math-ub .ub-main {{
    border-bottom: 0.75pt solid #475569;
    padding-bottom: 1.5pt;
  }}
  .math-ub .ub-lbl {{
    font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
    font-size: 6.6pt;
    color: #475569;
    margin-top: 1.5pt;
    font-style: normal;
  }}
  h2 {{
    font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
    font-size: 11.2pt;
    font-weight: 700;
    color: #1B365D;
    margin: 15pt 0 6pt 0;
    padding-bottom: 2.5pt;
    border-bottom: 0.6pt solid #CBD5E1;
    break-after: avoid;
    page-break-after: avoid;
    text-align: left;
    hyphens: none;
  }}
  h2.page-break-before, h2.ref-heading {{
    page-break-before: always;
    break-before: page;
  }}
  h3 {{
    font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
    font-size: 9.9pt;
    font-weight: 700;
    color: #1E293B;
    margin: 11pt 0 4pt 0;
    break-after: avoid;
    page-break-after: avoid;
    text-align: left;
    hyphens: none;
  }}
  p {{ margin: 0 0 5.5pt 0; orphans: 3; widows: 3; }}
  ul, ol {{ margin: 3.5pt 0 6.2pt 0; padding-left: 17pt; }}
  li {{ margin-bottom: 3.3pt; }}
  code {{
    font-family: "SFMono-Regular", Menlo, Consolas, monospace;
    font-size: 8.1pt;
    background: #F1F5F9;
    padding: 0.5pt 2.4pt;
    border-radius: 2pt;
    color: #0F172A;
    hyphens: none;
    overflow-wrap: break-word;
  }}
  .eq-block {{
    text-align: center;
    margin: 5.5pt 0 7pt 0;
    padding: 3.5pt 8pt;
    font-size: 9.4pt;
    break-inside: avoid;
  }}
  .math {{ font-family: "Times New Roman", "STIXGeneral", Georgia, serif; font-variant-numeric: lining-nums; }}
  .math-op, .math-rm {{ font-style: normal; }}
  .math-bf {{ font-style: normal; font-weight: 700; }}
  .math-bb {{ font-family: "STIXGeneral", "Apple Symbols", "Cambria Math", Georgia, serif; font-style: normal; }}
  .math-bar {{
    display: inline-block;
    border-top: 0.62pt solid #1A202C;
    line-height: 1.02;
    padding-top: 0.04em;
  }}
  .math-ubar {{
    display: inline-block;
    border-bottom: 0.62pt solid #1A202C;
    line-height: 1.02;
    padding-bottom: 0.02em;
  }}
  .math-hat, .math-tilde, .math-bartilde, .math-dot {{
    position: relative;
    display: inline-block;
    line-height: 1.05;
  }}
  .math-dot::after {{
    content: "\\02D9";
    position: absolute;
    left: 56%;
    top: -0.34em;
    transform: translateX(-50%);
    font-style: normal;
    font-size: 105%;
    line-height: 1;
    pointer-events: none;
  }}
  .math-hat::after {{
    content: "\\02C6";
    position: absolute;
    left: 54%;
    top: -0.34em;
    transform: translateX(-50%);
    font-style: normal;
    font-size: 90%;
    line-height: 1;
    pointer-events: none;
  }}
  .math-hat-wide::after {{
    left: 50%;
    top: -0.38em;
    transform: translateX(-50%) scaleX(1.8);
    font-size: 84%;
  }}
  .math-tilde::after {{
    content: "\\02DC";
    position: absolute;
    left: 55%;
    top: -0.34em;
    transform: translateX(-50%);
    font-style: normal;
    font-size: 94%;
    line-height: 1;
    pointer-events: none;
  }}
  .math-bartilde::after {{
    content: "\\02DC";
    position: absolute;
    left: 55%;
    top: -0.32em;
    transform: translateX(-50%);
    font-style: normal;
    font-size: 92%;
    line-height: 1;
    pointer-events: none;
  }}
  .math-bartilde::before {{
    content: "";
    position: absolute;
    left: 8%;
    right: 4%;
    top: -0.28em;
    border-top: 0.6pt solid #1A202C;
    pointer-events: none;
  }}
  .math-sum {{ font-size: 118%; vertical-align: -1pt; }}
  .math-bigp {{ font-size: 122%; vertical-align: -1pt; }}
  sub, sup {{ font-size: 72%; line-height: 0; position: relative; vertical-align: baseline; }}
  sup {{ top: -0.42em; }}
  sub {{ bottom: -0.22em; }}
  .math-frac {{
    display: inline-flex;
    flex-direction: column;
    vertical-align: middle;
    text-align: center;
    margin: 0 2pt;
    font-size: 86%;
    line-height: 1.12;
  }}
  .math-frac .num {{ border-bottom: 0.65pt solid #1A202C; padding: 0 3pt 1pt 3pt; }}
  .math-frac .den {{ padding: 1pt 3pt 0 3pt; }}
  .academic-figure {{
    margin: 10pt 0 11pt 0;
    text-align: center;
    break-inside: avoid;
    page-break-inside: avoid;
  }}
  .fig-svg svg {{ width: 100%; height: auto; display: block; margin: 0 auto; }}
  figcaption {{
    font-size: 8.2pt;
    line-height: 1.35;
    color: #334155;
    text-align: justify;
    margin-top: 5pt;
    padding-top: 3pt;
    border-top: 0.4pt solid #E2E8F0;
  }}
  .table-wrap {{
    margin: 9pt 0 11pt 0;
    break-inside: avoid;
    page-break-inside: avoid;
  }}
  .table-caption {{
    font-size: 8.3pt;
    line-height: 1.34;
    color: #334155;
    text-align: justify;
    margin-bottom: 4pt;
  }}
  table.booktabs {{
    width: 100%;
    border-collapse: collapse;
    font-size: 7.9pt;
    line-height: 1.27;
    border-top: 1.2pt solid #111827;
    border-bottom: 1.2pt solid #111827;
    font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
  }}
  table.booktabs.dense-table {{
    font-size: 7.25pt;
    line-height: 1.23;
  }}
  table.booktabs.very-dense-table {{
    font-size: 6.75pt;
    line-height: 1.20;
  }}
  table.booktabs th {{
    font-weight: 700;
    color: #111827;
    padding: 3.6pt 3.5pt;
    border-bottom: 0.75pt solid #334155;
    vertical-align: bottom;
    hyphens: none;
  }}
  table.booktabs.very-dense-table th,
  table.booktabs.very-dense-table td {{
    padding: 2.7pt 2.8pt;
  }}
  table.booktabs td {{
    padding: 2.9pt 3.5pt;
    border-bottom: 0.35pt solid #E2E8F0;
    vertical-align: top;
    color: #1E293B;
    hyphens: none;
  }}
  table.booktabs tr:last-child td {{ border-bottom: none; }}
  table.booktabs tr.panel-row td {{
    background: #F8FAFC;
    font-weight: 700;
    color: #1B365D;
    padding-top: 4.5pt;
    padding-bottom: 3.2pt;
    border-top: 0.6pt solid #CBD5E1;
  }}
  table.booktabs tr.subhead-row td {{
    background: #F1F5F9;
    font-weight: 700;
    color: #111827;
    padding-top: 4.2pt;
    padding-bottom: 3.4pt;
    border-top: 0.9pt solid #334155;
    border-bottom: 0.75pt solid #334155;
    vertical-align: bottom;
  }}
  table.booktabs tr.highlight-row td {{
    background: #F1F5F9;
    font-weight: 600;
  }}
  p.ref-item {{
    font-size: 7.45pt;
    line-height: 1.24;
    padding-left: 0.26in;
    text-indent: -0.26in;
    margin-bottom: 2.2pt;
    text-align: left;
    word-break: break-word;
    hyphens: none;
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


def compile_pdf(chrome: str, md_name: str, pdf_name: str, running_title: str, kicker: str) -> Path:
    md_path = PAPER_DIR / md_name
    pdf_path = PAPER_DIR / pdf_name
    html_text = md_to_academic_html(md_path, running_title, kicker)
    # Automated leak guard: fail immediately if ANY raw LaTeX command or stray math '$' leaks into HTML prose
    leaked = re.findall(
        r"\\(?:frac|underbrace|mathcal|Big|big|times|div|alpha|beta|gamma|delta|varepsilon|kappa|pi|Pi|Phi|phi|psi|Lambda|Sigma|Omega|rho|tau|omega|lambda|sigma|theta|zeta|hat|widehat|tilde|bar|dot|underline|text|mathbf|mathbb|operatorname|left|right|sum|int|arg|min|max|partial|Delta|ell|approx|equiv|implies|iff|downarrow|uparrow|mapsto|sim\b|propto|subset|setminus|square|ll\b|gg\b|pm\b|in\b|to\b|le\b|ge\b|ne\b|%|,|;|!)",
        html_text,
    )
    if leaked:
        raise ValueError(f"Raw LaTeX leaked into HTML for {md_name}: {leaked[:12]}")
    prose_only = re.sub(r"<[^>]+>", " ", re.sub(r"<(style|svg)[^>]*>.*?</\1>", "", html_text, flags=re.S))
    stray_dollars = [
        prose_only[max(0, m.start() - 18):m.end() + 24]
        for m in re.finditer(r"\$(?![0-9])|\$[0-9][0-9.,]*\$", prose_only)
    ]
    if stray_dollars:
        raise ValueError(f"Stray math '$' leaked into HTML for {md_name}: {stray_dollars[:10]}")
    with tempfile.TemporaryDirectory() as td:
        hpath = Path(td) / "paper.html"
        hpath.write_text(html_text, encoding="utf-8")
        subprocess.run(
            [
                chrome, "--headless=new", "--disable-gpu", "--no-sandbox",
                "--no-pdf-header-footer", f"--print-to-pdf={pdf_path}", hpath.as_uri(),
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
    print(f"Built {pdf_name} ({pdf_path.stat().st_size / 1024.0:.1f} KB, 0 raw-LaTeX leaks, 0 stray-$ leaks)")
    return pdf_path


# ---------------------------------------------------------------------------
# 2. Pure 7-bit ASCII APA 7 (biblatex) LaTeX Compiler (100% Citation Parity)
# ---------------------------------------------------------------------------

# Ordered strictly longest-first so compound parenthetical citations match cleanly before single citations.
CITE_MAP: List[Tuple[str, str]] = [
    # Flagship Paper A compound & single citations (longest-first)
    ("(Akerlof, 1970; Handel, 2013; Ericson, 2014; Honka, 2014; Finkelstein & Poterba, 2004; Cohen & Siegelman, 2010)",
     r"\parencite{akerlof1970market,handel2013adverse,ericson2014consumer,honka2014quantifying,finkelstein2004adverse,cohen2010testing}"),
    ("(Boomhower, 2019; Davis, 2015; Muehlenbachs, 2015; Kleiner, 2000, 2006; Kleiner & Soltas, 2023; Blair & Chung, 2019; Farronato et al., 2024)",
     r"\parencite{boomhower2019drilling,davis2015bonding,muehlenbachs2015cleanup,kleiner2000licensing,kleiner2006licensing,kleiner2023welfare,blair2019barrier,farronato2024consumer}"),
    ("(Goodman-Bacon, 2021; de Chaisemartin & D'Haultfœuille, 2020; Sun & Abraham, 2021; Roth et al., 2023; Borusyak, Jaravel, & Spiess, 2024)",
     r"\parencite{goodmanbacon2021did,dechaisemartin2020twfe,sun2021event,roth2023trending,borusyak2024revisiting}"),
    ("(Handel, 2013; Ericson, 2014; Honka, 2014; Einav, Finkelstein, & Cullen, 2010; Einav & Finkelstein, 2011)",
     r"\parencite{handel2013adverse,ericson2014consumer,honka2014quantifying,einav2010estimating,einav2011selection}"),
    ("(Shavell, 1982; Bebchuk, 1984; Spier, 2007)",
     r"\parencite{shavell1982suit,bebchuk1984litigation,spier2007litigation}"),
    ("(Shavell, 1984a, 1984b, 1986, 2005; Polinsky & Shavell, 2000; Pitchford, 1995; Boyd, 2002)",
     r"\parencite{shavell1984liability,shavell1984model,shavell1986judgment,shavell2005minimum,polinsky2000enforcement,pitchford1995lender,boyd2002financial}"),
    ("(Shavell, 1984, 1986, 2005; Polinsky & Shavell, 2000; Pitchford, 1995; Boyd, 2002)",
     r"\parencite{shavell1984liability,shavell1986judgment,shavell2005minimum,polinsky2000enforcement,pitchford1995lender,boyd2002financial}"),
    ("(Shavell, 1984a, 1984b)", r"\parencite{shavell1984liability,shavell1984model}"),
    ("Shavell (1984a)", r"\textcite{shavell1984liability}"),
    ("Shavell (1984b)", r"\textcite{shavell1984model}"),
    ("(Santos Silva & Tenreyro, 2006)", r"\parencite{santossilva2006log}"),
    ("Santos Silva and Tenreyro (2006)", r"\textcite{santossilva2006log}"),
    ("(Shavell, 2005; Einav, Finkelstein, & Cullen, 2010; Chetty, 2009)",
     r"\parencite{shavell2005minimum,einav2010estimating,chetty2009sufficient}"),
    ("(Einav, Finkelstein, & Cullen, 2010; Chetty, 2009)",
     r"\parencite{einav2010estimating,chetty2009sufficient}"),
    ("(Maryland Home Improvement Commission, 2024; Virginia Department of Professional and Occupational Regulation, 2024; Minnesota Department of Labor and Industry, 2025)",
     r"\parencite{mdmhic2024guaranty,vadpor2024recovery,mndli2025recovery}"),
    ("(Dube et al., 2010; Cameron, Gelbach, & Miller, 2011; MacKinnon & Webb, 2018)",
     r"\parencite{dube2010borders,cameron2011multiway,mackinnon2018wild}"),
    ("(Arkhangelsky et al., 2021; solved via simplex projection, Duchi et al., 2008)",
     r"(\cite{arkhangelsky2021sdid}; solved via simplex projection, \cite{duchi2008projections})"),
    ("(U.S. Bureau of Labor Statistics, 2026a, 2026b; U.S. Census Bureau, 2026)",
     r"\parencite{bls2026bed,bls2026qcew,census2026nes}"),
    ("(Einav, Finkelstein, & Cullen, 2010; Chetty, 2009; Hendren, 2013)",
     r"\parencite{einav2010estimating,chetty2009sufficient,hendren2013private}"),
    ("(Chetty, 2009; Einav, Finkelstein, & Cullen, 2010)",
     r"\parencite{chetty2009sufficient,einav2010estimating}"),
    ("(capturing risk aversion and incomplete consumer insurance markets; Hendren, 2013)",
     r"(capturing risk aversion and incomplete consumer insurance markets; \cite{hendren2013private})"),
    ("(Hendren, 2013)", r"\parencite{hendren2013private}"),
    ("(Ben-Shahar & Logue, 2012; Boomhower, 2019)",
     r"\parencite{benshahar2012outsourcing,boomhower2019drilling}"),
    ("(Imbens & Lemieux, 2008; Lee & Lemieux, 2010)",
     r"\parencite{imbens2008rd,lee2010rd}"),
    ("(Lee, 2009)", r"\parencite{lee2009training}"),
    ("Lee (2009)", r"\textcite{lee2009training}"),
    ("(Imbens & Manski, 2004)", r"\parencite{imbens2004confidence}"),
    ("Imbens and Manski (2004)", r"\textcite{imbens2004confidence}"),
    ("Imbens–Manski (2004)", r"\textcite{imbens2004confidence}"),
    ("MacKinnon and Webb (2018)", r"\textcite{mackinnon2018wild}"),
    ("(Abadie, Diamond, & Hainmueller, 2010)", r"\parencite{abadie2010synthetic}"),
    ("(Dube, Lester, & Reich, 2010)", r"\parencite{dube2010borders}"),
    ("(Kolesár & Rothe, 2018; Armstrong & Kolesár, 2018)", r"\parencite{kolesar2018inference,armstrong2018optimal}"),
    ("(Armstrong & Kolesár, 2018; Kolesár & Rothe, 2018)", r"\parencite{armstrong2018optimal,kolesar2018inference}"),
    ("Armstrong and Kolesár (2018)", r"\textcite{armstrong2018optimal}"),
    ("(Armstrong & Kolesár, 2018)", r"\parencite{armstrong2018optimal}"),
    ("(Farrell & Klemperer, 2007; Ericson, 2014)", r"\parencite{farrell2007coordination,ericson2014consumer}"),
    ("(Ericson, 2014; Farrell & Klemperer, 2007)", r"\parencite{ericson2014consumer,farrell2007coordination}"),
    ("Farrell and Klemperer (2007)", r"\textcite{farrell2007coordination}"),
    ("(Farrell & Klemperer, 2007)", r"\parencite{farrell2007coordination}"),
    ("(Bagnoli & Bergstrom, 2005)", r"\parencite{bagnoli2005logconcave}"),
    ("Bagnoli and Bergstrom (2005)", r"\textcite{bagnoli2005logconcave}"),
    ("(Edlin & Shannon, 1998)", r"\parencite{edlin1998strict}"),
    ("Edlin and Shannon (1998)", r"\textcite{edlin1998strict}"),
    ("(Abadie et al., 2023)", r"\parencite{abadie2023cluster}"),
    ("(Abadie, Athey, Imbens, & Wooldridge, 2023)", r"\parencite{abadie2023cluster}"),
    ("Abadie, Athey, Imbens, and Wooldridge (2023)", r"\textcite{abadie2023cluster}"),
    ("Abadie et al. (2023)", r"\textcite{abadie2023cluster}"),
    ("(Kolesár & Rothe, 2018)", r"\parencite{kolesar2018inference}"),
    ("Kolesár and Rothe (2018)", r"\textcite{kolesar2018inference}"),
    ("Kolesár & Rothe (2018)", r"\textcite{kolesar2018inference}"),
    ("Cattaneo, Jansson, and Ma (2020)", r"\textcite{cattaneo2020rddensity}"),
    ("Cattaneo, Jansson, & Ma (2020)", r"\textcite{cattaneo2020rddensity}"),
    ("Cattaneo–Jansson–Ma (2020)", r"\textcite{cattaneo2020rddensity}"),
    ("Calonico, Cattaneo, and Titiunik (2014)", r"\textcite{calonico2014robust}"),
    ("Einav, Finkelstein, and Cullen (2010)", r"\textcite{einav2010estimating}"),
    ("Einav, Finkelstein, & Cullen (2010)", r"\textcite{einav2010estimating}"),
    ("Ericson's (2014)", r"\textcite{ericson2014consumer}'s"),
    ("Chetty (2009)", r"\textcite{chetty2009sufficient}"),
    ("Callaway and Sant'Anna (2021)", r"\textcite{callaway2021did}"),
    ("(Callaway & Sant'Anna, 2021)", r"\parencite{callaway2021did}"),
    ("Ferman and Pinto (2019)", r"\textcite{ferman2019inference}"),
    ("Rambachan and Roth (2023)", r"\textcite{rambachan2023parallel}"),
    ("(Rambachan & Roth, 2023)", r"\parencite{rambachan2023parallel}"),
    ("(Schuirmann, 1987)", r"\parencite{schuirmann1987tost}"),
    ("; Wilcoxon, 1945)", r"; \cite{wilcoxon1945ranking})"),
    ("(Akerlof, 1970; Leland, 1979; Stigler, 1971; Peltzman, 1976; Kleiner, 2000, 2006; Djankov et al., 2002; Kleiner & Krueger, 2013; Blair & Chung, 2019; Kleiner & Soltas, 2023; Farronato et al., 2024)",
     r"\parencite{akerlof1970market,leland1979quacks,stigler1971regulation,peltzman1976regulation,kleiner2000licensing,kleiner2006licensing,djankov2002entry,kleiner2013analyzing,blair2019barrier,kleiner2023welfare,farronato2024consumer}"),
    ("(U.S. Bureau of Labor Statistics, 2026a, 2026b; U.S. Census Bureau, 2025a, 2025b, 2026a, 2026b, 2026c; Federal Housing Finance Agency, 2026; Joint Center for Housing Studies of Harvard University, 2025)",
     r"\parencite{bls2026bed,bls2026qcew,census2025pop,census2025cbp,census2026bps,census2026bfs,census2026nes,fhfa2026hpi,jchs2025housing}"),
    ("(Goodman-Bacon, 2021; Sun & Abraham, 2021; Callaway & Sant'Anna, 2021; Roth et al., 2023; Borusyak et al., 2024; Cengiz et al., 2019; de Chaisemartin & D'Haultfœuille, 2020; Conley & Taber, 2011; MacKinnon & Webb, 2020)",
     r"\parencite{goodmanbacon2021did,sun2021event,callaway2021did,roth2023trending,borusyak2024revisiting,cengiz2019minimum,dechaisemartin2020twfe,conley2011inference,mackinnon2020ri}"),
    ("(Goodman-Bacon, 2021; Sun & Abraham, 2021; Callaway & Sant'Anna, 2021; Roth et al., 2023; Borusyak et al., 2024; Cengiz et al., 2019; de Chaisemartin & D'Haultfœuille, 2020)",
     r"\parencite{goodmanbacon2021did,sun2021event,callaway2021did,roth2023trending,borusyak2024revisiting,cengiz2019minimum,dechaisemartin2020twfe}"),
    ("(`BLS QCEW`, `Census NES`; U.S. Bureau of Labor Statistics, 2026a, 2026b; U.S. Census Bureau, 2026c)",
     r"(\texttt{BLS QCEW}, \texttt{Census NES}; \cite{bls2026bed,bls2026qcew,census2026nes})"),
    ("(U.S. Bureau of Labor Statistics, 2026a, 2026b)", r"\parencite{bls2026bed,bls2026qcew}"),
    ("(U.S. Census Bureau, 2025a, 2025b, 2026a, 2026b, 2026c)", r"\parencite{census2025pop,census2025cbp,census2026bps,census2026bfs,census2026nes}"),
    ("(U.S. Census Bureau, 2025b)", r"\parencite{census2025cbp}"),
    ("(U.S. Census Bureau, 2026a)", r"\parencite{census2026bps}"),
    ("(Federal Housing Finance Agency, 2026)", r"\parencite{fhfa2026hpi}"),
    ("; Tax Foundation, 2026)", r"; \cite{taxfoundation2026sales})"),
    ("(Washington State Department of Labor & Industries, 2026)", r"\parencite{walni2026registry}"),
    ("; Washington State Department of Labor & Industries, 2026)", r"; \cite{walni2026registry})"),
    ("(Arkhangelsky et al., 2021; Duchi et al., 2008)", r"\parencite{arkhangelsky2021sdid,duchi2008projections}"),
    ("; Armstrong & Kolesár, 2018; Rambachan & Roth, 2023, Sec. 4.1)", r"; \cite{armstrong2018optimal}; \cite[Sec.~4.1]{rambachan2023parallel})"),
    ("; Rambachan & Roth, 2023, Sec. 3.2; Andrews, Roth, & Pakes, 2023)", r"; \cite[Sec.~3.2]{rambachan2023parallel}; \cite{andrews2023inference})"),
    ("(Minnesota Department of Labor and Industry, 2025)", r"\parencite{mndli2025recovery}"),
    ("(Virginia Department of Professional and Occupational Regulation, 2024)", r"\parencite{vadpor2024recovery}"),
    ("(Maryland Home Improvement Commission, 2024)", r"\parencite{mdmhic2024guaranty}"),
    ("(Consumer Motor Vehicle Recovery Corporation, 2025; Virginia Motor Vehicle Dealer Board, 2024)",
     r"\parencite{cmvrc2025report,vamvdb2024mvtrf}"),
    ("; Contractors State License Board, 2020, 2025; Oregon Construction Contractors Board, 2025; Washington State Legislature, 2023)",
     r"; \cite{cslb2020sb610,cslb2025enforcement,orccb2025appr,waleg2023hb1534})"),
    ("(Contractors State License Board, 2020, 2025)", r"\parencite{cslb2020sb610,cslb2025enforcement}"),
    ("(Contractors State License Board, 2020)", r"\parencite{cslb2020sb610}"),
    ("Contractors State License Board (2020)", r"\textcite{cslb2020sb610}"),
    ("(Contractors State License Board, 2025)", r"\parencite{cslb2025enforcement}"),
    ("Contractors State License Board (2025)", r"\textcite{cslb2025enforcement}"),
    ("(Oregon Construction Contractors Board, 2025, 2026)", r"\parencite{orccb2025appr,orccb2026licenses}"),
    ("; Oregon Construction Contractors Board, 2026)", r"; \cite{orccb2026licenses})"),
    ("(Oregon Construction Contractors Board, 2025)", r"\parencite{orccb2025appr}"),
    ("Oregon Construction Contractors Board (2025)", r"\textcite{orccb2025appr}"),
    ("(Oregon Construction Contractors Board, 2026)", r"\parencite{orccb2026licenses}"),
    ("Oregon Construction Contractors Board (2026)", r"\textcite{orccb2026licenses}"),
    ("; Washington State Legislature, 2023)", r"; \cite{waleg2023hb1534})"),
    ("(Washington State Legislature, 2023)", r"\parencite{waleg2023hb1534}"),
    ("Washington State Legislature (2023)", r"\textcite{waleg2023hb1534}"),
    ("; Ballard, Shoven, & Whalley, 1985)", r"; \cite{ballard1985mcpf})"),
    ("(Ballard, Shoven, & Whalley, 1985)", r"\parencite{ballard1985mcpf}"),
    ("Ballard, Shoven, & Whalley (1985)", r"\textcite{ballard1985mcpf}"),
    ("; Calonico, Cattaneo, & Titiunik, 2014)", r"; \cite{calonico2014robust})"),
    ("(Calonico, Cattaneo, & Titiunik, 2014; Lee & Card, 2008; McCrary, 2008; Barreca et al., 2011;",
     r"(\cite{calonico2014robust,lee2008regression,mccrary2008manipulation,barreca2011saving};"),
    ("(Calonico, Cattaneo, & Titiunik, 2014)", r"\parencite{calonico2014robust}"),
    ("Calonico, Cattaneo, & Titiunik (2014)", r"\textcite{calonico2014robust}"),
    ("(Calonico et al., 2014)", r"\parencite{calonico2014robust}"),
    ("Calonico et al. (2014)", r"\textcite{calonico2014robust}"),
    ("(MacKinnon–White, 1985; Newey & West, 1987)", r"\parencite{mackinnon1985hc3,newey1987simple}"),
    ("; U.S. Census Bureau, 2026b)", r"; \cite{census2026bfs})"),
    ("(Cameron et al., 2011)", r"\parencite{cameron2011multiway}"),
    ("(Consumer Motor Vehicle Recovery Corporation, 2025)", r"\parencite{cmvrc2025report}"),
    ("Consumer Motor Vehicle Recovery Corporation (2025)", r"\textcite{cmvrc2025report}"),
    ("(Virginia Motor Vehicle Dealer Board, 2024)", r"\parencite{vamvdb2024mvtrf}"),
    ("Virginia Motor Vehicle Dealer Board (2024)", r"\textcite{vamvdb2024mvtrf}"),
    ("; Minnesota Department of Labor and Industry, 2025; Virginia Department of Professional and Occupational Regulation, 2024; Maryland Home Improvement Commission, 2024)",
     r"; \cite{mndli2025recovery,vadpor2024recovery,mdmhic2024guaranty})"),
    ("(Shavell, 1984, 2005; Pitchford, 1995; Glaeser & Shleifer, 2003; Ben-Shahar & Logue, 2012)",
     r"\parencite{shavell1984liability,shavell2005minimum,pitchford1995lender,glaeser2003regulatory,benshahar2012outsourcing}"),
    ("(Boyd, 2002; Davis, 2015; Muehlenbachs, 2015; Boomhower, 2019)",
     r"\parencite{boyd2002financial,davis2015bonding,muehlenbachs2015cleanup,boomhower2019drilling}"),
    ("(Davis, 2015; Muehlenbachs, 2015; Boomhower, 2019)",
     r"\parencite{davis2015bonding,muehlenbachs2015cleanup,boomhower2019drilling}"),
    ("(Census AHS median $6,500; kitchen $8,000; contracted mid-scale remodeling jobs ~$25,000 per Joint Center for Housing Studies of Harvard University, 2025)",
     r"(Census AHS median \$6,500; kitchen \$8,000; contracted mid-scale remodeling jobs \textasciitilde{}\$25,000 per \cite{jchs2025housing})"),
    ("Primary statutes, Tax Foundation (2026), NCSL (2024), Squire (2017)",
     r"Primary statutes, \textcite{taxfoundation2026sales}, \textcite{ncsl2024legislatures}, \textcite{squire2017index}"),
    ("U.S. Census Bureau (2025a, 2025b, 2026a, 2026b); FHFA (2026); JCHS (2025)",
     r"\textcite{census2025pop,census2025cbp,census2026bps,census2026bfs}; \textcite{fhfa2026hpi}; \textcite{jchs2025housing}"),
    ("(Minnesota Department of Labor and Industry, 2025; Virginia Department of Professional and Occupational Regulation, 2024; Maryland Home Improvement Commission, 2024)",
     r"\parencite{mndli2025recovery,vadpor2024recovery,mdmhic2024guaranty}"),
    ("(Rambachan & Roth, 2023, Sec. 3.2; Andrews, Roth, & Pakes, 2023)",
     r"(\cite[Sec.~3.2]{rambachan2023parallel}; \cite{andrews2023inference})"),
    ("(Rambachan & Roth, 2023; Andrews, Roth, & Pakes, 2023)",
     r"\parencite{rambachan2023parallel,andrews2023inference}"),
    ("(Andrews, Roth, & Pakes, 2023)", r"\parencite{andrews2023inference}"),
    ("Andrews, Roth, & Pakes (2023)", r"\textcite{andrews2023inference}"),
    ("(FLCI; Armstrong & Kolesár, 2018; Rambachan & Roth, 2023, Sec. 4.1)",
     r"(FLCI; \cite{armstrong2018optimal}; \cite[Sec.~4.1]{rambachan2023parallel})"),
    ("(`data.wa.gov`, $N = 161,602$ contractors; Washington State Department of Labor & Industries, 2026)",
     r"(\texttt{data.wa.gov}, $N = 161,602$ contractors; \cite{walni2026registry})"),
    ("(`data.wa.gov`, $N = 161,573$ contractors; Washington State Department of Labor & Industries, 2026)",
     r"(\texttt{data.wa.gov}, $N = 161,573$ contractors; \cite{walni2026registry})"),
    ("(`data.wa.gov`; Washington State Department of Labor & Industries, 2026)",
     r"(\texttt{data.wa.gov}; \cite{walni2026registry})"),
    ("Washington State Department of Labor & Industries (2026)", r"\textcite{walni2026registry}"),
    ("Minnesota Department of Labor and Industry (2025)", r"\textcite{mndli2025recovery}"),
    ("Virginia Department of Professional and Occupational Regulation (2024)", r"\textcite{vadpor2024recovery}"),
    ("Maryland Home Improvement Commission (2024)", r"\textcite{mdmhic2024guaranty}"),
    ("(Squire, 2017; National Conference of State Legislatures, 2024)",
     r"\parencite{squire2017index,ncsl2024legislatures}"),
    ("(Joint Center for Housing Studies of Harvard University, 2025)",
     r"\parencite{jchs2025housing}"),
    ("(Sheshinski & Weiss, 1977)", r"\parencite{sheshinski1977inflation}"),
    ("Sheshinski & Weiss (1977)", r"\textcite{sheshinski1977inflation}"),
    ("(Newey & West, 1987)", r"\parencite{newey1987simple}"),
    ("Newey & West (1987)", r"\textcite{newey1987simple}"),
    ("Newey–West (1987)", r"\textcite{newey1987simple}"),
    ("(Barreca et al., 2011)", r"\parencite{barreca2011saving}"),
    ("Barreca et al. (2011)", r"\textcite{barreca2011saving}"),
    ("(Lee & Card, 2008)", r"\parencite{lee2008regression}"),
    ("Lee & Card (2008)", r"\textcite{lee2008regression}"),
    ("(McCrary, 2008)", r"\parencite{mccrary2008manipulation}"),
    ("McCrary (2008)", r"\textcite{mccrary2008manipulation}"),
    ("(Greene, 2018; Gouriéroux et al., 1987)", r"\parencite{greene2018econometric,gourieroux1987generalized}"),
    ("(Greene, 2018)", r"\parencite{greene2018econometric}"),
    ("Greene (2018)", r"\textcite{greene2018econometric}"),
    ("(Gouriéroux et al., 1987)", r"\parencite{gourieroux1987generalized}"),
    ("Gouriéroux et al. (1987)", r"\textcite{gourieroux1987generalized}"),
    ("(Shavell, 1986; Polinsky & Shavell, 2000)",
     r"\parencite{shavell1986judgment,polinsky2000enforcement}"),
    ("(Kleiner & Soltas, 2023; Farronato et al., 2024)",
     r"\parencite{kleiner2023welfare,farronato2024consumer}"),
    ("(Kleiner & Soltas, 2023)", r"\parencite{kleiner2023welfare}"),
    ("Kleiner & Soltas (2023)", r"\textcite{kleiner2023welfare}"),
    ("Kleiner and Soltas (2023)", r"\textcite{kleiner2023welfare}"),
    ("(Conley & Taber, 2011; MacKinnon & Webb, 2020)",
     r"\parencite{conley2011inference,mackinnon2020ri}"),
    ("(Stigler, 1971; Peltzman, 1976)",
     r"\parencite{stigler1971regulation,peltzman1976regulation}"),
    ("(MacKinnon & Webb, 2018)",
     r"\parencite{mackinnon2018wild}"),
    ("(1,999 draws; MacKinnon & Webb, 2018)",
     r"(1,999 draws; \cite{mackinnon2018wild})"),
    ("(Duchi et al., 2008; Appendix B)",
     r"(\cite{duchi2008projections}; Appendix~B)"),
    ("; Squire, 2017)",
     r"; \cite{squire2017index})"),
    ("; Stigler, 1971; Peltzman, 1976)",
     r"; \cite{stigler1971regulation,peltzman1976regulation})"),
    ("; Wilcoxon, 1945)",
     r"; \cite{wilcoxon1945ranking})"),
    ("(Berkson, 1946)", r"\parencite{berkson1946limitations}"),
    ("Cameron et al. (2011)", r"\textcite{cameron2011multiway}"),
    ("U.S. Bureau of Labor Statistics (2026a)", r"\textcite{bls2026bed}"),
    ("U.S. Bureau of Labor Statistics (2026b)", r"\textcite{bls2026qcew}"),
    ("U.S. Census Bureau (2026c)", r"\textcite{census2026nes}"),
    ("BLS QCEW (2026b)", r"BLS QCEW (\citeyear{bls2026qcew})"),
    ("(Yang & CompBond Research Desk, 2026)", r"\parencite{yang2026compbond}"),
    ("(Tax Foundation, 2026)", r"\parencite{taxfoundation2026sales}"),
    ("(Bajari & Tadelis, 2001)", r"\parencite{bajari2001incentives}"),
    ("(Dube et al., 2010)", r"\parencite{dube2010borders}"),
    ("(Duchi et al., 2008)", r"\parencite{duchi2008projections}"),
    ("(Arkhangelsky et al., 2021)", r"\parencite{arkhangelsky2021sdid}"),
    ("Callaway & Sant'Anna (2021)", r"\textcite{callaway2021did}"),
    ("Callaway–Sant'Anna (2021)", r"\textcite{callaway2021did}"),
    ("Arkhangelsky et al. (2021)", r"\textcite{arkhangelsky2021sdid}"),
    ("Rambachan & Roth (2023)", r"\textcite{rambachan2023parallel}"),
    ("Rambachan–Roth (2023)", r"\textcite{rambachan2023parallel}"),
    ("MacKinnon–White (1985)", r"\textcite{mackinnon1985hc3}"),
    ("(MacKinnon, Nielsen, & Webb, 2023)", r"\parencite{mackinnon2023cluster}"),
    ("MacKinnon, Nielsen, and Webb (2023)", r"\textcite{mackinnon2023cluster}"),
    ("MacKinnon, Nielsen, & Webb (2023)", r"\textcite{mackinnon2023cluster}"),
    ("Freedman–Lane (1983)", r"\textcite{freedman1983nonstochastic}"),
    ("Ferman & Pinto (2019, Eq. 6)", r"\textcite[Eq.~6]{ferman2019inference}"),
    ("Ferman & Pinto (2019)", r"\textcite{ferman2019inference}"),
    ("Ferman–Pinto (2019)", r"\textcite{ferman2019inference}"),
    ("Abadie–Diamond–Hainmueller (2010)", r"\textcite{abadie2010synthetic}"),
    ("Abadie et al. (2010)", r"\textcite{abadie2010synthetic}"),
    ("Dube et al. (2010)", r"\textcite{dube2010borders}"),
    ("Schuirmann (1987)", r"\textcite{schuirmann1987tost}"),
    ("Boomhower's (2019)", r"\textcite{boomhower2019drilling}'s"),
    ("Boomhower (2019)", r"\textcite{boomhower2019drilling}"),
    ("(Handel, 2013; Ericson, 2014; Honka, 2014)", r"\parencite{handel2013adverse,ericson2014consumer,honka2014quantifying}"),
    ("(Handel, 2013; Ericson, 2014)", r"\parencite{handel2013adverse,ericson2014consumer}"),
    ("(Handel, 2013; Honka, 2014)", r"\parencite{handel2013adverse,honka2014quantifying}"),
    ("(Ericson, 2014; Honka, 2014)", r"\parencite{ericson2014consumer,honka2014quantifying}"),
    ("(Handel, 2013)", r"\parencite{handel2013adverse}"),
    ("Handel's (2013)", r"\textcite{handel2013adverse}'s"),
    ("Handel (2013)", r"\textcite{handel2013adverse}"),
    ("(Ericson, 2014)", r"\parencite{ericson2014consumer}"),
    ("Ericson (2014)", r"\textcite{ericson2014consumer}"),
    ("(Honka, 2014)", r"\parencite{honka2014quantifying}"),
    ("Honka (2014)", r"\textcite{honka2014quantifying}"),
    ("(citing Goodman-Bacon, 2021; Sun & Abraham, 2021; Roth et al., 2023; Borusyak et al., 2024; Cengiz et al., 2019; de Chaisemartin & D'Haultfœuille, 2020; Conley & Taber, 2011; MacKinnon & Webb, 2020)",
     r"(citing \cite{goodmanbacon2021did,sun2021event,roth2023trending,borusyak2024revisiting,cengiz2019minimum,dechaisemartin2020twfe,conley2011inference,mackinnon2020ri})"),
    ("Maryland Home Improvement Commission, 2024", r"\cite{mdmhic2024guaranty}"),
    ("Virginia Department of Professional and Occupational Regulation, 2024", r"\cite{vadpor2024recovery}"),
    ("Minnesota Department of Labor and Industry, 2025", r"\cite{mndli2025recovery}"),
    ("Consumer Motor Vehicle Recovery Corporation, 2025", r"\cite{cmvrc2025report}"),
    ("Contractors State License Board, 2020, 2025", r"\cite{cslb2020sb610,cslb2025enforcement}"),
    ("Oregon Construction Contractors Board, 2025", r"\cite{orccb2025appr}"),
    ("Greene, 2018; Gouriéroux et al., 1987", r"\cite{greene2018econometric,gourieroux1987generalized}"),
    ("Greene, 2018", r"\cite{greene2018econometric}"),
    ("Dube et al., 2010; Cameron et al., 2011", r"\cite{dube2010borders,cameron2011multiway}"),
    ("Dube et al., 2010", r"\cite{dube2010borders}"),
    ("Cameron et al., 2011", r"\cite{cameron2011multiway}"),
    ("Armstrong & Kolesár, 2018", r"\cite{armstrong2018optimal}"),
    ("Barreca et al., 2011", r"\cite{barreca2011saving}"),
    ("Newey & West, 1987", r"\cite{newey1987simple}"),
    ("(Shavell, 2005)", r"\parencite{shavell2005minimum}"),
    ("Shavell's (2005)", r"\textcite{shavell2005minimum}'s"),
    ("Shavell (2005)", r"\textcite{shavell2005minimum}"),
]


def ascii_latex_escape(text: str, in_code: bool = False) -> str:
    s = text
    if in_code:
        for k, v in [
            ("\\", r"\textbackslash{}"), ("{", r"\{"), ("}", r"\}"), ("_", r"\_"),
            ("%", r"\%"), ("#", r"\#"), ("$", r"\$"), ("&", r"\&"), ("~", r"\textasciitilde{}"),
            ("^", r"\textasciicircum{}"), ("×", "x"), ("÷", "/"), ("↔", "<->"), ("→", "->"), ("–", "-"), ("−", "-"),
            ("—", "--"), ("≤", "<="), ("≥", ">="), ("§", "Sec."), ("’", "'"), ("“", '"'), ("”", '"'),
            ("±", "+/-"), ("†", "*"), ("‡", "**"), ("∈", "in"), ("M\u0304", "M-bar"), ("œ", "oe"),
            ("λ", "lam"), ("δ", "delta"), ("ψ", "psi"), ("α", "alpha"), ("θ", "theta"), ("ρ", "rho"), ("σ", "sigma"), ("β", "beta"), ("Δ", "Delta"),
            ("κ", "kappa"), ("η", "eta"), ("Ω", "Omega"), ("Φ", "Phi"), ("φ", "phi"), ("ö", "o"), ("á", "a"), ("é", "e"),
        ]:
            s = s.replace(k, v)
        return s

    s = s.replace("\\", r"\textbackslash{}")
    for ch, rep in [("&", r"\&"), ("%", r"\%"), ("$", r"\$"), ("#", r"\#"), ("_", r"\_"),
                    ("{", r"\{"), ("}", r"\}"), ("~", r"\textasciitilde{}"), ("^", r"\textasciicircum{}")]:
        s = s.replace(ch, rep)
    for k, v in [
        ("M\u0304", r"$\bar{M}$"), ("§§", r"\S\S\,"), ("§", r"\S\,"), ("—", "---"), ("–", "--"),
        ("−", "$-$"), ("±", r"$\pm$"), ("×", r"$\times$"), ("÷", r"$\div$"), ("↔", r"$\leftrightarrow$"), ("→", r"$\to$"),
        ("≤", r"$\le$"), ("≥", r"$\ge$"), ("∈", r"$\in$"), ("œ", r"\oe{}"),
        ("α", r"$\alpha$"), ("β", r"$\beta$"), ("δ", r"$\delta$"), ("ψ", r"$\psi$"), ("ρ", r"$\rho$"), ("τ", r"$\tau$"), ("ω", r"$\omega$"),
        ("λ", r"$\lambda$"), ("σ", r"$\sigma$"), ("θ", r"$\theta$"), ("Δ", r"$\Delta$"), ("κ", r"$\kappa$"), ("η", r"$\eta$"),
        ("Σ", r"$\Sigma$"), ("Ω", r"$\Omega$"), ("Φ", r"$\Phi$"), ("φ", r"$\phi$"), ("á", r"\'{a}"), ("é", r"\'{e}"), ("ö", r"\"{o}"), ("ü", r"\"{u}"), ("ˢ", r"$^{s}$"), ("ᴰ", r"$^{D}$"), ("ᴿ", r"$^{R}$"), ("ᴹ", r"$^{M}$"),
        ("’", "'"), ("‘", "`"), ("“", "``"), ("”", "''"), ("…", r"\ldots{}"), ("¹", r"$^{1}$"),
        ("†", r"$\dagger$"), ("‡", r"$\ddagger$"),
    ]:
        s = s.replace(k, v)
    return s


def inline_md_to_tex(text: str, use_biblatex_cites: bool = True, convert_xrefs: bool = True) -> str:
    slots: List[str] = []

    def put(frag: str) -> str:
        slots.append(frag)
        return f"\x00TEX{len(slots)-1}\x00"

    t = text
    # Citations first (so exact patterns including code/math inside citations match cleanly)
    if use_biblatex_cites:
        for pat, rep in CITE_MAP:
            if pat in t:
                t = t.replace(pat, put(rep))

    # Inline code
    t = re.sub(r"`([^`]+)`", lambda m: put(r"\texttt{" + ascii_latex_escape(m.group(1), in_code=True) + "}"), t)

    # Inline math (currency-safe unified INLINE_MATH_RE)
    def _math_tex(m: re.Match[str]) -> str:
        inner = m.group(1).replace("−", "-").replace("–", "-").replace("×", r"\times ")
        return put(f"${inner}$")

    t = re.sub(INLINE_MATH_RE, _math_tex, t)

    # Markdown links & raw URLs
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", lambda m: put(r"\href{" + m.group(2) + "}{" + ascii_latex_escape(m.group(1)) + "}"), t)
    t = re.sub(r"(https?://[^\s<)\]]+)", lambda m: put(r"\url{" + m.group(1).rstrip(".,;)") + "}") + (m.group(1)[-1] if m.group(1)[-1] in ".,;)" else ""), t)

    # Bold & Italic
    t = re.sub(r"\*\*([^*]+?)\*\*", lambda m: put(r"\textbf{" + inline_md_to_tex(m.group(1), use_biblatex_cites=False, convert_xrefs=convert_xrefs) + "}"), t)
    t = re.sub(r"\*([^*]+?)\*", lambda m: put(r"\emph{" + inline_md_to_tex(m.group(1), use_biblatex_cites=False, convert_xrefs=convert_xrefs) + "}"), t)

    if convert_xrefs:
        t = re.sub(r"\bFigure\s+([A-D]\d+|[1-7])([a-f]?)\b", lambda m: put(f"Figure~\\ref{{fig:p4fig{m.group(1)}}}{m.group(2)}"), t)
        t = re.sub(r"\bTable\s+([A-D]\d+|[1-9])\b", lambda m: put(f"Table~\\ref{{tab:p4tbl{m.group(1)}}}"), t)
        t = re.sub(r"\bEquation\s+\((\d+)\)", lambda m: put(f"Equation~\\eqref{{eq:p4eq{m.group(1)}}}"), t)

    t = ascii_latex_escape(t)
    for idx in range(len(slots) - 1, -1, -1):
        t = t.replace(f"\x00TEX{idx}\x00", slots[idx])
    return t


def md_to_apa7_tex(md_path: Path, tex_path: Path) -> Path:
    lines = md_path.read_text(encoding="utf-8").splitlines()
    title = ""
    jel_txt = "G22, L51, K23, D43, H42, C21"
    kw_txt = "delegated underwriting, commercial surety bonds, insurance market inertia, fuzzy regression discontinuity, statutory litigation barriers, sufficient-statistics welfare"
    i = 0
    while i < len(lines):
        ln = lines[i].strip()
        if ln.startswith("# ") and not title:
            title = ln[2:].strip()
        elif ln.startswith("**JEL Classification:**"):
            jel_txt = ln.split("**JEL Classification:**", 1)[1].strip()
        elif ln.startswith("**Keywords:**"):
            kw_txt = ln.split("**Keywords:**", 1)[1].strip().lower()
        if ln == "---":
            i += 1
            break
        i += 1

    abstract_paras: List[str] = []
    body_tex: List[str] = []
    in_abstract = False
    in_appendix = False
    fig_num = 0
    tbl_fallback = 0
    eq_num = 0

    while i < len(lines):
        s = lines[i].strip()
        if not s or s == "---" or (s.startswith("<!--") and s.endswith("-->")):
            i += 1
            continue
        if s.startswith("## "):
            h = s[3:].strip()
            hl = h.lower()
            if hl == "abstract":
                in_abstract = True
                i += 1
                continue
            in_abstract = False
            if hl == "references":
                break
            if hl.startswith("appendix a"):
                in_appendix = True
                clean_h = re.sub(r"^Appendix\s+[A-Z]:\s*", "", h)
                body_tex.append(
                    "\\appendix\n"
                    "\\renewcommand{\\thetable}{\\thesection\\arabic{table}}\n"
                    "\\setcounter{table}{0}\n"
                    f"\\section{{{inline_md_to_tex(clean_h, use_biblatex_cites=False, convert_xrefs=False)}}}"
                )
            elif in_appendix and hl.startswith("appendix "):
                clean_h = re.sub(r"^Appendix\s+[A-Z]:\s*", "", h)
                body_tex.append(
                    "\\setcounter{table}{0}\n"
                    f"\\section{{{inline_md_to_tex(clean_h, use_biblatex_cites=False, convert_xrefs=False)}}}"
                )
            else:
                clean_h = re.sub(r"^\d+\.\s+", "", h)
                body_tex.append(f"\\section{{{inline_md_to_tex(clean_h, use_biblatex_cites=False, convert_xrefs=False)}}}")
            i += 1
            continue
        if in_abstract:
            abstract_paras.append(s)
            i += 1
            continue
        if s.startswith("### "):
            h = re.sub(r"^(?:\d+\.\d+|[A-D]\.\d+)\s+", "", s[4:].strip())
            body_tex.append(f"\\subsection{{{inline_md_to_tex(h, use_biblatex_cites=False, convert_xrefs=False)}}}")
            i += 1
            continue
        if s.startswith("$$") and s.endswith("$$") and len(s) > 4:
            eq_num += 1
            eq_clean = s[2:-2].strip().replace("−", "-")
            body_tex.append(f"\\begin{{equation}}\\label{{eq:p4eq{eq_num}}}\n  " + eq_clean + "\n\\end{equation}")
            i += 1
            continue
        if s.startswith("> "):
            bq_lines = []
            while i < len(lines) and lines[i].strip().startswith("> "):
                raw_b = lines[i].strip()[2:].strip()
                if raw_b.startswith("$$") and raw_b.endswith("$$") and len(raw_b) > 4:
                    bq_lines.append("\\begin{equation}\n  " + raw_b[2:-2].strip().replace("−", "-") + "\n\\end{equation}")
                elif raw_b:
                    bq_lines.append(inline_md_to_tex(raw_b))
                i += 1
            body_tex.append("\\begin{quote}\n\\noindent " + "\n\n".join(bq_lines) + "\n\\end{quote}")
            continue
        m_img = re.match(r"^!\[(.*?)\]\((.*?)\)$", s)
        if m_img:
            fig_num += 1
            cap, rel_img = m_img.group(1), m_img.group(2)
            m_fn = re.match(r"^Figure\s+([A-D]\d+|\d+)\.\s*", cap)
            fig_id = m_fn.group(1) if m_fn else str(fig_num)
            cap_clean = re.sub(r"^Figure\s+(?:[A-D]\d+|\d+)\.\s*", "", cap)
            pdf_rel = str(Path(rel_img).with_suffix(".pdf"))
            body_tex.append(
                "\\begin{figure}[htbp]\n"
                "  \\centering\n"
                f"  \\includegraphics[width=\\textwidth]{{{pdf_rel}}}\n"
                f"  \\caption{{{inline_md_to_tex(cap_clean, convert_xrefs=False)}}}\n"
                f"  \\label{{fig:p4fig{fig_id}}}\n"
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
            tbl_id = ""
            j = i
            while j < len(lines) and (not lines[j].strip() or (lines[j].strip().startswith("<!--") and lines[j].strip().endswith("-->"))):
                j += 1
            if j < len(lines) and lines[j].strip().startswith("*Table "):
                raw_cap = lines[j].strip().strip("*")
                m_tid = re.match(r"^Table\s+([A-D]?\d+)\.\s*(.*)$", raw_cap)
                if m_tid:
                    tbl_id, cap_txt = m_tid.group(1), m_tid.group(2)
                else:
                    cap_txt = re.sub(r"^Table\s+[A-D0-9]+\.\s*", "", raw_cap)
                i = j + 1
            tbl_fallback += 1
            if not tbl_id:
                tbl_id = str(tbl_fallback)

            headers = [c.strip() for c in tbl_lines[0].strip("|").split("|")]
            aligns_raw = [c.strip() for c in tbl_lines[1].strip("|").split("|")]
            ncols = len(headers)
            col_spec_parts = [r">{\raggedright\arraybackslash}X"] + [
                ("r" if (a.endswith(":") and not a.startswith(":")) else r">{\raggedright\arraybackslash}X")
                for a in aligns_raw[1:]
            ]
            # Keep numeric tables with single flexing column 0 so \hsize stays balanced
            x_cnt = sum(1 for p in col_spec_parts if "X" in p)
            if x_cnt > 1 and ncols >= 6:
                col_spec_parts = [r">{\raggedright\arraybackslash}X"] + [
                    ("r" if (a.endswith(":") and not a.startswith(":")) else "l")
                    for a in aligns_raw[1:]
                ]
            col_spec = "".join(col_spec_parts)

            def _bold_cell_tex(cell_s: str) -> str:
                s_tex = inline_md_to_tex(cell_s, use_biblatex_cites=False, convert_xrefs=False)
                if not s_tex:
                    return ""
                if s_tex.startswith(r"\textbf{") and s_tex.endswith("}") and s_tex.count(r"\textbf{") == 1:
                    return s_tex
                return r"\textbf{" + s_tex + "}"

            tex_rows = [
                " & ".join(_bold_cell_tex(h) for h in headers) + r" \\",
                r"\midrule",
            ]
            for rln in tbl_lines[2:]:
                cells = [c.strip() for c in rln.strip("|").split("|")]
                if len(cells) > 1 and cells[0].startswith("**Panel") and all(c == "" for c in cells[1:]):
                    tex_rows.append(r"\midrule")
                    tex_rows.append(f"\\multicolumn{{{ncols}}}{{l}}{{{inline_md_to_tex(cells[0], convert_xrefs=False)}}} \\\\")
                elif len(cells) > 1 and cells[0].startswith("**Panel") and any(c != "" for c in cells[1:]):
                    tex_rows.append(r"\midrule")
                    tex_rows.append(
                        " & ".join(_bold_cell_tex(c) for c in cells)
                        + r" \\"
                    )
                    tex_rows.append(r"\midrule")
                else:
                    tex_rows.append(" & ".join(inline_md_to_tex(c, convert_xrefs=False) for c in cells) + r" \\")

            if ncols >= 9:
                sz = "\\scriptsize\n  \\setlength{\\tabcolsep}{2.4pt}\n"
            elif ncols >= 7:
                sz = "\\scriptsize\n  \\setlength{\\tabcolsep}{3.3pt}\n"
            else:
                sz = "\\footnotesize\n"
            body_tex.append(
                "\\begin{table}[htbp]\n"
                "  \\centering\n"
                f"  {sz}"
                f"  \\caption{{{inline_md_to_tex(cap_txt, convert_xrefs=False)}}}\n"
                f"  \\label{{tab:p4tbl{tbl_id}}}\n"
                f"  \\begin{{tabularx}}{{\\textwidth}}{{{col_spec}}}\n"
                "    \\toprule\n"
                + "\n".join("    " + r for r in tex_rows)
                + "\n    \\bottomrule\n"
                "  \\end{tabularx}\n"
                "\\end{table}"
            )
            continue

        if s.startswith("- "):
            items = []
            while i < len(lines) and lines[i].strip().startswith("- "):
                items.append("  \\item " + inline_md_to_tex(lines[i].strip()[2:].strip()))
                i += 1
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
                        segs.append("\n  \\begin{equation}\n    " + cont[2:-2].strip().replace("−", "-") + "\n  \\end{equation}")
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
\\documentclass[11pt,letterpaper]{{article}}

\\usepackage[T1]{{fontenc}}
\\usepackage[utf8]{{inputenc}}
\\usepackage[american]{{babel}}
\\usepackage{{csquotes}}
\\usepackage{{geometry}}
\\geometry{{margin=0.9in}}
\\usepackage{{newtxtext,newtxmath}}
\\usepackage{{amsmath,amssymb}}
\\usepackage{{booktabs,tabularx,array}}
\\usepackage{{graphicx}}
\\usepackage{{microtype}}
\\usepackage[style=apa,backend=biber]{{biblatex}}
\\addbibresource{{references.bib}}
\\usepackage[hidelinks]{{hyperref}}

\\title{{\\textbf{{{inline_md_to_tex(title, use_biblatex_cites=False, convert_xrefs=False)}}}}}
\\author{{%
  Shuo Yang\\thanks{{ORCID: \\href{{https://orcid.org/0009-0006-5709-4716}}{{0009-0006-5709-4716}}. Correspondence: \\texttt{{research@compbond.com}}. Companion empirical study to \\texttt{{compbond-open-data}} v2026.12.7 (Zenodo DOI: 10.5281/zenodo.24917465).}} \\\\
  \\small Independent Researcher \\& Managing Editor, CompBond Research Desk \\\\
  \\small Prepflora Ltd (UK Company No. 17274007), London, United Kingdom
}}
\\date{{December 2026}}

\\begin{{document}}
\\maketitle

\\begin{{abstract}}
{abs_tex}

\\vspace{{4pt}}\\noindent\\textbf{{JEL Classification:}} {ascii_latex_escape(jel_txt)} \\\\
\\noindent\\textbf{{Keywords:}} {ascii_latex_escape(kw_txt)}
\\end{{abstract}}

{body_joined}

\\printbibliography
\\end{{document}}
"""
    # Strict pure-ASCII check
    non_ascii = [(idx + 1, ch, ord(ch)) for idx, ch in enumerate(tex_doc) if ord(ch) > 127]
    if non_ascii:
        raise ValueError(f"Non-ASCII characters found in {tex_path.name}: {non_ascii[:10]}")

    # Strict balanced brace & environment check
    opens = tex_doc.count("{")
    closes = tex_doc.count("}")
    if opens != closes:
        raise ValueError(f"Unbalanced braces in {tex_path.name}: {{={opens} vs }}={closes}")
    for env in ("document", "abstract", "figure", "table", "tabularx", "equation", "quote", "itemize", "enumerate"):
        b_cnt = tex_doc.count(f"\\begin{{{env}}}")
        e_cnt = tex_doc.count(f"\\end{{{env}}}")
        if b_cnt != e_cnt:
            raise ValueError(f"Unbalanced \\begin{{{env}}} ({b_cnt}) vs \\end{{{env}}} ({e_cnt})")

    # Verify every \ref{...} and \eqref{...} points to an existing \label{...}
    labels = set(re.findall(r"\\label\{([^}]+)\}", tex_doc))
    refs = set(re.findall(r"\\(?:eq)?ref\{([^}]+)\}", tex_doc))
    missing_refs = refs - labels
    if missing_refs:
        raise ValueError(f"Broken LaTeX \\ref targets: {missing_refs}")

    # Strict 100% BibTeX key parity check
    bib_keys = set(re.findall(r"@\w+\{([^,]+),", (PAPER_DIR / "references.bib").read_text(encoding="utf-8")))
    cited_keys = set()
    for m in re.finditer(r"\\(?:parencite|textcite|cite|citeyear)(?:\[[^\]]*\])*\{([^}]+)\}", tex_doc):
        for k in m.group(1).split(","):
            cited_keys.add(k.strip())
    missing_in_bib = cited_keys - bib_keys
    uncited_in_bib = bib_keys - cited_keys
    if missing_in_bib:
        raise ValueError(f"Cited keys missing from references.bib: {missing_in_bib}")
    if uncited_in_bib:
        raise ValueError(f"Uncited keys in references.bib (must be 100% parity!): {uncited_in_bib}")

    tex_path.write_text(tex_doc, encoding="ascii")
    print(f"Built {tex_path.name} ({tex_path.stat().st_size / 1024.0:.1f} KB, 100% 7-bit ASCII, {len(cited_keys)}/{len(bib_keys)} BibTeX keys 1:1 verified, {len(labels)} labels)")
    return tex_path


# ---------------------------------------------------------------------------
# 3. ISO/IEC 29500-1 OpenXML Word (.docx) Compiler
# ---------------------------------------------------------------------------

def _docx_clean_math(s: str) -> str:
    """Convert inline/display math into crisp Unicode typography for Word runs."""
    out = s.strip()
    # Strip \underbrace{expr}_{label} -> expr [label]
    while r"\underbrace{" in out:
        idx = out.find(r"\underbrace{")
        pos = idx + len(r"\underbrace{")
        depth = 1
        while pos < len(out) and depth > 0:
            if out[pos] == "{":
                depth += 1
            elif out[pos] == "}":
                depth -= 1
            pos += 1
        inner = out[idx + len(r"\underbrace{"):pos - 1]
        lbl = ""
        if pos + 1 < len(out) and out[pos:pos + 2] == "_{":
            lpos = pos + 2
            ldepth = 1
            while lpos < len(out) and ldepth > 0:
                if out[lpos] == "{":
                    ldepth += 1
                elif out[lpos] == "}":
                    ldepth -= 1
                lpos += 1
            lbl = out[pos + 2:lpos - 1]
            pos = lpos
        out = out[:idx] + (f"{inner} [{lbl}]" if lbl else inner) + out[pos:]
    out = re.sub(r"\\(?:operatorname|text|mathbf|mathcal)\{([^}]+)\}", r"\1", out)
    out = out.replace(r"\mathbb{R}", "ℝ").replace(r"\mathbb{E}", "𝔼").replace(r"\mathbb{1}", "1").replace(r"\widehat{", r"\hat{")
    for k, v in [
        (r"\bar{\tilde{Y}}", "Ȳ"), (r"\tilde{Y}", "Ỹ"), (r"\tilde{L}", "L̃"),
        (r"\hat{\Sigma}", "Σ̂"), (r"\hat{\rho}", "ρ̂"), (r"\bar{\Pi}", "Π̄"),
        (r"\hat{\beta}", "β̂"), (r"\hat{\tau}", "τ̂"), (r"\hat{\omega}", "ω̂"),
        (r"\hat{\lambda}", "λ̂"), (r"\hat{\sigma}", "σ̂"), (r"\hat{\theta}", "θ̂"), (r"\hat{\delta}", "δ̂"),
        (r"\hat{\mu}", "μ̂"), (r"\hat{\eta}", "η̂"), (r"\tilde{\alpha}", "α̃"), (r"\tilde{\Sigma}", "Σ̃"),
        (r"\bar{\theta}", "θ̄"), (r"\bar{\delta}", "δ̄"), (r"\underline{\theta}", "θ̲"),
        (r"\phi", "φ"), (r"\psi", "ψ"), (r"\eta", "η"),
        (r"\times", "×"), (r"\div", "÷"), (r"\ll", "≪"), (r"\gg", "≫"),
        (r"\le", "≤"), (r"\ge", "≥"), (r"\ne", "≠"), (r"\pm", "±"), (r"\equiv", "≡"),
        (r"\implies", "⇒"), (r"\iff", "⇔"), (r"\mapsto", "↦"), (r"\sim", "~"), (r"\approx", "≈"), (r"\propto", "∝"),
        (r"\subset", "⊂"), (r"\setminus", "∖"), (r"\mid", "|"), (r"\square", "□"),
        (r"\in", "∈"), (r"\to", "→"), (r"\rightarrow", "→"),
        (r"\cdot", "·"), (r"\partial", "∂"), (r"\Delta", "Δ"), (r"\Lambda", "Λ"),
        (r"\Sigma", "Σ"), (r"\Omega", "Ω"), (r"\chi", "χ"), (r"\int", "∫"),
        (r"\Phi", "Φ"), (r"\Pi", "Π"), (r"\varepsilon", "ε"), (r"\alpha", "α"),
        (r"\beta", "β"), (r"\gamma", "γ"), (r"\delta", "δ"), (r"\kappa", "κ"),
        (r"\pi", "π"), (r"\rho", "ρ"), (r"\mu", "μ"), (r"\tau", "τ"),
        (r"\omega", "ω"), (r"\lambda", "λ"), (r"\sigma", "σ"), (r"\theta", "θ"),
        (r"\zeta", "ζ"), (r"\ell", "ℓ"), (r"\ln", "ln"), (r"\max", "max"), (r"\min", "min"),
        (r"\sum", "Σ"), (r"\arg\min", "arg min"), (r"\Vert", "‖"), (r"\|", "‖"), (r"\dots", "…"),
        (r"\Bigl[", "[").replace(r"\Bigr]", "]") if False else (r"\Bigl[", "["),
        (r"\Bigr]", "]"), (r"\Bigl(", "("), (r"\Bigr)", ")"),
        (r"\bigl[", "["), (r"\bigr]", "]"), (r"\bigl(", "("), (r"\bigr)", ")"),
        (r"\big|", "|"), (r"\Big|", "|"), (r"\nabla", "∇"), (r"\infty", "∞"),
        (r"\Big\{", "{"), (r"\Big\}", "}"), (r"\Big[", "["), (r"\Big]", "]"), (r"\Big(", "("), (r"\Big)", ")"),
        (r"\big[", "["), (r"\big]", "]"), (r"\big(", "("), (r"\big)", ")"),
        (r"\left(", "("), (r"\right)", ")"), (r"\left[", "["), (r"\right]", "]"),
        (r"\left\{", "{"), (r"\right\}", "}"), (r"\qquad", "  "), (r"\quad", " "),
        (r"\,", " "), (r"\;", " "), (r"\!", ""), ("{,}", ","), (r"\{", "{"), (r"\}", "}"), (r"\%", "%"), (r"\$", "$"), ("--", "–"),
    ]:
        out = out.replace(k, v)
    # Balanced-brace \frac{num}{den} parser for DOCX (handles nested braces cleanly!)
    while r"\frac{" in out:
        idx = out.find(r"\frac{")
        pos = idx + len(r"\frac{")
        depth = 1
        while pos < len(out) and depth > 0:
            if out[pos] == "{":
                depth += 1
            elif out[pos] == "}":
                depth -= 1
            pos += 1
        num = out[idx + len(r"\frac{"):pos - 1]
        while pos < len(out) and out[pos] == " ":
            pos += 1
        if pos >= len(out) or out[pos] != "{":
            break
        dstart = pos + 1
        pos = dstart
        depth = 1
        while pos < len(out) and depth > 0:
            if out[pos] == "{":
                depth += 1
            elif out[pos] == "}":
                depth -= 1
            pos += 1
        den = out[dstart:pos - 1]
        out = out[:idx] + f"({num})/({den})" + out[pos:]
    out = re.sub(r"\\hat\{([^{}]+)\}", r"\1̂", out)
    out = re.sub(r"\\bar\{([^{}]+)\}", r"\1̄", out)
    out = re.sub(r"\\dot\{([^{}]+)\}", r"\1̇", out)
    out = re.sub(r"\\underline\{([^{}]+)\}", r"\1̲", out)
    out = re.sub(r"\\tilde\{([^{}]+)\}", r"\1̃", out)
    out = re.sub(r"_\{([^{}]+)\}", r"_\1", out)
    out = re.sub(r"\^\{([^{}]+)\}", r"^\1", out)
    out = re.sub(r"(^|[\s=(\[,])-(?=[0-9A-Za-z])", r"\1−", out)
    out = out.replace(" - ", " − ")
    return out


def _docx_runs(text: str, size_half_pt: int = 20, bold_all: bool = False, italic_all: bool = False) -> str:
    # Protect backtick code spans FIRST (same order as HTML inline_md!) so `$229/yr` in code never pairs with math `$`
    code_slots: List[str] = []

    def _hold_code(m: re.Match) -> str:
        code_slots.append(m.group(0))
        return f"\x00DCODE{len(code_slots)-1}\x00"

    t = re.sub(r"`([^`]+)`", _hold_code, text)
    t = re.sub(INLINE_MATH_RE, lambda m: _docx_clean_math(m.group(1)), t)
    for i, cs in enumerate(code_slots):
        t = t.replace(f"\x00DCODE{i}\x00", cs)
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r"\1 (\2)", t)
    tokens = re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)", t)
    runs = []
    for tok in tokens:
        if not tok:
            continue
        b, it, mono = bold_all, italic_all, False
        content = tok
        if tok.startswith("**") and tok.endswith("**"):
            b = True
            content = tok[2:-2]
        elif tok.startswith("*") and tok.endswith("*"):
            it = True
            content = tok[1:-1]
        elif tok.startswith("`") and tok.endswith("`"):
            mono = True
            content = tok[1:-1]
        font = "Courier New" if mono else "Georgia"
        sz = max(13, size_half_pt - 2) if mono else size_half_pt
        rpr = f'<w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:cs="{font}"/><w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/>'
        if b:
            rpr += "<w:b/>"
        if it:
            rpr += "<w:i/>"
        runs.append(f'<w:r><w:rPr>{rpr}</w:rPr><w:t xml:space="preserve">{xml_escape(content)}</w:t></w:r>')
    return "".join(runs)


def _png_dims(png_path: Path) -> Tuple[int, int]:
    data = png_path.read_bytes()
    return struct.unpack(">II", data[16:24])


def build_paper4_docx(md_path: Path, docx_path: Path) -> Path:
    lines = md_path.read_text(encoding="utf-8").splitlines()
    body_xml: List[str] = []
    media_files: List[Tuple[str, str, Path]] = []
    img_counter = 0

    def add_para(text: str, ppr: str = "", style_id: str = "Normal", size: int = 20, bold: bool = False, italic: bool = False):
        body_xml.append(f'<w:p><w:pPr><w:pStyle w:val="{style_id}"/>{ppr}</w:pPr>{_docx_runs(text, size, bold, italic)}</w:p>')

    in_refs = False
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if not s or s == "---" or (s.startswith("<!--") and s.endswith("-->")):
            i += 1
            continue
        if s.startswith("# "):
            add_para(s[2:].strip(), style_id="Title", size=28, bold=True)
            i += 1
            continue
        if s.startswith("## "):
            h = s[3:].strip()
            in_refs = h.lower() == "references"
            add_para(h, style_id="Heading1", size=24, bold=True)
            i += 1
            continue
        if s.startswith("### "):
            add_para(s[4:].strip(), style_id="Heading2", size=21, bold=True)
            i += 1
            continue
        if s.startswith("$$") and s.endswith("$$") and len(s) > 4:
            add_para(_docx_clean_math(s[2:-2]), ppr='<w:jc w:val="center"/><w:spacing w:before="80" w:after="100"/>', size=19)
            i += 1
            continue
        if s.startswith("> "):
            bq_ppr = (
                '<w:pBdr><w:left w:val="single" w:sz="18" w:space="8" w:color="1B365D"/></w:pBdr>'
                '<w:shd w:val="clear" w:color="auto" w:fill="FAFBFD"/>'
                '<w:ind w:left="280" w:right="180"/>'
                '<w:spacing w:before="60" w:after="70" w:line="268" w:lineRule="auto"/>'
            )
            while i < len(lines) and lines[i].strip().startswith("> "):
                raw_b = lines[i].strip()[2:].strip()
                if raw_b.startswith("$$") and raw_b.endswith("$$") and len(raw_b) > 4:
                    add_para(_docx_clean_math(raw_b[2:-2]), ppr=bq_ppr + '<w:jc w:val="center"/>', size=18)
                elif raw_b:
                    add_para(raw_b, ppr=bq_ppr, size=19)
                i += 1
            continue
        m_img = re.match(r"^!\[(.*?)\]\((.*?)\)$", s)
        if m_img:
            cap, rel_img = m_img.group(1), m_img.group(2)
            png_path = (PAPER_DIR / rel_img).with_suffix(".png")
            img_counter += 1
            rid = f"rIdImg{img_counter}"
            mname = f"media/image{img_counter}.png"
            media_files.append((rid, mname, png_path))
            pw, ph = _png_dims(png_path)
            cx = int(6.5 * 914400)
            cy = int(cx * (ph / pw))
            body_xml.append(
                '<w:p><w:pPr><w:jc w:val="center"/><w:keepNext/><w:spacing w:before="120" w:after="60"/></w:pPr>'
                '<w:r><w:drawing>'
                '<wp:inline xmlns:wp="http://schemas.openxmlformats.org/wordprocessingDrawing" '
                'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
                'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
                f'<wp:extent cx="{cx}" cy="{cy}"/>'
                f'<wp:docPr id="{img_counter}" name="Figure {img_counter}"/>'
                '<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
                '<pic:pic><pic:nvPicPr>'
                f'<pic:cNvPr id="{img_counter}" name="{mname}"/><pic:cNvPicPr/></pic:nvPicPr>'
                f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
                f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
                '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
                '</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>'
            )
            add_para(cap, style_id="Caption", size=17, italic=True)
            i += 1
            continue
        if s.startswith("|") and i + 1 < len(lines) and lines[i + 1].strip().startswith("|"):
            tbl_lines = [s]
            i += 1
            while i < len(lines) and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i].strip())
                i += 1
            j = i
            while j < len(lines) and (not lines[j].strip() or (lines[j].strip().startswith("<!--") and lines[j].strip().endswith("-->"))):
                j += 1
            if j < len(lines) and lines[j].strip().startswith("*Table "):
                add_para(lines[j].strip().strip("*"), style_id="Caption", ppr='<w:keepNext/><w:spacing w:before="120" w:after="40"/>', size=17, italic=True)
                i = j + 1
            headers = [c.strip() for c in tbl_lines[0].strip("|").split("|")]
            ncols = len(headers)
            c0_w = 2400 if ncols <= 7 else 2200
            col_ws = [c0_w] + [int((9360 - c0_w) / max(1, ncols - 1))] * max(0, ncols - 1)
            col_ws[-1] += 9360 - sum(col_ws)
            tbl_font_sz = 13 if ncols >= 9 else 15
            tbl_grid_xml = "<w:tblGrid>" + "".join(f'<w:gridCol w:w="{cw}"/>' for cw in col_ws) + "</w:tblGrid>"
            rows_xml = []
            # Header row with <w:tblHeader/> and <w:cantSplit/>
            h_cells = "".join(
                f'<w:tc><w:tcPr><w:tcW w:w="{col_ws[c_idx]}" w:type="dxa"/>'
                '<w:tcBorders><w:top w:val="single" w:sz="10" w:color="111827"/><w:bottom w:val="single" w:sz="6" w:color="334155"/>'
                '<w:left w:val="none"/><w:right w:val="none"/></w:tcBorders></w:tcPr>'
                f'<w:p><w:pPr><w:pStyle w:val="Normal"/><w:spacing w:before="30" w:after="30"/></w:pPr>{_docx_runs(h, tbl_font_sz, bold_all=True)}</w:p></w:tc>'
                for c_idx, h in enumerate(headers)
            )
            rows_xml.append(f"<w:tr><w:trPr><w:tblHeader/><w:cantSplit/></w:trPr>{h_cells}</w:tr>")
            data_lines = tbl_lines[2:]
            for r_idx, rln in enumerate(data_lines):
                cells = [c.strip() for c in rln.strip("|").split("|")]
                is_last = r_idx == len(data_lines) - 1
                is_panel = len(cells) > 1 and cells[0].startswith("**Panel") and all(c == "" for c in cells[1:])
                is_subhead = len(cells) > 1 and cells[0].startswith("**Panel") and any(c != "" for c in cells[1:])
                bdr_top = '<w:top w:val="single" w:sz="8" w:color="334155"/>' if is_subhead else '<w:top w:val="none"/>'
                bdr_bot = (
                    '<w:bottom w:val="single" w:sz="10" w:color="111827"/>' if is_last
                    else ('<w:bottom w:val="single" w:sz="6" w:color="334155"/>' if is_subhead else '<w:bottom w:val="single" w:sz="2" w:color="E2E8F0"/>')
                )
                shd = '<w:shd w:val="clear" w:color="auto" w:fill="F1F5F9"/>' if is_subhead else ('<w:shd w:val="clear" w:color="auto" w:fill="F8FAFC"/>' if is_panel else "")
                rc = "".join(
                    f'<w:tc><w:tcPr><w:tcW w:w="{col_ws[c_idx] if c_idx < len(col_ws) else col_ws[-1]}" w:type="dxa"/>'
                    f'{shd}<w:tcBorders>{bdr_top}{bdr_bot}<w:left w:val="none"/><w:right w:val="none"/></w:tcBorders></w:tcPr>'
                    f'<w:p><w:pPr><w:pStyle w:val="Normal"/><w:spacing w:before="28" w:after="28"/></w:pPr>{_docx_runs(c, tbl_font_sz, bold_all=(is_panel or is_subhead))}</w:p></w:tc>'
                    for c_idx, c in enumerate(cells)
                )
                rows_xml.append(f"<w:tr><w:trPr><w:cantSplit/></w:trPr>{rc}</w:tr>")
            body_xml.append(
                '<w:tbl><w:tblPr><w:tblStyle w:val="TableGrid"/><w:tblW w:w="9360" w:type="dxa"/>'
                '<w:tblLayout w:type="fixed"/>'
                '<w:tblCellMar><w:top w:w="30" w:type="dxa"/><w:bottom w:w="30" w:type="dxa"/>'
                '<w:left w:w="55" w:type="dxa"/><w:right w:w="55" w:type="dxa"/></w:tblCellMar></w:tblPr>'
                + tbl_grid_xml + "".join(rows_xml) + "</w:tbl>"
            )
            body_xml.append('<w:p><w:pPr><w:pStyle w:val="Normal"/><w:spacing w:before="0" w:after="80"/></w:pPr></w:p>')
            continue

        if in_refs:
            add_para(s, ppr='<w:ind w:left="720" w:hanging="720"/><w:spacing w:before="0" w:after="80" w:line="260" w:lineRule="auto"/>', size=18)
        else:
            add_para(s, ppr='<w:spacing w:before="0" w:after="105" w:line="276" w:lineRule="auto"/>', size=20)
        i += 1

    doc_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><w:body>'
        + "".join(body_xml)
        + '<w:sectPr><w:pgSz w:w="12240" w:h="15840"/>'
        '<w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" w:header="720" w:footer="720" w:gutter="0"/></w:sectPr>'
        '</w:body></w:document>'
    )
    styles_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        '<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Georgia" w:hAnsi="Georgia" w:cs="Georgia"/><w:sz w:val="20"/><w:szCs w:val="20"/><w:lang w:val="en-US"/></w:rPr></w:rPrDefault>'
        '<w:pPrDefault><w:pPr><w:spacing w:after="105" w:line="276" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>'
        '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style>'
        '<w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:basedOn w:val="Normal"/><w:qFormat/><w:pPr><w:spacing w:before="0" w:after="150"/></w:pPr><w:rPr><w:b/><w:color w:val="1B365D"/><w:sz w:val="28"/></w:rPr></w:style>'
        '<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:spacing w:before="220" w:after="90"/><w:outlineLvl w:val="0"/></w:pPr><w:rPr><w:b/><w:color w:val="1B365D"/><w:sz w:val="24"/></w:rPr></w:style>'
        '<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:spacing w:before="160" w:after="70"/><w:outlineLvl w:val="1"/></w:pPr><w:rPr><w:b/><w:color w:val="1E293B"/><w:sz w:val="21"/></w:rPr></w:style>'
        '<w:style w:type="paragraph" w:styleId="Caption"><w:name w:val="caption"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:spacing w:before="40" w:after="110"/></w:pPr><w:rPr><w:i/><w:color w:val="334155"/><w:sz w:val="17"/></w:rPr></w:style>'
        '<w:style w:type="table" w:default="1" w:styleId="TableGrid"><w:name w:val="Table Grid"/><w:tblPr><w:tblCellMar><w:top w:w="30" w:type="dxa"/><w:bottom w:w="30" w:type="dxa"/><w:left w:w="55" w:type="dxa"/><w:right w:w="55" w:type="dxa"/></w:tblCellMar></w:tblPr></w:style>'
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
        '</Types>'
    )
    root_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
        '</Relationships>'
    )
    doc_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rIdStyles" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
        + "".join(f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="{mname}"/>' for rid, mname, _ in media_files)
        + '</Relationships>'
    )
    with zipfile.ZipFile(docx_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", root_rels)
        zf.writestr("word/styles.xml", styles_xml)
        zf.writestr("word/document.xml", doc_xml)
        zf.writestr("word/_rels/document.xml.rels", doc_rels)
        for _, mname, mpath in media_files:
            zf.write(mpath, f"word/{mname}")

    # Automated ISO/IEC 29500-1 structural self-check
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    with zipfile.ZipFile(docx_path, "r") as zf:
        for xp in ("[Content_Types].xml", "_rels/.rels", "word/styles.xml", "word/document.xml", "word/_rels/document.xml.rels"):
            ET.fromstring(zf.read(xp))
        doc_root = ET.fromstring(zf.read("word/document.xml"))
        tbls = doc_root.findall(".//w:tbl", ns)
        for t_idx, tbl in enumerate(tbls, 1):
            assert tbl.find("w:tblGrid", ns) is not None, f"DOCX table #{t_idx} missing <w:tblGrid>"
            for tr in tbl.findall("w:tr", ns):
                assert tr.find("w:trPr/w:cantSplit", ns) is not None, f"DOCX table #{t_idx} missing <w:cantSplit/>"
        docx_text = " ".join(t.text or "" for t in doc_root.findall(".//w:t", ns))
        docx_stray = [
            docx_text[max(0, m.start() - 18):m.end() + 24]
            for m in re.finditer(r"\$(?![0-9])|\$[0-9][0-9.,]*\$", docx_text)
        ]
        if docx_stray:
            raise ValueError(f"Stray math '$' leaked into DOCX: {docx_stray[:10]}")
    print(f"Built {docx_path.name} ({docx_path.stat().st_size / 1024.0:.1f} KB, {len(media_files)} 366-DPI PNGs, {len(tbls)} ISO tblGrid+cantSplit tables, 0 stray-$ leaks)")
    return docx_path


def main() -> None:
    import generate_tables_paper4 as gt
    gt.verify_zero_drift(PAPER_DIR / "manuscript-paper4.md")
    chrome = find_chrome()
    md_to_apa7_tex(PAPER_DIR / "manuscript-paper4.md", PAPER_DIR / "manuscript-paper4.tex")
    compile_pdf(
        chrome,
        "manuscript-paper4.md",
        "manuscript-paper4.pdf",
        "Yang (2026) · Delegated Screening vs. Insurance Market Inertia",
        "EMPIRICAL INDUSTRIAL ORGANIZATION & REGULATION · COMPBOND RESEARCH PROGRAM",
    )
    build_paper4_docx(PAPER_DIR / "manuscript-paper4.md", PAPER_DIR / "manuscript-paper4.docx")


if __name__ == "__main__":
    main()
