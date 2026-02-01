"""Stage 1: Ingest — Extract page images from a PDF.

Uses pdf2image (Poppler) for rendering. Does NOT use PyMuPDF (AGPL).
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from pdf2image import convert_from_path
from PIL import Image


def ingest_pdf(pdf_path: Path, dpi: int = 300) -> list[np.ndarray]:
    """Convert a PDF into a list of page images as numpy arrays.

    Args:
        pdf_path: Path to the input PDF file.
        dpi: Resolution for rendering (300 is the OCR sweet spot).

    Returns:
        List of numpy arrays (H, W, C) in BGR format for OpenCV compatibility.
        Single-channel grayscale pages are converted to 3-channel BGR.

    Raises:
        FileNotFoundError: If the PDF file doesn't exist.
        RuntimeError: If pdf2image / Poppler fails to convert.
    """
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    try:
        pil_images: list[Image.Image] = convert_from_path(
            str(pdf_path),
            dpi=dpi,
            fmt="png",
        )
    except Exception as exc:
        raise RuntimeError(
            f"Failed to convert PDF to images. Is Poppler installed? "
            f"(brew install poppler / apt install poppler-utils): {exc}"
        ) from exc

    pages: list[np.ndarray] = []
    for img in pil_images:
        arr = np.array(img)

        # Ensure 3-channel BGR for OpenCV
        if arr.ndim == 2:
            # Grayscale → BGR
            arr = np.stack([arr, arr, arr], axis=-1)
        elif arr.shape[2] == 4:
            # RGBA → BGR (drop alpha)
            arr = arr[:, :, :3]

        # PIL gives RGB; OpenCV expects BGR
        arr = arr[:, :, ::-1].copy()
        pages.append(arr)

    return pages


def get_page_count(pdf_path: Path) -> int:
    """Get the number of pages in a PDF without fully rendering it.

    Args:
        pdf_path: Path to the PDF file.

    Returns:
        Number of pages.
    """
    from pypdf import PdfReader

    reader = PdfReader(str(pdf_path))
    return len(reader.pages)
