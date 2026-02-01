"""Google Cloud Vision OCR engine (stub).

This engine requires:
    1. pip install arabic-pdf-cleaner[cloud]
    2. A Google Cloud project with the Vision API enabled
    3. Authentication via GOOGLE_APPLICATION_CREDENTIALS env var
       or application default credentials

Full implementation is planned for v1.1.
"""

from __future__ import annotations

import numpy as np

from arabic_pdf_cleaner.engines.base import OCREngineBase, OCRResult


class GoogleVisionEngine(OCREngineBase):
    """Google Cloud Vision API OCR engine.

    Not yet implemented. This is a placeholder for the v1.1 cloud
    OCR integration. Google Vision provides the highest Arabic OCR
    accuracy (90–97%) but requires a Google Cloud account and
    costs ~$1.50 per 1,000 pages.

    To use cloud OCR now, consider:
        1. Processing pages with the CLI (--engine tesseract)
        2. Manually running Google Vision on pages where Tesseract
           accuracy is insufficient
    """

    @property
    def name(self) -> str:
        return "Google Cloud Vision"

    def recognize(self, image: np.ndarray) -> OCRResult:
        """Not yet implemented.

        Raises:
            NotImplementedError: Always, until v1.1.
        """
        raise NotImplementedError(
            "Google Cloud Vision engine is not yet implemented (planned for v1.1).\n"
            "\n"
            "To use it when ready:\n"
            "  1. pip install arabic-pdf-cleaner[cloud]\n"
            "  2. Set up Google Cloud credentials\n"
            "  3. arabic-pdf-cleaner process input.pdf -o output.pdf --engine google-vision\n"
            "\n"
            "For now, use --engine tesseract (the default)."
        )

    def is_available(self) -> bool:
        """Check if google-cloud-vision is installed."""
        try:
            import google.cloud.vision  # noqa: F401

            return True
        except ImportError:
            return False
