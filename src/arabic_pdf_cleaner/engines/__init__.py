"""OCR engine registry and factory."""

from __future__ import annotations

from arabic_pdf_cleaner.config import OCREngine
from arabic_pdf_cleaner.engines.base import OCREngineBase


def get_engine(engine_type: OCREngine, language: str = "ara") -> OCREngineBase:
    """Create and return the appropriate OCR engine instance.

    Args:
        engine_type: Which engine backend to use.
        language: Language code for OCR (default: Arabic).

    Returns:
        An initialized OCR engine ready for recognition.

    Raises:
        ValueError: If the engine type is not recognized.
        ImportError: If required dependencies for the engine are missing.
    """
    if engine_type == OCREngine.TESSERACT:
        from arabic_pdf_cleaner.engines.tesseract import TesseractEngine

        return TesseractEngine(language=language)

    elif engine_type == OCREngine.GOOGLE_VISION:
        from arabic_pdf_cleaner.engines.google_vision import GoogleVisionEngine

        return GoogleVisionEngine(language=language)

    else:
        raise ValueError(f"Unknown OCR engine: {engine_type}")
