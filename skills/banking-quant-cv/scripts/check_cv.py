#!/usr/bin/env python3
"""Deterministic checks for a banking or quant CV.

Usage:
    python scripts/check_cv.py CV_FILE [--max-pages N] [--region uk|us]

CV_FILE: .pdf (fullest check: pages, paper, fonts, margins, images, layout),
.docx (also rendered to PDF with LibreOffice when installed, for the layout
checks), .txt or .md, or - to read plain text from stdin.

Prints FIX lines (likely to cost the candidate at the screen) and CHECK lines
(judgement calls, with the evidence), then exits 1 if any FIX was found,
else 0. Standard library only; PDFs are read with pdfplumber if installed,
else pypdf, else the pdftotext command-line tool.
"""

from __future__ import annotations

import argparse
import html
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from collections import Counter
from pathlib import Path

# Bank and trading-firm CV templates use 10-12pt body text and 0.5-1in margins.
MIN_BODY_PT = 10.0       # smaller body text: CHECK
HARD_MIN_BODY_PT = 9.5   # smaller still: FIX, hard to read once printed
MIN_MARGIN_IN = 0.4      # tighter looks crammed and can clip when printed
SPARE_BOTTOM_IN = 1.2    # more blank space than this on page 1 is unused room
MAX_BULLET_CHARS = 230   # about two lines at 10.5-11pt with 0.6in margins
MAX_BULLET_LINES = 2     # measured directly when the PDF layout is readable
MAX_LANGUAGES = 8        # a longer list reads as keywords nobody can defend live
PAPER_PT = {"A4": (595, 842), "Letter": (612, 792)}

BULLET_RE = re.compile(
    r"^\s*([•●▪■◦‣∙·⁃"
    r"*+–-])\s+(\S.*)$"
)
SYMBOL_FONT_RE = re.compile(
    r"symbol|wingding|dingbat|webding|^cmsy|^cmmi|^msam|^msbm|lmmath|"
    r"opensymbol|fontawesome|mt-extra",
    re.I,
)
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = re.compile(r"(?<!\w)\+?\d[\d ()./-]{7,}\d(?!\w)")


# Anything implying a partial CFA designation: "CFA Level I", "CFA, Level II", "CFA L1",
# "CFA (expected 2026)". "Passed Level I of the CFA Program" is the approved form.
CFA_BAD_RE = re.compile(
    r"\bCFA\b[\s,:(\u2013-]*(?:(?:level|lvl\.?|L)\s*(?:I{1,3}|[1-3])\b|expected\b|exp\.)", re.I)
# Visa status (US resumes usually leave it off); "Visa" alone may be the employer.
VISA_RE = re.compile(
    r"\b(?:F-?1|J-?1|H-?1B|(?:STEM )?OPT|CPT)\b|(?i:\b(?:student|work|graduate|tier \d|skilled "
    r"worker|dependant) visa\b|\bvisa (?:status|holder|sponsorship|required)\b|\brequires? "
    r"(?:visa )?sponsorship\b)")
# Any sign of grades: GPA, degree class, percentages, scales, A-levels/IB. A "2.1" counts
# only on a line naming a degree (has_grades), so "2.1 µs" doesn't.
GRADES_RE = re.compile(
    r"\bgpa\b|grade|\d\.\d{1,2}\s*/\s*\d|\bfirst\b|\b2:[12]\b|upper second|lower second|"
    r"distinction|\bmerit\b|cum laude|\d{2}(?:\.\d)?\s?%|predicted|a-levels?|\bib\b|\d{3,4}/\d{3,4}",
    re.I)


DEGREE_RE = re.compile(r"\b(?:B\.?Sc|B\.?A|M\.?Sc|M\.?A|MEng|MSci|BEng|LLB|MPhil|degree|hons|"
                       r"honours|class)\b", re.I)


def has_grades(text):
    return bool(GRADES_RE.search(text)) or any(
        re.search(r"\b2\.[12]\b", ln) and DEGREE_RE.search(ln) for ln in text.splitlines())


def pdf_encrypted(path):
    """True if the PDF carries an encryption dictionary (a password or permission locks)."""
    with open(path, "rb") as f:
        return b"/Encrypt" in f.read()


def has_phone(text):
    """A run of 9-15 digits in phone punctuation; year ranges like 2017-2021 don't count."""
    return any(9 <= len(re.sub(r"\D", "", m.group(0))) <= 15 for m in PHONE_RE.finditer(text))
