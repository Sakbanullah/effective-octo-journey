"""Build the Phase 0 curriculum PDFs.

    python 00-engineering-foundations/curriculum/build_all.py            # topic PDFs only
    python 00-engineering-foundations/curriculum/build_all.py --answers  # also the answer key
    python 00-engineering-foundations/curriculum/build_all.py topic-04-linux-command-line.md

Reuses ../study-packets/build_pdf.py; no new dependency. PDFs go to curriculum/pdf/ (ignored by git).
The reader-facing PDFs never include the answer key unless --answers is passed.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "study-packets"))
import build_pdf  # noqa: E402  (local module, path added above)

OUT = HERE / "pdf"


def build(src: Path) -> None:
    out = OUT / src.with_suffix(".pdf").name
    html = build_pdf.md_to_html(src).replace("•", "·")
    # Link targets in the PDF are local .md files; the PDF build leaves them as text.
    import subprocess
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "page.html"
        page.write_text(html, encoding="utf-8")
        subprocess.run(
            [build_pdf.find_chrome(), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
             f"--print-to-pdf={out}", page.as_uri()],
            check=True, capture_output=True, timeout=120,
        )
    print(f"{out.relative_to(HERE.parent.parent)}  ({out.stat().st_size // 1024} KiB)")


def main(argv: list[str]) -> None:
    OUT.mkdir(exist_ok=True)
    if len(argv) > 1 and not argv[1].startswith("--"):
        for f in argv[1:]:
            build((HERE / f).resolve())
        return
    for src in sorted(HERE.glob("topic-*.md")):
        build(src)
    if "--answers" in argv:
        build(HERE / "phase-0-answers.md")
    else:
        print("answer key not built (pass --answers to include it)")


if __name__ == "__main__":
    main(sys.argv)
