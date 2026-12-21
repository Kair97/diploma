"""Small document engine: one content description -> Word (.docx) and LaTeX (.tex).

Content is a list of blocks (tuples), see content.py. Inline markup inside text:
    $...$          mathematics in LaTeX notation (a small subset is converted to Unicode for Word)
    **bold**       *italic*       `code`
    [@key1;@key2]  citation (numbered in order of first appearance, IEEE style)
    {ref:label}    number of a figure / table / equation / algorithm / section
"""
import os
import re

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

import refs as refdb

FONT = "Times New Roman"
MONO = "Consolas"
BODY_PT = 12
LINE_SPACING = 1.3

# ---------------------------------------------------------------------------------------------- numbering


class Numbering:
    """First pass over the blocks: assigns chapter / section / float numbers and citation numbers."""

    def __init__(self, blocks):
        self.labels = {}
        self.cites = []
        self.headings = []  # (level, number, text)
        chap = sec = sub = 0
        appendix = None
        counters = {}
        prefix = ""
        for b in blocks:
            kind = b[0]
            if kind == "h1":
                chap += 1
                sec = sub = 0
                prefix = str(chap)
                counters = {}
                b[1]["number"] = prefix
                self._label(b[1], prefix)
                self.headings.append((1, prefix, b[1]["text"]))
            elif kind == "h1*":
                prefix = ""
                counters = {}
                self.headings.append((1, "", b[1]["text"]))
            elif kind == "appendix":
                appendix = chr(ord("A") + (0 if appendix is None else ord(appendix) - ord("A") + 1))
                prefix = appendix
                sec = sub = 0
                counters = {}
                b[1]["number"] = appendix
                self._label(b[1], appendix)
                self.headings.append((1, "Appendix " + appendix, b[1]["text"]))
            elif kind == "h2":
                sec += 1
                sub = 0
                b[1]["number"] = f"{prefix}.{sec}" if prefix else ""
                self._label(b[1], b[1]["number"])
                self.headings.append((2, b[1]["number"], b[1]["text"]))
            elif kind == "h3":
                sub += 1
                b[1]["number"] = f"{prefix}.{sec}.{sub}" if prefix else ""
                self._label(b[1], b[1]["number"])
            elif kind in ("fig", "table", "eq", "alg"):
                counters[kind] = counters.get(kind, 0) + 1
                b[1]["number"] = f"{prefix}.{counters[kind]}" if prefix else str(counters[kind])
                self._label(b[1], b[1]["number"])
            for text in self._texts(b):
                for m in re.finditer(r"\[@([^\]]+)\]", text):
                    for key in m.group(1).split(";"):
                        key = key.strip().lstrip("@")
                        if key not in refdb.REFS:
                            raise KeyError(f"unknown reference {key}")
                        if key not in self.cites:
                            self.cites.append(key)

    def _label(self, d, number):
        if d.get("label"):
            if d["label"] in self.labels:
                raise KeyError("duplicate label " + d["label"])
            self.labels[d["label"]] = number

    @staticmethod
    def _texts(b):
        d = b[1] if len(b) > 1 and isinstance(b[1], dict) else {}
        out = [d.get(k, "") for k in ("text", "caption") if isinstance(d.get(k, ""), str)]
        out += [x for x in d.get("items", [])]
        for row in d.get("rows", []):
            out += [c for c in row if isinstance(c, str)]
        return out

    def cite_number(self, key):
        return self.cites.index(key) + 1


def compress(nums):
    """[1,2,3,5] -> '1–3, 5'"""
    nums = sorted(set(nums))
    out, i = [], 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        out.append(str(nums[i]) if i == j else (f"{nums[i]}, {nums[j]}" if j == i + 1 else f"{nums[i]}\u2013{nums[j]}"))
        i = j + 1
    return ", ".join(out)


# ---------------------------------------------------------------------------------------------- inline parsing

TOKEN = re.compile(r"(\$[^$]+\$|\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`|\[@[^\]]+\]|\{ref:[^}]+\})")


def tokens(text):
    """Yields (kind, payload) with kind in text, math, bold, italic, code, cite, ref."""
    for part in TOKEN.split(text):
        if not part:
            continue
        if part.startswith("$"):
            yield "math", part[1:-1]
        elif part.startswith("**"):
            yield "bold", part[2:-2]
        elif part.startswith("*"):
            yield "italic", part[1:-1]
        elif part.startswith("`"):
            yield "code", part[1:-1]
        elif part.startswith("[@"):
            yield "cite", [k.strip().lstrip("@") for k in part[2:-1].split(";")]
        elif part.startswith("{ref:"):
            yield "ref", part[5:-1]
        else:
            yield "text", part