MONTHS = "jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec"

HEADINGS = [  # (kind, phrases); first match wins, so order matters
    ("summary", ["professional summary", "personal statement", "career objective",
                 "personal profile", "summary", "profile", "objective", "about me"]),
    ("references", ["references", "referees"]),
    ("education", ["education", "academic background", "academic qualifications",
                   "qualifications"]),
    ("experience", ["work experience", "professional experience", "relevant experience",
                    "experience", "employment", "work history", "internships"]),
    ("other", ["leadership", "activities", "extracurricular", "extra-curricular",
               "positions of responsibility", "projects", "research", "publications",
               "awards", "honours", "honors", "competitions", "achievements", "skills",
               "technical skills", "interests", "additional information", "languages"]),
]

WEAK_OPENERS = re.compile(
    r"^(responsible for|helped|helping|assisted|assisting|worked on|working on|"
    r"involved in|participated in|tasked with|duties included|in charge of|"
    r"gained (?:exposure|experience|insight|an understanding)|exposure to|"
    r"learned|learnt|attended|shadowed|observed|was|were)\b",
    re.I,
)
CLICHES = [
    "hard-working", "hardworking", "team player", "passionate", "detail-oriented",
    "detail oriented", "results-driven", "results driven", "self-starter",
    "self starter", "go-getter", "highly motivated", "motivated individual",
    "excellent communication skills", "strong communication skills",
    "excellent interpersonal", "think outside the box", "synergy", "fast learner",
    "quick learner", "works well under pressure", "goal-oriented", "proven track record",
    "dynamic individual", "eager to learn", "seeking a position", "seeking an opportunity",
    "leverage my", "leveraging my", "spearheaded", "cutting-edge", "seamlessly", "meticulous",
    "pivotal role", "orchestrated", "delve",
]
SELF_RATING_RE = re.compile(r"\b(expert|advanced|intermediate|proficient|very good|excellent)\b", re.I)
OFFICE_RE = re.compile(
    r"\b(microsoft word|ms word|microsoft office|ms office|google docs|google sheets|"
    r"outlook|windows (?:10|11))\b",
    re.I,
)
LANGS = ["C++", "C#", "F#", "Python", "Java", "JavaScript", "TypeScript", "Rust", "Golang",
         "Julia", "MATLAB", "SQL", "kdb+", "Haskell", "OCaml", "Scala", "Kotlin", "Swift",
         "VBA", "Bash", "Fortran", "Perl", "Ruby", "PHP", "Lisp", "Clojure", "Erlang",
         "Elixir", "Solidity", "SAS", "Stata", "Verilog", "VHDL", "CUDA", "Lua", "Zig"]

# Mixed UK/US spelling. -ise/-ize is judged only on consistency: Oxford spelling
# (UK) uses -ize, so "organize" is not an error in a UK CV, but mixing is.
IZE_STEMS = (
    "optim|organ|priorit|util|summar|special|recogn|maxim|minim|standard|visual|final|"
    "character|capital|monet|parametr|parallel|vector|custom|general|normal|regular|"
    "initial|serial|digital|modern|mobil|synchron|author|categor|critic|central|harmon|"
    "local|memor|stabil|real|random|token|discret|annual|securit|collateral|amort|"
    "privat|commercial|operational|conceptual|incentiv|rational|revolution|scrutin|emphas"
)
IZE_RE = re.compile(rf"\b(?:{IZE_STEMS})i([sz])(?:e|ed|es|ing|er|ers|ation|ations)\b", re.I)
UK_RE = re.compile(
    r"\b(analys(?:e|ed|ing)|behaviours?|behavioural|colours?|favour\w*|honours?|labour|centres?|"
    r"defence|catalogue|modell(?:ed|ing|er|ers)|travell(?:ed|ing|er|ers)|"
    r"cancell(?:ed|ing)|labell(?:ed|ing)|signall(?:ed|ing)|levell(?:ed|ing)|"
    r"enrolment|fulfil(?:s|ment)?|skilful|judgement|ageing|sceptical|grey)\b",
    re.I,
)
US_RE = re.compile(
    r"\b(analyz(?:e|ed|es|ing)|behaviors?|behavioral|colors?|favor(?:ite|able|ed|s)?|honors?|"
    r"labor|centers?|defense|catalog|model(?:ed|ing|er|ers)|travel(?:ed|ing|er|ers)|"
    r"cancel(?:ed|ing)|label(?:ed|ing)|signal(?:ed|ing)|level(?:ed|ing)|enrollment|"
    r"fulfill(?:s|ment)?|skillful|judgment|aging|skeptical|gray)\b",
    re.I,
)


