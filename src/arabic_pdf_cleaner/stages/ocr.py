"""Stage 4: OCR — Run optical character recognition on cleaned images.

Provides a thin abstraction layer over OCR engines. The actual engine
implementations live in arabic_pdf_cleaner.engines.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from arabic_pdf_cleaner.engines.base import OCREngineBase, OCRResult


def run_ocr(engine: OCREngineBase, image: np.ndarray) -> OCRResult:
    """Run OCR on a single cleaned page image.

    Args:
        engine: An initialized OCR engine instance.
        image: Cleaned page image as numpy array (BGR or grayscale).

    Returns:
        OCRResult with extracted text and confidence score.
    """
    return engine.recognize(image)
