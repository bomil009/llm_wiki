#!/usr/bin/env python3
"""Extract plain text from a raw/ attachment (PDF or PPTX).

Usage:
    uv run python tools/extract_attachment.py <path-to-pdf-or-pptx>

Prints extracted text to stdout, page/slide by page/slide, so the ingesting
model reads plain text instead of parsing a binary file itself.
"""
import sys
from pathlib import Path


def extract_pdf(path: Path) -> str:
    import pdfplumber

    parts = []
    with pdfplumber.open(path) as pdf:
        for i, page in enumerate(pdf.pages, start=1):
            text = page.extract_text() or ""
            parts.append(f"--- page {i} ---\n{text}")
    return "\n\n".join(parts)


def extract_pptx(path: Path) -> str:
    from pptx import Presentation

    prs = Presentation(path)
    parts = []
    for i, slide in enumerate(prs.slides, start=1):
        lines = []
        for shape in slide.shapes:
            if shape.has_text_frame:
                for para in shape.text_frame.paragraphs:
                    line = "".join(run.text for run in para.runs)
                    if line.strip():
                        lines.append(line)
        parts.append(f"--- slide {i} ---\n" + "\n".join(lines))
    return "\n\n".join(parts)


def main() -> None:
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)

    path = Path(sys.argv[1])
    if not path.exists():
        print(f"error: file not found: {path}", file=sys.stderr)
        sys.exit(1)

    suffix = path.suffix.lower()
    if suffix == ".pdf":
        text = extract_pdf(path)
    elif suffix == ".pptx":
        text = extract_pptx(path)
    else:
        print(f"error: unsupported file type: {suffix} (only .pdf, .pptx)", file=sys.stderr)
        sys.exit(1)

    print(text)


if __name__ == "__main__":
    main()