# --------------------------------------------------------------------- reading
def bullets_from_lines(lines):
    """Turn logical text lines into bullets; join obvious wrapped lines."""
    bullets, cur = [], None
    for line in lines:
        m = BULLET_RE.match(line)
        if m:
            cur = {"glyph": m.group(1), "text": m.group(2).strip(), "lines": None}
            bullets.append(cur)
        elif cur and line.strip() and re.match(r"[a-z0-9(&$£€%]", line.strip()):
            cur["text"] += " " + line.strip()
        else:
            cur = None
    return bullets


def read_text_file(path):
    raw = sys.stdin.read() if path == "-" else Path(path).read_text(encoding="utf-8", errors="replace")
    lines = [re.sub(r"^\s{0,3}#{1,6}\s*", "", ln) for ln in raw.splitlines()]
    return {"text": "\n".join(lines), "bullets": bullets_from_lines(lines), "layout": None,
            "notes": []}


def read_pdf(path):
    locked = pdf_encrypted(path)
    try:
        doc = read_pdf_any(path)
    except Exception:
        if locked:
            sys.exit("PDF is password-protected: portals and parsers can't open it. Export it "
                     "again without a password, then re-run.")
        raise
    if locked:
        doc["notes"].append("FIX|PDF is encrypted (password or permission locks): some "
                            "application portals reject it and parsers may not read it. "
                            "Export it again without protection.")
    return doc


def read_pdf_any(path):
    try:
        import pdfplumber  # noqa: F401
        return read_pdf_plumber(path)
    except ImportError:
        pass
    try:
        from pypdf import PdfReader
    except ImportError:
        PdfReader = None
    if PdfReader:
        reader = PdfReader(path)
        text = "\n".join((p.extract_text() or "") for p in reader.pages)
        box = reader.pages[0].mediabox
        images = 0
        for p in reader.pages:
            try:
                images += len(p.images)
            except Exception:  # some PDFs have unreadable image streams
                pass
        layout = {"pages": len(reader.pages), "size": (float(box.width), float(box.height)),
                  "images": images}
        return {"text": text, "bullets": bullets_from_lines(text.splitlines()),
                "layout": layout, "notes": ["Fonts/margins not checked: pip install pdfplumber."]}
    if shutil.which("pdftotext"):
        out = subprocess.run(["pdftotext", path, "-"], capture_output=True, text=True, check=False)
        text = out.stdout
        return {"text": text, "bullets": bullets_from_lines(text.splitlines()),
                "layout": {"pages": max(1, text.count("\f"))},
                "notes": ["Fonts/margins not checked: pip install pdfplumber."]}
    sys.exit("Cannot read PDF: install pdfplumber (pip install pdfplumber) or pypdf.")


def font_family(name):
    name = name.split("+")[-1]
    if re.match(r"(CM|SF)(R|BX|TI|SL|CSC|SS|BI)\d", name):
        return "Computer Modern"
    if name.startswith(("LMRoman", "LMSans", "LMMono")):
        return "Latin Modern"
    name = re.split(r"[-,]", name)[0]
    name = re.sub(r"(PSMT|PS|MT)$", "", name)
    name = re.sub(r"\d+$", "", name)
    return re.sub(r"(Bold|Italic|Oblique|Regular|Semibold|Light|Medium)+$", "", name) or name