def typographic(s):
    """Straight quotes -> curly, ' -- ' -> en dash (Word output only)."""
    s = re.sub(r'"([^"]*)"', "\u201c\\1\u201d", s)
    s = s.replace(" -- ", " \u2013 ").replace("--", "\u2013")
    return s.replace("\u2217", "*")


# ---------------------------------------------------------------------------------------------- LaTeX math -> Unicode runs (for Word)

SYMBOLS = {
    "le": "\u2264", "leq": "\u2264", "ge": "\u2265", "geq": "\u2265", "ne": "\u2260", "neq": "\u2260", "cdot": "\u00b7", "times": "\u00d7",
    "infty": "\u221e", "in": "\u2208", "notin": "\u2209", "to": "\u2192", "rightarrow": "\u2192", "leftarrow": "\u2190", "approx": "\u2248",
    "ldots": "\u2026", "dots": "\u2026", "cup": "\u222a", "cap": "\u2229", "subseteq": "\u2286", "setminus": "\u2216", "forall": "\u2200",
    "exists": "\u2203", "sum": "\u2211", "lfloor": "\u230a", "rfloor": "\u230b", "lceil": "\u2308", "rceil": "\u2309", "ll": "\u226a",
    "gg": "\u226b", "pm": "\u00b1", "emptyset": "\u2205", "mid": "|", "ell": "\u2113", "langle": "\u27e8", "rangle": "\u27e9",
    "alpha": "\u03b1", "beta": "\u03b2", "gamma": "\u03b3", "delta": "\u03b4", "varepsilon": "\u03b5", "epsilon": "\u03b5", "lambda": "\u03bb",
    "mu": "\u03bc", "pi": "\u03c0", "rho": "\u03c1", "sigma": "\u03c3", "tau": "\u03c4", "varphi": "\u03c6", "phi": "\u03c6", "omega": "\u03c9",
    "Delta": "\u0394", "Theta": "\u0398", "Omega": "\u03a9", "Sigma": "\u03a3", "Pi": "\u03a0",
    "{": "{", "}": "}", ",": "\u2009", ";": " ", " ": " ", "quad": "   ", "qquad": "      ", "%": "%", "_": "_", "&": "&",
    "left": "", "right": "", "big": "", "Big": "", "displaystyle": "", "nolimits": "", "limits": "",
}
UPRIGHT = {"log", "min", "max", "deg", "dist", "exp", "ln", "arg", "lim", "Pr", "mod"}


def _group(s, i):
    """Returns (content, next index) of the {group} or single token starting at s[i]."""
    while i < len(s) and s[i] == " ":
        i += 1
    if i >= len(s):
        return "", i
    if s[i] == "{":
        depth, j = 1, i + 1
        while j < len(s) and depth:
            depth += s[j] == "{"
            depth -= s[j] == "}"
            j += 1
        return s[i + 1:j - 1], j
    if s[i] == "\\":
        m = re.match(r"\\([A-Za-z]+|.)", s[i:])
        return m.group(0), i + len(m.group(0))
    return s[i], i + 1


GREEK = {"alpha", "beta", "gamma", "delta", "varepsilon", "epsilon", "lambda", "mu", "pi", "rho", "sigma", "tau", "varphi", "phi", "omega", "ell"}


