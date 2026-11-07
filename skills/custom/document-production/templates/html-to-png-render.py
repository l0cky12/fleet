#!/usr/bin/env python3
"""
HTML → PNG renderer for headless environments (xhtml2pdf + pypdfium2).

Usage: python3 html-to-png-render.py input.html output.png [width_px height_px]

Dependencies: pip install xhtml2pdf pypdfium2 Pillow

Known limitations:
  - Unicode/emoji glyphs may render as blank boxes (xhtml2pdf font handling)
  - CSS border-collapse is silently ignored
  - Content exceeding @page height overflows to page 2 (page 1 only is rendered)

This file is a template. Copy to your project and adapt.
"""
import sys, os
from io import BytesIO
from xhtml2pdf import pisa
import pypdfium2 as pdfium
from PIL import Image

def render(html_path, png_path, page_w=840, page_h=1750):
    """Convert HTML file to PNG image. Returns (width, height)."""
    with open(html_path) as f:
        src = f.read()

    # Force xhtml2pdf to one page at the given size, no margins
    css = f"@page {{ size: {page_w}px {page_h}px; margin: 0; }}"
    pdf_buf = BytesIO()
    pisa.CreatePDF(src + f"<style>{css}</style>", dest=pdf_buf, encoding="utf-8")
    pdf_buf.seek(0)

    doc = pdfium.PdfDocument(pdf_buf)
    assert len(doc) >= 1, "PDF has no pages — check HTML"
    if len(doc) > 1:
        print(f"warning: {len(doc)} pages (page_h may be too small)", file=sys.stderr)

    page = doc[0]
    size = page.get_size()
    bitmap = page.render(scale=2)
    pil = bitmap.to_pil()

    # Trim transparent/white rows at bottom
    pil = pil.crop((0, 0, pil.width, int(round(size[1] * 2))))
    pil.save(png_path)
    print(f"{png_path}: {pil.size}")
    return pil.size


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python3 html-to-png-render.py input.html output.png [width_px height_px]", file=sys.stderr)
        sys.exit(1)
    html_path = sys.argv[1]
    png_path = sys.argv[2]
    w = int(sys.argv[3]) if len(sys.argv) > 3 else 840
    h = int(sys.argv[4]) if len(sys.argv) > 4 else 1750
    render(html_path, png_path, w, h)
