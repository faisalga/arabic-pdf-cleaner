"""PDF utility functions.

Uses pypdf and pikepdf — no PyMuPDF (AGPL) anywhere.
"""

from __future__ import annotations

from pathlib import Path

from pypdf import PdfReader


def get_pdf_info(pdf_path: Path) -> dict:
    """Extract basic info from a PDF file.

    Args:
        pdf_path: Path to the PDF.

    Returns:
        Dict with page_count, metadata, is_encrypted, has_text_layer.
    """
    reader = PdfReader(str(pdf_path))

    # Check if any page has extractable text (indicates existing OCR / text PDF)
    has_text = False
    for page in reader.pages[:5]:  # Check first 5 pages
        text = page.extract_text() or ""
        if text.strip():
            has_text = True
            break

    metadata = reader.metadata
    info = {
        "page_count": len(reader.pages),
        "is_encrypted": reader.is_encrypted,
        "has_text_layer": has_text,
        "metadata": {
            "title": getattr(metadata, "title", None),
            "author": getattr(metadata, "author", None),
            "creator": getattr(metadata, "creator", None),
            "producer": getattr(metadata, "producer", None),
        }
        if metadata
        else {},
    }

    # Get page dimensions from first page
    if reader.pages:
        first_page = reader.pages[0]
        box = first_page.mediabox
        info["page_width_pt"] = float(box.width)
        info["page_height_pt"] = float(box.height)

    return info


def get_page_count(pdf_path: Path) -> int:
    """Get page count without reading the full PDF.

    Args:
        pdf_path: Path to the PDF.

    Returns:
        Number of pages.
    """
    reader = PdfReader(str(pdf_path))
    return len(reader.pages)