def math_runs(s, script=None, spaced=True):
    """LaTeX subset -> list of (text, italic, script) with script in None / 'sup' / 'sub'.
    spaced=True adds blanks around binary operators (plain-text rendering); Word equations space them themselves."""
    out = []

    def emit(t, italic=False, sc=None):
        if t:
            out.append((t, italic, sc or script))

    i = 0
    while i < len(s):
        c = s[i]
        if c == "\\":
            m = re.match(r"\\([A-Za-z]+|.)", s[i:])
            name = m.group(1)
            i += len(m.group(0))
            if name in ("text", "mathrm", "operatorname", "textrm", "mathit", "textit", "mathbf", "textbf", "mathsf", "texttt"):
                g, i = _group(s, i)
                emit(g, italic=name in ("mathit", "textit"))
            elif name == "mathbb":
                g, i = _group(s, i)
                emit({"Z": "ℤ", "R": "ℝ", "N": "ℕ"}[g])
            elif name == "frac":
                a, i = _group(s, i)
                b, i = _group(s, i)
                simple = lambda x: re.fullmatch(r"[A-Za-z0-9]+|\\[A-Za-z]+", x.strip()) is not None
                out.extend(math_runs(a if simple(a) else "(" + a + ")", script, spaced))
                emit("/")
                out.extend(math_runs(b if simple(b) else "(" + b + ")", script, spaced))
            elif name == "sqrt":
                g, i = _group(s, i)
                emit("\u221a")
                out.extend(math_runs(g if re.fullmatch(r"[A-Za-z0-9]", g) else "(" + g + ")", script, spaced))
            elif name in ("tilde", "widetilde"):
                g, i = _group(s, i)
                out.extend(math_runs(g, script, spaced))
                emit("\u0303")
            elif name in ("bar", "overline", "hat"):
                g, i = _group(s, i)
                out.extend(math_runs(g, script, spaced))
                emit("\u0304" if name != "hat" else "\u0302")
            elif name in UPRIGHT:
                emit(name)
            elif name in SYMBOLS:
                emit(SYMBOLS[name], italic=name in GREEK)
            else:
                raise ValueError(f"unsupported LaTeX command \\{name} in: {s}")
        elif c in "^_":
            g, i = _group(s, i + 1)
            out.extend(math_runs(g, "sup" if c == "^" else "sub", spaced))
        elif c in "{}":
            i += 1
        elif c.isalpha():
            j = i
            while j < len(s) and s[j].isalpha():
                j += 1
            emit(s[i:j], italic=True)
            i = j
        elif c == "-":
            emit("\u2212")
            i += 1
        elif c == "'":
            if out and out[-1][2] == script:  # prime: attach to the preceding symbol
                out[-1] = (out[-1][0] + "\u2032", out[-1][1], out[-1][2])
            else:
                emit("\u2032")
            i += 1
        elif c in "=<>+" and script is None:
            emit(" " + c + " " if spaced else c)
            i += 1
        elif c == " ":
            i += 1
        else:
            emit(c)
            i += 1
    return out


# ---------------------------------------------------------------------------------------------- Word renderer


