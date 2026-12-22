"""Build a tailored resume from a JSON spec: PDF first (HTML -> headless Chrome), then DOCX for storage.

Microsoft Word is never launched. The DOCX is converted from the PDF (pdf2docx) and never opened or checked.

Usage: build_resume.py <spec.json> [more specs...]
Spec:
{
  "name": "<First>_<Last>_Resume_<Dept>_<Role>",
  "sections": [
    {"heading": "EDUCATION", "entries": [
        {"parts": ["Example University", "MS in ..."], "extra": "GPA: 3.8/4.0", "date": "Expected May 2027"}]},
    {"heading": "EXPERIENCE", "entries": [
        {"parts": ["Company", "Job Title"], "date": "Sep 2026 – Present",
         "sub": "City, ST  |  ...", "bullets": ["...", "..."]}]},
    {"heading": "SKILLS", "skills": [["Customer Service", "..."], ...]}
  ]
}
Name and contact line come from profile/profile.json.
Writes resumes/PDF/<name>.pdf and resumes/DOCX/<name>.docx; prints page count (must be 1).
"""
import html
import json
import pathlib
import sys

from config import DOCX_DIR, PDF_DIR, profile

P = profile()
# Calibri font files from Word (Word is never run). Without Word, Chrome falls back to Carlito/sans-serif.
FONT_DIR = pathlib.Path("/Applications/Microsoft Word.app/Contents/Resources/DFonts")
BLUE, INK, GREY = "#2B547E", "#262626", "#595959"
CONTACT = [x for x in (P["email"], P["phone"], P["city"], P.get("linkedin")) if x]

CSS = f"""
@font-face {{ font-family: Cal; src: url('file://{FONT_DIR}/Calibri.ttf'); }}
@font-face {{ font-family: Cal; font-weight: bold; src: url('file://{FONT_DIR}/Calibrib.ttf'); }}
@font-face {{ font-family: Cal; font-style: italic; src: url('file://{FONT_DIR}/Calibrii.ttf'); }}
@font-face {{ font-family: Cal; font-weight: bold; font-style: italic; src: url('file://{FONT_DIR}/Calibriz.ttf'); }}
@page {{ size: Letter; margin: 0.5in 0.6in; }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{ font-family: Cal, Calibri, Carlito, sans-serif; font-size: 10.5pt; color: {INK}; line-height: 1.2; }}
h1 {{ text-align: center; font-size: 20pt; color: {BLUE}; font-weight: bold; letter-spacing: .5pt; margin-bottom: 1.5pt; }}
.contact {{ text-align: center; font-size: 10pt; margin-bottom: 2pt; }}
.sep {{ color: {GREY}; white-space: pre; }}
h2 {{ font-size: 11pt; color: {BLUE}; font-weight: bold; border-bottom: 1pt solid {BLUE}; padding-bottom: 1pt;
      margin: 7.5pt 0 3.5pt; break-after: avoid; }}
.entry {{ display: flex; justify-content: space-between; margin-top: 2pt; break-after: avoid; }}
.entry b {{ font-weight: bold; }} .entry .x {{ font-weight: normal; }}
.date {{ font-style: italic; white-space: nowrap; padding-left: 8pt; }}
.sub {{ font-size: 10pt; color: {GREY}; margin-bottom: 1pt; break-after: avoid; }}
ul {{ list-style: none; }}
li {{ position: relative; padding-left: 20pt; margin-bottom: .6pt; }}
li::before {{ content: ""; position: absolute; left: 8pt; top: 4.6pt; width: 3.6pt; height: 3.6pt; border-radius: 50%; background: {INK}; }}
.skill {{ margin-bottom: 1.2pt; }}
"""


def e(s):
    return html.escape(s)


def to_html(spec):
    sep = '<span class="sep">  |  </span>'
    contact = '<span class="sep">   |   </span>'.join(e(c) for c in CONTACT)
    out = [f"<h1>{e(P['name'].upper())}</h1><div class='contact'>{contact}</div>"]
    for sec in spec["sections"]:
        out.append(f"<h2>{e(sec['heading'])}</h2>")
        for en in sec.get("entries", []):
            left = sep.join(f"<b>{e(p)}</b>" for p in en["parts"])
            if en.get("extra"):
                left += sep + f"<span class='x'>{e(en['extra'])}</span>"
            out.append(f"<div class='entry'><span>{left}</span><span class='date'>{e(en.get('date', ''))}</span></div>")
            if en.get("sub"):
                out.append(f"<div class='sub'>{e(en['sub']).replace('  |  ', sep)}</div>")
            if en.get("bullets"):
                out.append("<ul>" + "".join(f"<li>{e(b)}</li>" for b in en["bullets"]) + "</ul>")
        for label, text in sec.get("skills", []):
            out.append(f"<div class='skill'><b>{e(label)}:</b> {e(text)}</div>")
    return f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{''.join(out)}</body></html>"


def main(specs):
    import logging
    from playwright.sync_api import sync_playwright
    from pypdf import PdfReader
    from pdf2docx import Converter
    logging.disable(logging.WARNING)
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)  # throwaway Chrome, not the Workday one
        page = browser.new_page()
        for sp in specs:
            spec = json.loads(pathlib.Path(sp).read_text())
            name = spec["name"]
            PDF_DIR.mkdir(parents=True, exist_ok=True)
            DOCX_DIR.mkdir(parents=True, exist_ok=True)
            pdf_path = PDF_DIR / f"{name}.pdf"
            docx_path = DOCX_DIR / f"{name}.docx"
            tmp = pdf_path.parent / f".{name}.html"
            tmp.write_text(to_html(spec))
            page.goto(tmp.as_uri())
            page.evaluate("document.fonts.ready.then(() => true)")
            page.pdf(path=str(pdf_path), prefer_css_page_size=True, print_background=True)
            tmp.unlink()
            pages = len(PdfReader(str(pdf_path)).pages)
            cv = Converter(str(pdf_path))  # storage copy only; never opened in Word
            cv.convert(str(docx_path))
            cv.close()
            print(f"{name}: {pages} page(s)" + ("" if pages == 1 else "  <-- OVER ONE PAGE, trim"))
        browser.close()


if __name__ == "__main__":
    main(sys.argv[1:])
