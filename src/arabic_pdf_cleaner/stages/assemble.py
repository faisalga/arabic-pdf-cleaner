"""Stage 5: Assemble — Combine cleaned images and OCR text into output files.

Supports PDF (via pikepdf), DOCX (via python-docx), and EPUB (planned).
Does NOT use PyMuPDF (AGPL). Uses only permissive-licensed libraries.
"""

from __future__ import annotations

import io
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

from arabic_pdf_cleaner.config import OutputFormat


def assemble(
    images: list[np.ndarray],
    texts: list[str],
    output_path: Path,
    output_format: OutputFormat = OutputFormat.PDF,
) -> Path:
    """Assemble cleaned images and OCR text into the final output file.

    Args:
        images: List of cleaned page images as numpy arrays (BGR).
        texts: List of OCR text strings, one per page (parallel to images).
        output_path: Path to write the output file.
        output_format: Output format (PDF, DOCX, or EPUB).

    Returns:
        Path to the written output file.

    Raises:
        NotImplementedError: If EPUB format is requested (planned for v1.5).
    """
    if output_format == OutputFormat.PDF:
        return _assemble_pdf(images, texts, output_path)
    elif output_format == OutputFormat.DOCX:
        return _assemble_docx(images, texts, output_path)
    elif output_format == OutputFormat.EPUB:
        raise NotImplementedError(
            "EPUB output is planned for v1.5. "
            "Use --output-format pdf or --output-format docx for now."
        )
    else:
        raise ValueError(f"Unsupported output format: {output_format}")


def _assemble_pdf(
    images: list[np.ndarray],
    texts: list[str],
    output_path: Path,
) -> Path:
    """Assemble a PDF from cleaned page images.

    Creates a PDF where each page is the cleaned image. OCR text is stored
    as document metadata for now — a proper invisible text layer (PDF overlay)
    is planned for v1.1.

    Uses pikepdf for PDF creation (MPL-2.0 license).
    """
    import pikepdf

    # Convert numpy arrays → PIL Images → PDF pages
    pil_images: list[Image.Image] = []
    for img in images:
        if img.ndim == 3:
            # BGR → RGB for PIL
            rgb = img[:, :, ::-1]
        else:
            rgb = img
        pil_images.append(Image.fromarray(rgb))

    if not pil_images:
        raise ValueError("No pages to assemble")

    # Create PDF by saving all pages via Pillow, then enrich with pikepdf
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Pillow can save multi-page PDFs directly
    first_page = pil_images[0]
    rest = pil_images[1:] if len(pil_images) > 1 else []

    first_page.save(
        str(output_path),
        "PDF",
        save_all=True,
        append_images=rest,
        resolution=300,
    )

    # Enrich with pikepdf: add metadata and OCR text
    with pikepdf.open(str(output_path), allow_overwriting_input=True) as pdf:
        # Set document metadata
        with pdf.open_metadata() as meta:
            meta["dc:creator"] = ["Arabic PDF Cleaner"]
            meta["dc:description"] = "Cleaned and OCR'd Arabic document"
            meta["pdf:Producer"] = "arabic-pdf-cleaner v0.1.0"

        # Store OCR text as page-level metadata (lightweight approach)
        # A proper invisible text layer overlay is planned for v1.1
        all_text = "\n\n---PAGE BREAK---\n\n".join(
            f"[Page {i + 1}]\n{text}" for i, text in enumerate(texts) if text.strip()
        )
        if all_text:
            pdf.root["/OCRText"] = pikepdf.String(all_text[:50000])  # Cap size

        pdf.save(str(output_path))

    return output_path


def _assemble_docx(
    images: list[np.ndarray],
    texts: list[str],
    output_path: Path,
) -> Path:
    """Assemble a DOCX document from cleaned images and OCR text.

    Each page becomes a section with the OCR text as the content and
    the cleaned image embedded inline.
    """
    from docx import Document
    from docx.shared import Inches

    doc = Document()

    # Set RTL default for Arabic
    # (python-docx has limited RTL support; this is a best-effort approach)

    for i, (img, text) in enumerate(zip(images, texts)):
        if i > 0:
            doc.add_page_break()

        # Add page heading
        doc.add_heading(f"Page {i + 1}", level=2)

        # Embed the page image
        pil_img = Image.fromarray(img[:, :, ::-1] if img.ndim == 3 else img)
        img_buffer = io.BytesIO()
        pil_img.save(img_buffer, format="PNG")
        img_buffer.seek(0)
        doc.add_picture(img_buffer, width=Inches(6.0))

        # Add OCR text
        if text.strip():
            doc.add_heading("OCR Text", level=3)
            for paragraph in text.split("\n"):
                if paragraph.strip():
                    doc.add_paragraph(paragraph.strip())

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path))

    return output_path