class DocxRenderer:
    def __init__(self, blocks, fig_dir):
        self.blocks = blocks
        self.num = Numbering(blocks)
        self.fig_dir = fig_dir
        self.doc = Document()
        self._setup()

    # ---- document setup
    def _setup(self):
        d = self.doc
        sec = d.sections[0]
        sec.page_width, sec.page_height = Cm(21), Cm(29.7)
        sec.left_margin, sec.right_margin, sec.top_margin, sec.bottom_margin = Cm(3), Cm(1.5), Cm(2), Cm(2)
        st = d.styles["Normal"]
        st.font.name = FONT
        st.font.size = Pt(BODY_PT)
        st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
        st.paragraph_format.line_spacing = LINE_SPACING
        st.paragraph_format.space_after = Pt(0)
        for name, size, before, after in (("Heading 1", 14, 0, 12), ("Heading 2", 13, 12, 6), ("Heading 3", 12, 10, 4)):
            h = d.styles[name]
            h.font.name = FONT
            h.font.size = Pt(size)
            h.font.bold = True
            h.font.italic = False
            h.font.color.rgb = RGBColor(0, 0, 0)
            h.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
            h.element.rPr.rFonts.set(qn("w:ascii"), FONT)
            h.element.rPr.rFonts.set(qn("w:hAnsi"), FONT)
            h.paragraph_format.space_before = Pt(before)
            h.paragraph_format.space_after = Pt(after)
            h.paragraph_format.keep_with_next = True
            h.paragraph_format.line_spacing = 1.0
        # ask Word to refresh the table of contents when the file is opened
        upd = OxmlElement("w:updateFields")
        upd.set(qn("w:val"), "true")
        d.settings.element.append(upd)

    def _page_number_footer(self, section):
        p = section.footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        self._field(p, "PAGE")

    @staticmethod
    def _field(paragraph, instr, placeholder=""):
        run = paragraph.add_run()
        for t, text in (("begin", None), (None, instr), ("separate", None), ("text", placeholder), ("end", None)):
            if t in ("begin", "separate", "end"):
                e = OxmlElement("w:fldChar")
                e.set(qn("w:fldCharType"), t)
                if t == "begin":
                    e.set(qn("w:dirty"), "true")
            elif t == "text":
                e = OxmlElement("w:t")
                e.text = text
            else:
                e = OxmlElement("w:instrText")
                e.set(qn("xml:space"), "preserve")
                e.text = text
            run._r.append(e)

    # ---- mathematics as native Word equations (OMML)
    @staticmethod
    def _math_run(text, italic, size):
        r = OxmlElement("m:r")
        if not italic:
            rpr = OxmlElement("m:rPr")
            sty = OxmlElement("m:sty")
            sty.set(qn("m:val"), "p")
            rpr.append(sty)
            r.append(rpr)
        wr = OxmlElement("w:rPr")
        fonts = OxmlElement("w:rFonts")
        fonts.set(qn("w:ascii"), "Cambria Math")
        fonts.set(qn("w:hAnsi"), "Cambria Math")
        wr.append(fonts)
        if size:
            sz = OxmlElement("w:sz")
            sz.set(qn("w:val"), str(int(size * 2)))
            wr.append(sz)
        r.append(wr)
        t = OxmlElement("m:t")
        t.set(qn("xml:space"), "preserve")
        t.text = text
        r.append(t)
        return r

    @staticmethod
    def _merged(runs):
        out = []
        for text, italic, script in runs:
            if out and out[-1][1] == italic and out[-1][2] == script and not italic:
                out[-1] = (out[-1][0] + text, italic, script)
            else:
                out.append((text, italic, script))
        return out

    def omath(self, latex, size=None):
        om = OxmlElement("m:oMath")
        items = []  # top-level elements
        open_script = None  # (kind, container) of the script being filled
        for text, italic, script in self._merged(math_runs(latex, spaced=False)):
            r = self._math_run(text, italic, size)
            if script is None:
                items.append(r)
                open_script = None
            elif open_script and open_script[0] == script:
                open_script[1].append(r)
            else:
                base = items.pop() if items else self._math_run("", False, size)
                el = OxmlElement("m:sSup" if script == "sup" else "m:sSub")
                e = OxmlElement("m:e")
                e.append(base)
                c = OxmlElement("m:sup" if script == "sup" else "m:sub")
                c.append(r)
                el.append(e)
                el.append(c)
                items.append(el)
                open_script = (script, c)
        for it in items:
            om.append(it)
        return om

    # ---- inline
    def inline(self, p, text, size=None, bold=False, italic=False):
        def add(t, b=False, i=False, font=None, script=None):
            r = p.add_run(t)
            r.bold = bold or b or None
            r.italic = italic or i or None
            if size:
                r.font.size = Pt(size)
            if font:
                r.font.name = font
                r._r.rPr.rFonts.set(qn("w:eastAsia"), font)
                r.font.size = Pt((size or BODY_PT) - 1.5)
            if script == "sup":
                r.font.superscript = True
            elif script == "sub":
                r.font.subscript = True
            return r

        for kind, val in tokens(text):
            if kind == "text":
                add(typographic(val))
            elif kind == "bold":
                add(typographic(val), b=True)
            elif kind == "italic":
                add(typographic(val), i=True)
            elif kind == "code":
                add(val, font=MONO)
            elif kind == "math":
                if re.fullmatch(r"[A-Za-z]{1,2}", val):  # a lone variable: ordinary italic text
                    add(val, i=True)
                else:
                    p._p.append(self.omath(val, size))
            elif kind == "cite":
                add("[" + compress([self.num.cite_number(k) for k in val]) + "]")
            elif kind == "ref":
                if val not in self.num.labels and not os.environ.get("THESIS_DRAFT"):
                    raise KeyError("unknown label " + val)
                add(self.num.labels.get(val, "??"))

    def para(self, text, align="justify", indent=True, size=None, bold=False, italic=False, before=0, after=0, keep=False, style=None):
        p = self.doc.add_paragraph(style=style)
        pf = p.paragraph_format
        pf.alignment = {"justify": WD_ALIGN_PARAGRAPH.JUSTIFY, "center": WD_ALIGN_PARAGRAPH.CENTER, "left": WD_ALIGN_PARAGRAPH.LEFT,
                        "right": WD_ALIGN_PARAGRAPH.RIGHT}[align]
        if indent:
            pf.first_line_indent = Cm(1.25)
        pf.space_before, pf.space_after = Pt(before), Pt(after)
        pf.keep_with_next = keep
        self.inline(p, text, size=size, bold=bold, italic=italic)
        return p

    def page_break(self):
        self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    # ---- blocks
    def render(self, path):
        first_h1 = True
        for b in self.blocks:
            kind, d = b[0], (b[1] if len(b) > 1 else {})
            if kind == "titlepage":
                self._titlepage(d)
            elif kind in ("h1", "h1*", "appendix"):
                h = self.doc.add_heading(level=1)
                h.paragraph_format.page_break_before = True
                h.alignment = WD_ALIGN_PARAGRAPH.CENTER
                if kind == "h1":
                    self.inline(h, f"{d['number']} {d['text'].upper()}")
                elif kind == "appendix":
                    self.inline(h, f"APPENDIX {d['number']}. {d['text'].upper()}")
                else:
                    self.inline(h, d["text"].upper())
                first_h1 = False
            elif kind == "h2":
                h = self.doc.add_heading(level=2)
                self.inline(h, (d["number"] + " " if d["number"] else "") + d["text"])
            elif kind == "h3":
                h = self.doc.add_heading(level=3)
                self.inline(h, (d["number"] + " " if d["number"] else "") + d["text"])
            elif kind == "p":
                self.para(d["text"], indent=d.get("indent", True), align=d.get("align", "justify"), italic=d.get("italic", False))
            elif kind == "ul" or kind == "ol":
                for k, item in enumerate(d["items"]):
                    p = self.doc.add_paragraph()
                    p.paragraph_format.left_indent = Cm(1.25)
                    p.paragraph_format.first_line_indent = Cm(-0.6)
                    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                    self.inline(p, ("\u2013\u00a0\u00a0" if kind == "ul" else f"{k + 1})\u00a0") + item)
            elif kind == "eq":
                p = self.doc.add_paragraph()
                pf = p.paragraph_format
                pf.space_before, pf.space_after = Pt(6), Pt(6)
                pf.tab_stops.add_tab_stop(Cm(8.25), WD_TAB_ALIGNMENT.CENTER)
                pf.tab_stops.add_tab_stop(Cm(16.5), WD_TAB_ALIGNMENT.RIGHT)
                p.add_run("\t")
                p._p.append(self.omath(d["text"]))
                p.add_run(f"\t({d['number']})")
            elif kind == "fig":
                p = self.doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_before = Pt(6)
                p.paragraph_format.keep_with_next = True
                p.add_run().add_picture(os.path.join(self.fig_dir, d["file"] + ".png"), width=Cm(d.get("width", 16)))
                self.para(f"Figure {d['number']} \u2013 {d['caption']}", align="center", indent=False, size=11, after=8)
            elif kind == "table":
                self._table(d)
            elif kind == "alg":
                self._algorithm(d)
            elif kind == "toc":
                p = self.doc.add_paragraph()
                self._field(p, 'TOC \\o "1-2" \\h \\z \\u', "Right-click here and choose \u201cUpdate field\u201d to build the table of contents.")
            elif kind == "refs":
                for n, key in enumerate(self.num.cites, 1):
                    p = self.doc.add_paragraph()
                    pf = p.paragraph_format
                    pf.left_indent, pf.first_line_indent = Cm(1.0), Cm(-1.0)
                    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    pf.space_after = Pt(3)
                    pf.line_spacing = 1.0
                    r = p.add_run(f"[{n}]\u00a0")
                    r.font.size = Pt(11)
                    for text, italic in refdb.format_ieee(key):
                        r = p.add_run(text)
                        r.italic = italic or None
                        r.font.size = Pt(11)
            elif kind == "pagebreak":
                self.page_break()
            else:
                raise ValueError("unknown block " + kind)
        self._page_number_footer(self.doc.sections[0])
        self.doc.sections[0].different_first_page_header_footer = True
        self.doc.save(path)

    def _titlepage(self, d):
        for line, size, bold, before in d["lines"]:
            self.para(line, align="center", indent=False, size=size, bold=bold, before=before)

    def _table(self, d):
        self.para(f"Table {d['number']} \u2013 {d['caption']}", align="left", indent=False, size=11, before=8, after=3, keep=True)
        rows = [d["header"]] + d["rows"]
        t = self.doc.add_table(rows=len(rows), cols=len(d["header"]))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        size = d.get("size", 10)
        for i, row in enumerate(rows):
            for j, cell in enumerate(row):
                c = t.cell(i, j)
                p = c.paragraphs[0]
                p.paragraph_format.line_spacing = 1.0
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 or d.get("left") else WD_ALIGN_PARAGRAPH.CENTER
                self.inline(p, str(cell), size=size, bold=(i == 0))
        if d.get("widths"):
            t.autofit = False
            scale = min(1.0, 16.5 / sum(d["widths"]))
            for j, w in enumerate(d["widths"]):
                t.columns[j].width = Cm(w * scale)
            for row in t.rows:
                for j, w in enumerate(d["widths"]):
                    row.cells[j].width = Cm(w * scale)
        sp = self.doc.add_paragraph()
        sp.paragraph_format.space_after = Pt(2)
        sp.paragraph_format.line_spacing = 0.6

    def _algorithm(self, d):
        self.para(f"Algorithm {d['number']} \u2013 {d['caption']}", align="left", indent=False, size=11, before=8, after=3, keep=True)
        t = self.doc.add_table(rows=1, cols=1)
        t.style = "Table Grid"
        c = t.cell(0, 0)
        first = True
        for n, line in enumerate(d["lines"], 1):
            p = c.paragraphs[0] if first else c.add_paragraph()
            first = False
            p.paragraph_format.line_spacing = 1.0
            r = p.add_run(f"{n:>2}  {line}")
            r.font.name = MONO
            r._r.rPr.rFonts.set(qn("w:eastAsia"), MONO)
            r.font.size = Pt(9)
        sp = self.doc.add_paragraph()
        sp.paragraph_format.line_spacing = 0.6