def read_pdf_plumber(path):
    import pdfplumber

    text_parts, bullets = [], []
    fonts, sizes = Counter(), Counter()
    layout = {"images": 0, "photo_like": 0, "two_col": False}
    with pdfplumber.open(path) as pdf:
        layout["pages"] = len(pdf.pages)
        for i, page in enumerate(pdf.pages):
            if i == 0:
                layout["size"] = (float(page.width), float(page.height))
            text_parts.append(page.extract_text() or "")
            chars = [c for c in page.chars if c["text"].strip()]
            for c in chars:
                if SYMBOL_FONT_RE.search(c["fontname"]) or BULLET_RE.match(c["text"] + " x"):
                    continue
                fonts[font_family(c["fontname"])] += 1
                sizes[round(float(c["size"]) * 2) / 2] += 1
            if chars and i == 0:
                layout["margins"] = {
                    "left": min(c["x0"] for c in chars) / 72,
                    "right": (float(page.width) - max(c["x1"] for c in chars)) / 72,
                    "top": min(c["top"] for c in chars) / 72,
                    "bottom": (float(page.height) - max(c["bottom"] for c in chars)) / 72,
                }
            for img in page.images:
                w, h = float(img["x1"]) - float(img["x0"]), float(img["bottom"]) - float(img["top"])
                if w * h > 200:
                    layout["images"] += 1
                    if 40 <= w <= 220 and h > 0 and 0.6 <= w / h <= 1.1:
                        layout["photo_like"] += 1
            right_edge = max((c["x1"] for c in chars), default=0)
            starts, cur, prev = Counter(), None, None
            for line in page.extract_text_lines(strip=True, return_chars=True):
                lchars = [c for c in line["chars"] if c["text"].strip()]
                if not lchars:
                    continue
                # Two-column layouts: many left-aligned segments starting mid-page.
                seg = [lchars[0]]
                for a, b in zip(lchars, lchars[1:]):
                    if b["x0"] - a["x1"] > 0.08 * float(page.width):
                        if seg[0]["x0"] > 0.25 * float(page.width) and len(seg) >= 15 \
                                and seg[-1]["x1"] < right_edge - 3:
                            starts[round(seg[0]["x0"] / 3)] += 1
                        seg = []
                    seg.append(b)
                if seg and seg[0]["x0"] > 0.25 * float(page.width) and len(seg) >= 15 \
                        and seg[-1]["x1"] < right_edge - 3:
                    starts[round(seg[0]["x0"] / 3)] += 1
                # Bullets, counting the physical lines each one occupies.
                m = BULLET_RE.match(line["text"])
                height = max(1.0, float(line["bottom"]) - float(line["top"]))
                if m:
                    cur = {"glyph": m.group(1), "text": m.group(2).strip(), "lines": 1,
                           "x": float(lchars[0]["x0"])}
                    bullets.append(cur)
                elif cur and prev and float(line["x0"]) > cur["x"] + 2 \
                        and float(line["top"]) - float(prev["bottom"]) < height:
                    cur["text"] += " " + line["text"].strip()
                    cur["lines"] += 1
                else:
                    cur = None
                prev = line
            if starts and max(starts.values()) >= 6:
                layout["two_col"] = True
    layout["fonts"] = fonts
    layout["sizes"] = sizes
    return {"text": "\n".join(text_parts), "bullets": bullets, "layout": layout, "notes": []}


def docx_text(xml):
    out = []
    for m in re.finditer(r"<w:t(?:\s[^>]*)?>([^<]*)</w:t>|<w:tab/>|<w:br\b[^>]*/>", xml):
        if m.group(0).startswith("<w:tab"):
            out.append("\t")
        elif m.group(0).startswith("<w:br"):
            out.append("\n")
        else:
            out.append(m.group(1))
    return html.unescape("".join(out))


