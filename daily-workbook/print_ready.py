#!/usr/bin/env python3
"""
Make a "printer-ready" copy of a workbook PDF: every page rendered here, on
the PC, into one flat picture.

A printer has a small processor, and working out the fonts, shapes and
colours of a long workbook takes it minutes. A page that is already a picture
only has to be unpacked and printed. The file comes out bigger, but on a
USB stick that costs far less than the rendering it saves.

    python print_ready.py workbooks/workbook-004.pdf    # -> workbook-004-print.pdf
    python print_ready.py --dpi 200 workbooks/workbook-004.pdf

Needs PyMuPDF (pip install pymupdf).
"""

import argparse
import sys
from pathlib import Path

# 300 dpi is what most colour printers print at; more makes the file bigger
# without looking any sharper on paper.
DPI = 300
# Small text and thin grid lines still look crisp at 80; 90 adds about a
# third to the file size with no difference on paper.
JPEG_QUALITY = 80


def print_ready_path(pdf: Path) -> Path:
    return pdf.with_name(pdf.stem + "-print.pdf")


def make_print_ready(pdf: Path, dpi: int = DPI, quality: int = JPEG_QUALITY) -> Path:
    import pymupdf

    out = print_ready_path(pdf)
    tmp = out.with_suffix(".pdf.part")
    with pymupdf.open(pdf) as src, pymupdf.open() as dst:
        for page in src:
            picture = page.get_pixmap(dpi=dpi, alpha=False).tobytes("jpg", jpg_quality=quality)
            flat = dst.new_page(width=page.rect.width, height=page.rect.height)
            flat.insert_image(flat.rect, stream=picture)
        dst.save(tmp, garbage=3, deflate=True)
    tmp.replace(out)  # only a finished file ever has the -print name
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf", nargs="+", type=Path)
    ap.add_argument("--dpi", type=int, default=DPI)
    args = ap.parse_args()
    for pdf in args.pdf:
        out = make_print_ready(pdf, args.dpi)
        print(f"✓ {out} ({out.stat().st_size / 1e6:.1f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