# ---------------------------------------------------------------------------------------------- LaTeX renderer

TEX_ESC = {"&": r"\&", "%": r"\%", "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
           "\u2013": "--", "\u2014": "---", "\u00d7": r"$\times$", "\u2265": r"$\ge$", "\u2264": r"$\le$", "\u2248": r"$\approx$",
           "\u00b5": r"\textmu{}", "\u00b1": r"$\pm$", "\u0394": r"$\Delta$", "\u00a0": "~", "\u2192": r"$\to$", "\u221e": r"$\infty$",
           "\u00d5": r"$\tilde{O}$", "\u00b7": r"$\cdot$", "\u2032": "'", "\u2217": "*", "\u25a1": r"$\square$", "\u201c": "``", "\u201d": "''", "\u2018": "`", "\u2019": "'"}


def tex_escape(s):
    s = re.sub(r'"([^"]*)"', r"``\1''", s)
    s = s.replace("\\", r"\textbackslash ")
    return "".join(TEX_ESC.get(c, c) for c in s)


class LatexRenderer:
    def __init__(self, blocks):
        self.blocks = blocks
        self.num = Numbering(blocks)

    def inline(self, text):
        out = []
        for kind, val in tokens(text):
            if kind == "text":
                out.append(tex_escape(val))
            elif kind == "bold":
                out.append(r"\textbf{" + tex_escape(val) + "}")
            elif kind == "italic":
                out.append(r"\emph{" + tex_escape(val) + "}")
            elif kind == "code":
                out.append(r"\texttt{" + tex_escape(val) + "}")
            elif kind == "math":
                out.append("$" + val + "$")
            elif kind == "cite":
                out.append(r"\cite{" + ",".join(val) + "}")
            elif kind == "ref":
                out.append(r"\ref{" + val + "}")
        return "".join(out)

    def render(self, path):
        L = [r"% Generated by thesis/build.py from thesis/content_*.py. Body text, tables, figures and bibliography of the thesis.",
             r"% AITU requires the approved university LaTeX template: copy everything between \begin{document}",
             r"% and \end{document} into that template (or replace this preamble with the template's preamble).",
             r"\documentclass[12pt,a4paper]{report}", r"\usepackage[T1]{fontenc}", r"\usepackage[utf8]{inputenc}", r"\usepackage{textcomp}",
             r"\usepackage[left=3cm,right=1.5cm,top=2cm,bottom=2cm]{geometry}", r"\usepackage{amsmath,amssymb,amsthm}",
             r"\usepackage{graphicx}", r"\usepackage{booktabs}", r"\usepackage{array}", r"\usepackage{float}", r"\usepackage{caption}",
             r"\usepackage{cite}", r"\usepackage[hidelinks]{hyperref}", r"\graphicspath{{figures/}}",
             r"\floatstyle{ruled}\newfloat{algorithm}{H}{loa}[chapter]\floatname{algorithm}{Algorithm}", r"\begin{document}"]
        in_appendix = False
        for b in self.blocks:
            kind, d = b[0], (b[1] if len(b) > 1 else {})
            lab = r"\label{" + d["label"] + "}" if d.get("label") else ""
            if kind == "titlepage":
                L.append(r"\begin{titlepage}\centering")
                for line, size, bold, before in d["lines"]:
                    if before:
                        L.append(rf"\vspace{{{before}pt}}")
                    txt = self.inline(line) if line.strip() else r"~"
                    L.append((r"{\bfseries " + txt + r"}" if bold else txt) + r"\par")
                L.append(r"\end{titlepage}")
            elif kind == "h1":
                L.append(r"\chapter{" + self.inline(d["text"]) + "}" + lab)
            elif kind == "h1*":
                L.append(r"\chapter*{" + self.inline(d["text"]) + r"}\addcontentsline{toc}{chapter}{" + self.inline(d["text"]) + "}")
            elif kind == "appendix":
                if not in_appendix:
                    L.append(r"\appendix")
                    in_appendix = True
                L.append(r"\chapter{" + self.inline(d["text"]) + "}" + lab)
            elif kind == "h2":
                L.append((r"\section{" if d["number"] else r"\section*{") + self.inline(d["text"]) + "}" + lab)
            elif kind == "h3":
                L.append((r"\subsection{" if d["number"] else r"\subsection*{") + self.inline(d["text"]) + "}" + lab)
            elif kind == "p":
                body = self.inline(d["text"])
                L.append((r"{\itshape " + body + "}" if d.get("italic") else body) + "\n")
            elif kind in ("ul", "ol"):
                env = "itemize" if kind == "ul" else "enumerate"
                L.append(rf"\begin{{{env}}}")
                L += [r"  \item " + self.inline(x) for x in d["items"]]
                L.append(rf"\end{{{env}}}")
            elif kind == "eq":
                L.append(r"\begin{equation}" + lab + "\n  " + d["text"] + "\n" + r"\end{equation}")
            elif kind == "fig":
                L += [r"\begin{figure}[H]\centering", rf"  \includegraphics[width={d.get('width', 16) / 16.5:.2f}\textwidth]{{{d['file']}.pdf}}",
                      r"  \caption{" + self.inline(d["caption"]) + "}" + lab, r"\end{figure}"]
            elif kind == "table":
                cols = "l" + "c" * (len(d["header"]) - 1) if not d.get("left") else "l" * len(d["header"])
                L += [r"\begin{table}[H]\centering\small", r"  \caption{" + self.inline(d["caption"]) + "}" + lab,
                      rf"  \resizebox{{\ifdim\width>\textwidth\textwidth\else\width\fi}}{{!}}{{\begin{{tabular}}{{{cols}}}", r"  \toprule",
                      "  " + " & ".join(r"\textbf{" + self.inline(str(h)) + "}" for h in d["header"]) + r" \\", r"  \midrule"]
                L += ["  " + " & ".join(self.inline(str(c)) for c in row) + r" \\" for row in d["rows"]]
                L += [r"  \bottomrule", r"  \end{tabular}}", r"\end{table}"]
            elif kind == "alg":
                L += [r"\begin{algorithm}", r"\caption{" + self.inline(d["caption"]) + "}" + lab, r"\begin{verbatim}"]
                L += [f"{n:>2}  {line}" for n, line in enumerate(d["lines"], 1)]
                L += [r"\end{verbatim}", r"\end{algorithm}"]
            elif kind == "toc":
                L.append(r"\tableofcontents")
            elif kind == "refs":
                L.append(r"\begin{thebibliography}{99}")
                for key in self.num.cites:
                    body = "".join((r"\emph{" + tex_escape(t) + "}") if it else tex_escape(t) for t, it in refdb.format_ieee(key))
                    body = re.sub(r"Available: (\S+?)\.$", r"Available: \\url{\1}.", body)
                    L.append(rf"\bibitem{{{key}}} " + body)
                L.append(r"\end{thebibliography}")
            elif kind == "pagebreak":
                L.append(r"\clearpage")
        L.append(r"\end{document}")
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(L) + "\n")