def read_docx(path):
    with zipfile.ZipFile(path) as z:
        doc = z.read("word/document.xml").decode("utf-8", errors="replace")
        side = [z.read(n).decode("utf-8", errors="replace") for n in z.namelist()
                if re.match(r"word/(header|footer)\d*\.xml$", n)]
        styles = z.read("word/styles.xml").decode("utf-8", errors="replace") \
            if "word/styles.xml" in z.namelist() else ""
    # Paragraph styles that carry list numbering (e.g. Word's "List Bullet").
    list_styles = {m.group(1) for m in re.finditer(
        r'<w:style\b[^>]*w:styleId="([^"]+)"[^>]*>(?:(?!</w:style>).)*?<w:numPr>', styles, re.S)}
    lines = []
    for p in re.findall(r"<w:p(?:\s[^>]*)?>.*?</w:p>", doc, flags=re.S):
        t = docx_text(p).strip()
        style = re.search(r'<w:pStyle w:val="([^"]+)"', p)
        listed = "<w:numPr>" in p or (style and style.group(1) in list_styles)
        if t:
            lines.append(("• " if listed and not BULLET_RE.match(t) else "") + t)
    notes, layout = [], {}
    size = re.search(r"<w:pgSz\b[^>]*>", doc)
    if size:
        w, h = re.search(r'w:w="(\d+)"', size.group(0)), re.search(r'w:h="(\d+)"', size.group(0))
        if w and h:
            layout["size"] = (int(w.group(1)) / 20, int(h.group(1)) / 20)
    mar = re.search(r"<w:pgMar\b[^>]*>", doc)
    if mar:
        get = lambda k: re.search(rf'w:{k}="(-?\d+)"', mar.group(0))  # noqa: E731
        if all(get(k) for k in ("left", "right", "top", "bottom")):
            layout["margins"] = {k: abs(int(get(k).group(1))) / 1440
                                 for k in ("left", "right", "top", "bottom")}
    layout["images"] = doc.count("<pic:pic") + doc.count("<v:imagedata")
    if "<w:txbxContent" in doc:
        notes.append("CHECK|Text boxes found: some applicant tracking systems drop text "
                     "inside them. Use plain paragraphs with tab stops.")
    if any(EMAIL_RE.search(docx_text(s)) or has_phone(docx_text(s)) for s in side):
        notes.append("CHECK|Contact details sit in the Word header/footer, which some "
                     "applicant tracking systems skip. Put them in the body.")
    rendered = render_docx(path)
    if rendered:
        pdf_layout = read_pdf(rendered)["layout"]
        pdf_layout.pop("images", None)
        layout.update(pdf_layout)
        notes.append("INFO|Pages, fonts and margins measured on a LibreOffice rendering; "
                     "Word can differ slightly, so confirm on the exported PDF.")
    else:
        notes.append("INFO|Page count not checked: export to PDF and re-run on the PDF.")
    return {"text": "\n".join(lines), "bullets": bullets_from_lines(lines),
            "layout": layout, "notes": notes, "side_text": "\n".join(docx_text(x) for x in side)}


def render_docx(path):
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        return None
    out = Path(tempfile.mkdtemp(prefix="check_cv_"))
    try:
        subprocess.run([soffice, f"-env:UserInstallation=file://{out}/profile", "--headless",
                        "--convert-to", "pdf", "--outdir", str(out), str(path)],
                       capture_output=True, timeout=180, check=False)
    except (subprocess.TimeoutExpired, OSError):
        return None
    pdf = out / (Path(path).stem + ".pdf")
    return str(pdf) if pdf.exists() else None


# ---------------------------------------------------------------------- checks
def heading_kind(line):
    s = re.sub(r"[^a-z& -]", "", line.lower()).strip()
    if not s or len(s.split()) > 5 or len(line.strip()) > 45:
        return None
    for kind, phrases in HEADINGS:
        if any(s == p or s.startswith(p + " ") or s.startswith(p + " &") for p in phrases):
            return kind
    return None


def short(s, n=70):
    s = " ".join(s.split())
    return s if len(s) <= n else s[: n - 1] + "…"


def examples(items, k=3, n=55):
    """Up to k distinct, shortened examples: 'a' | 'b' | 'c' (+N more)."""
    uniq = list(dict.fromkeys(short(t, n) for t in items))
    more = f" (+{len(uniq) - k} more)" if len(uniq) > k else ""
    return " | ".join(f"'{u}'" for u in uniq[:k]) + more


