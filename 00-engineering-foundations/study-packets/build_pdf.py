"""Markdown -> printable HTML -> PDF via headless Chrome. No dependencies beyond `markdown`.

    python 00-engineering-foundations/study-packets/build_pdf.py <file.md> [more.md ...]

Writes a .pdf next to each .md. Chrome path can be overridden with CHROME=...
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import markdown

CHROME_CANDIDATES = [
    os.environ.get("CHROME"),
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "/usr/bin/google-chrome", "/usr/bin/chromium",
]

CSS = """
@page { size: A4; margin: 18mm 16mm; }
body { font: 10.5pt/1.5 Georgia, "Times New Roman", serif; color: #1a1a1a; }
h1 { font-size: 20pt; border-bottom: 2px solid #1a1a1a; padding-bottom: 6px; margin-top: 28px; }
h1:first-of-type { margin-top: 0; }
h2 { font-size: 14pt; margin-top: 26px; page-break-after: avoid; }
h3 { font-size: 11.5pt; margin-top: 18px; page-break-after: avoid; }
p, li { orphans: 3; widows: 3; }
code, pre { font-family: Consolas, "DejaVu Sans Mono", monospace; font-size: 9pt; }
code { background: #f1f1f1; padding: 1px 3px; border-radius: 2px; }
pre { background: #f6f6f6; border-left: 3px solid #999; padding: 8px 10px;
      page-break-inside: avoid; white-space: pre-wrap; word-break: break-word; }
table { border-collapse: collapse; width: 100%; margin: 10px 0; page-break-inside: avoid; }
th, td { border: 1px solid #bbb; padding: 4px 7px; text-align: left; vertical-align: top; }
th { background: #eee; }
blockquote { border-left: 3px solid #ccc; margin: 0; padding-left: 12px; color: #555; }
hr { border: none; border-top: 1px solid #ccc; margin: 20px 0; }
.slot { background: #fbfbf0; border: 1px dashed #999; padding: 8px 10px; page-break-inside: avoid; }
h1 { page-break-before: always; }
h1:first-of-type { page-break-before: avoid; }
"""


def find_chrome():
    for c in CHROME_CANDIDATES:
        if c and Path(c).exists():
            return c
    shutil.which("chrome") or shutil.which("google-chrome") or shutil.which("msedge")
    sys.exit("Chrome/Edge not found; set CHROME=<path to chrome.exe>")


def md_to_html(src):
    text = Path(src).read_text(encoding="utf-8")
    # `bash label` blocks are deliberately broken shell: label the output, do not colour it as runnable.
    text = text.replace("```bash", "```bash label-shell")
    body = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"])
    # Exercise blocks: lines starting with `> **Paste as evidence**` become a styled slot.
    body = re.sub(r"<blockquote>\s*<p>(?=<strong>Paste as evidence</strong>)",
                  '<blockquote class="slot">\n<p>', body)
    title = re.search(r"^# (.+)$", text, re.M)
    title = title.group(1) if title else Path(src).stem
    return (f'<!doctype html><html><head><meta charset="utf-8"><title>{title}</title>'
            f"<style>{CSS}</style></head><body>{body}</body></html>")


def build(src):
    src = Path(src).resolve()
    out = src.with_suffix(".pdf")
    html = md_to_html(src).replace("•", "·")
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "page.html"
        page.write_text(html, encoding="utf-8")
        subprocess.run([find_chrome(), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={out}", page.as_uri()],
                       check=True, capture_output=True, timeout=120)
    print(f"{out}  ({out.stat().st_size // 1024} KiB)")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for f in sys.argv[1:]:
        build(f)