def run_checks(doc, max_pages, region):
    fix, check, info = [], [], []
    text, bullets, lay = doc["text"], doc["bullets"], doc["layout"] or {}
    low = text.lower()
    for note in doc["notes"]:
        level, _, msg = note.partition("|")
        {"FIX": fix, "CHECK": check, "INFO": info}.get(level, info).append(msg or level)

    # Layout (PDF, or rendered DOCX)
    if len(text.strip()) < 200:
        fix.append("Almost no machine-readable text: this looks like a scanned or image PDF. "
                   "Applicant tracking systems and recruiter search can't read it; export "
                   "from Word or LaTeX instead." if doc["layout"] else
                   "Under 200 characters of text: pass the whole CV.")
        return fix, check, info
    pages = lay.get("pages")
    if pages and pages > max_pages:
        fix.append(f"{pages} pages; the limit for this CV is {max_pages}. Cut, don't shrink.")
    if lay.get("size"):
        w, h = lay["size"]
        paper = next((k for k, (pw, ph) in PAPER_PT.items()
                      if abs(w - pw) < 4 and abs(h - ph) < 4), f"{w:.0f}x{h:.0f}pt")
        if region == "us" and paper == "A4":
            info.append("A4 page: US recruiters print on Letter; switch if you can.")
        if region == "uk" and paper == "Letter":
            info.append("Letter page: UK/EU recruiters print on A4; switch if you can.")
        info.append(f"Paper: {paper}")
    sizes = lay.get("sizes")
    if sizes:
        body = sizes.most_common(1)[0][0]
        if body < HARD_MIN_BODY_PT:
            fix.append(f"Body text is {body:g}pt: too small to read printed. Use 10-12pt "
                       "and cut words instead.")
        elif body < MIN_BODY_PT:
            check.append(f"Body text is {body:g}pt: bank templates use 10-12pt. Cut words "
                         "rather than shrink the type.")
        info.append(f"Body text: {body:g}pt")
    fonts = lay.get("fonts")
    if fonts:
        total = sum(fonts.values())
        main = [f for f, n in fonts.most_common() if n / total >= 0.03]
        if len(main) > 2:
            check.append(f"{len(main)} font families ({', '.join(main)}): use one, two at most.")
        info.append("Fonts: " + ", ".join(main))
    mg = lay.get("margins")
    if mg:
        tight = {k: v for k, v in mg.items() if v < MIN_MARGIN_IN and k != "bottom"}
        if tight:
            check.append("Margins under 0.4in (" + ", ".join(f"{k} {v:.2f}in" for k, v in
                         tight.items()) + "): looks crammed and can clip when printed.")
        if pages == 1 and mg.get("bottom", 0) > SPARE_BOTTOM_IN:
            check.append(f"{mg['bottom']:.1f}in blank at the bottom of page 1: room for "
                         "one more strong line, or slightly larger type.")
        info.append("Margins (in): " + " ".join(f"{k[0].upper()}{v:.2f}" for k, v in mg.items()))
    if lay.get("images"):
        what = " (one looks like a photo)" if lay.get("photo_like") else ""
        check.append(f"{lay['images']} embedded image(s){what}: no photos, logos or skill "
                     "bars for UK/US banks and trading firms; they carry no information "
                     "for applicant tracking systems.")
    if lay.get("two_col"):
        check.append("Looks like a two-column layout: screeners and applicant tracking "
                     "systems read single-column CVs most reliably.")

    # Structure
    kinds = [k for k in (heading_kind(ln) for ln in text.splitlines()) if k]
    if "summary" in kinds:
        check.append("Profile/summary/objective section: screeners skip these. Cut it, unless "
                     "you are an experienced hire changing track (then 1-2 factual lines).")
    if "references" in kinds or re.search(r"references (?:are )?available", low):
        fix.append("Delete references / 'available on request': it wastes a line.")
    if "education" in kinds and "experience" in kinds and \
            kinds.index("experience") < kinds.index("education"):
        info.append("Experience is above Education: right only after 1-2+ years full-time.")
    if "education" not in kinds:
        check.append("No 'Education' heading found: it should be a clearly labelled section.")
    head = [ln.strip().lower() for ln in text.splitlines() if ln.strip()][:3]
    if any(h in ("curriculum vitae", "cv", "resume", "résumé") for h in head):
        check.append("Drop the 'CV'/'Resume' title: your name is the heading.")

    # Contact and personal data
    if not EMAIL_RE.search(text + doc.get("side_text", "")):
        fix.append("No email address found in the text (if it's in an image or the header, "
                   "move it into the body).")
    if not has_phone(text + doc.get("side_text", "")):
        check.append("No phone number found.")
    if "education" in kinds and not has_grades(text):
        check.append("No grades found: screeners read missing grades as low ones. Give degree "
                     "class or GPA with its scale (and A-levels or test scores while a student); "
                     "experienced hires outside PE recruiting may drop them.")
    if region == "us" and VISA_RE.search(text):
        check.append(f"Visa status ('{VISA_RE.search(text).group(0)}') on a US resume: US "
                     "career services advise leaving it off and answering the application "
                     "form's sponsorship question instead.")
    if re.search(r"\b(date of birth|d\.o\.b\.?|dob\b|marital status|religion\s*:|gender\s*:|"
                 r"age\s*:\s*\d)", low):
        fix.append("Remove date of birth / age / marital status / gender / religion: not "
                   "expected by UK/US banks and trading firms, and they invite bias.")
    found = [n for n, rx in (("LinkedIn", r"linkedin\.com/"), ("GitHub", r"github\.com/"),
                             ("Google Scholar", r"scholar\.google")) if re.search(rx, low)]
    if found:
        info.append("Links found: " + ", ".join(found) + " (check each one opens and is tidy).")

    # Credentials wording
    cfa = [ln.strip() for ln in text.splitlines() if CFA_BAD_RE.search(ln)]
    if cfa:
        fix.append(f"'{short(cfa[0])}' implies a partial CFA designation, which CFA "
                   "Institute prohibits. Write 'Passed Level I of the CFA "
                   "Program', or 'Level II Candidate in the CFA Program' only while registered "
                   "for that exam or awaiting its result.")
    for m in re.finditer(r"\bGPA\b[^0-9\n]{0,15}(\d\.\d{1,2})\b(?!\s*/)", text):
        check.append(f"GPA {m.group(1)} has no scale: write it as {m.group(1)}/4.00 (or the "
                     "local scale).")
    if OFFICE_RE.search(text):
        check.append(f"'{OFFICE_RE.search(text).group(0)}' signals nothing: list Excel only "
                     "with depth (modelling, VBA) and drop basic office tools.")
    langs = {lang for lang in LANGS
             if re.search(rf"(?<![\w+#]){re.escape(lang)}(?![\w+#])", text, re.I)}
    rated = [ln for ln in text.splitlines() if SELF_RATING_RE.search(ln) and any(
        re.search(rf"(?<![\w+#]){re.escape(lang)}(?![\w+#])", ln, re.I) for lang in LANGS)]
    if rated:
        check.append("Self-rated programming levels: firms calibrate 'advanced' or 'expert' "
                     "against professionals. Show depth with specifics instead: " + examples(rated))
    if len(langs) > MAX_LANGUAGES:
        check.append(f"{len(langs)} programming languages listed: interviewers may test any "
                     "of them live. Keep the ones you can code in under pressure, and show depth.")

    # Bullets
    if not bullets:
        info.append("No bullet points detected; bullet checks skipped.")
    weak, pron, long_ = [], [], []
    for b in bullets:
        t = b["text"]
        if WEAK_OPENERS.match(t):
            weak.append(t)
        if re.search(r"\b(my|me|we|our|us)\b", t) or \
                re.search(r"(?:^|[.;:,]\s+|\band\s+|\bthen\s+)I\s+(?!(?:and|or|to)\b)[a-z]", t):
            pron.append(t)
        lines = b.get("lines")
        if (lines and lines > MAX_BULLET_LINES) or (not lines and len(t) > MAX_BULLET_CHARS):
            long_.append(f"{t} ({lines} lines)" if lines else f"{t} ({len(t)} chars)")
    for items, msg in ((weak, "Weak openers (lead with the action and the result)"),
                       (pron, "First-person pronouns (drop them)"),
                       (long_, "Bullets over two lines (cut to two at most)")):
        if items:
            check.append(f"{msg}, {len(items)}: " + examples(items))
    cl = [c for c in CLICHES if re.search(rf"\b{re.escape(c)}\b", low)]
    if cl:
        check.append("Cliches or AI-sounding words (" + ", ".join(cl) + "): cut them and let "
                     "the evidence show it, in the candidate's own words.")
    if bullets:
        unq = [b["text"] for b in bullets if not re.search(
            r"\d|\b(one|two|three|four|five|six|seven|eight|nine|ten|twelve|dozens?|"
            r"hundreds?|thousands?|millions?|billions?|half|doubled?|tripled?|first|top)\b",
            b["text"], re.I)]
        info.append(f"Bullets: {len(bullets)}, with a number: {len(bullets) - len(unq)}")
        if len(unq) > len(bullets) / 2:
            check.append(f"Only {len(bullets) - len(unq)}/{len(bullets)} bullets carry a number "
                         "(size, %, count, rank, time saved); add one where it is true: "
                         + examples(unq))
        verbs = Counter(re.sub(r"\W", "", b["text"].split()[0].lower()) for b in bullets)
        rep = [f"{v} x{n}" for v, n in verbs.most_common() if n >= 3 and v]
        if rep:
            check.append("Repeated opening verbs (" + ", ".join(rep) + "): vary them.")
        glyphs = {("•" if g in "•∙·" else g) for g in
                  (b["glyph"] for b in bullets)}
        if len(glyphs) > 1:
            check.append("Mixed bullet symbols (" + " ".join(sorted(glyphs)) + "): use one.")
        stops = sum(b["text"].rstrip().endswith(".") for b in bullets)
        if 2 <= stops <= len(bullets) - 2:
            check.append(f"{stops} of {len(bullets)} bullets end with a full stop: all or none.")

    # Consistency: dates and spelling
    styles = set()
    if re.search(r"\b(january|february|march|april|august|september|october|november|"
                 r"december)\s+\d{4}\b", low):  # June/July: often unabbreviated anyway
        styles.add("Month YYYY")
    if re.search(rf"\b({MONTHS})\s+\d{{4}}\b", low):
        styles.add("Mon YYYY")
    if re.search(rf"\b({MONTHS})\.\s*\d{{4}}\b", low):
        styles.add("Mon. YYYY")
    if re.search(r"(?<![\d.])(0?[1-9]|1[0-2])\s*/\s*(19|20)\d{2}\b", low):
        styles.add("MM/YYYY")
    if re.search(rf"\b({MONTHS})[a-z]*\.?\s*['’]\d{{2}}\b", low):
        styles.add("Mon 'YY")
    if len(styles) > 1:
        check.append("Dates mix formats (" + ", ".join(sorted(styles)) + "): pick one.")
    if re.search(r"\bsep\b", low) and re.search(r"\bsept\b", low):
        check.append("Both 'Sep' and 'Sept' used: pick one.")
    seps = {{"—": "—", "to": "to"}.get(s.lower(), "-" if s == "-" else "–")
            for s in re.findall(rf"(?:\d{{4}}|\b(?:{MONTHS})[a-z]*\.?)\s*(–|—|-|to)\s*"
                                rf"(?=present|current|now|ongoing|{MONTHS}|\d)", low)}
    if len(seps) > 1:
        check.append("Date ranges mix separators (" + " ".join(sorted(seps)) + "): use one.")
    ends = {e.lower() for e in re.findall(r"(?:–|—|-|to)\s*(present|current|now|ongoing)",
                                          low)}
    if len(ends) > 1:
        check.append("Open-ended dates mix " + "/".join(sorted(ends)) + ": use one word.")
    ize = Counter(m.group(1).lower() for m in IZE_RE.finditer(text))
    if ize["s"] and ize["z"]:
        check.append("Mixed -ise and -ize spellings: pick one.")
    uk = sorted({m.group(0).lower() for m in UK_RE.finditer(text)})
    us = sorted({m.group(0).lower() for m in US_RE.finditer(text)})
    if uk and us:
        check.append(f"Mixed UK/US spelling: UK {', '.join(uk[:4])} vs US {', '.join(us[:4])}. "
                     "UK spelling for UK/EU/Asia roles, US for US roles.")
    elif region == "us" and (uk or ize["s"]):
        check.append("UK spellings in a US CV: " + ", ".join(uk[:5] or ["-ise endings"]) + ".")
    elif region == "uk" and us:
        check.append(f"US spellings in a UK CV: {', '.join(us[:5])}.")

    info.append(f"Words: {len(text.split())}")
    return fix, check, info


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("cv", help=".pdf, .docx, .txt or .md file, or - for stdin")
    ap.add_argument("--max-pages", type=int, default=1,
                    help="page limit: 1 (default) for students, analysts and most quants; "
                         "2 for PhDs and experienced hires")
    ap.add_argument("--region", choices=["uk", "us"], help="expected spelling and paper size")
    args = ap.parse_args()

    ext = Path(args.cv).suffix.lower()
    if args.cv != "-" and not Path(args.cv).is_file():
        sys.exit(f"File not found: {args.cv}")
    if ext == ".pdf":
        doc = read_pdf(args.cv)
    elif ext == ".docx":
        doc = read_docx(args.cv)
    elif ext == ".doc":
        sys.exit("Legacy .doc: save as .docx or export to PDF, then re-run.")
    else:
        doc = read_text_file(args.cv)

    fix, check, info = run_checks(doc, args.max_pages, args.region)
    print(f"check_cv: {args.cv}")
    if info:
        print("  " + " | ".join(info))
    for label, items in (("FIX", fix), ("CHECK", check)):
        if items:
            print(f"\n{label} ({len(items)})")
            for item in dict.fromkeys(items):
                print(f"  - {item}")
    if not fix and not check:
        print("\nNo issues found by the automatic checks. Still read it as a screener would.")
    sys.exit(1 if fix else 0)


if __name__ == "__main__":
    main()
