"""Tests for OCR engines."""

import numpy as np
import pytest

from arabic_pdf_cleaner.engines.base import OCREngineBase, OCRResult
from arabic_pdf_cleaner.engines.tesseract import TesseractEngine
from arabic_pdf_cleaner.engines.google_vision import GoogleVisionEngine


class TestOCRResult:
    """Tests for the OCRResult dataclass."""

    def test_default_values(self):
        result = OCRResult(text="hello")
        assert result.text == "hello"
        assert result.confidence == 0.0
        assert result.language == ""
        assert result.details is None

    def test_full_values(self):
        result = OCRResult(
            text="بسم الله",
            confidence=85.5,
            language="ara",
            details={"engine": "tesseract"},
        )
        assert result.text == "بسم الله"
        assert result.confidence == 85.5


class TestTesseractEngine:
    """Tests for the Tesseract engine wrapper."""

    def test_name(self):
        engine = TesseractEngine()
        assert engine.name == "Tesseract"

    def test_default_language(self):
        engine = TesseractEngine()
        assert engine.language == "ara"

    def test_custom_language(self):
        engine = TesseractEngine(language="eng")
        assert engine.language == "eng"

    def test_is_available_returns_bool(self):
        engine = TesseractEngine()
        assert isinstance(engine.is_available(), bool)

    @pytest.mark.skipif(
        not TesseractEngine().is_available(),
        reason="Tesseract not installed",
    )
    def test_recognize_returns_result(self):
        """Smoke test: run Tesseract on a simple image."""
        engine = TesseractEngine(language="eng")  # Use English for test simplicity
        # Create a white image with no text — should return empty-ish result
        img = np.ones((100, 300, 3), dtype=np.uint8) * 255
        result = engine.recognize(img)
        assert isinstance(result, OCRResult)
        assert isinstance(result.text, str)


class TestGoogleVisionEngine:
    """Tests for the Google Vision engine stub."""

    def test_name(self):
        engine = GoogleVisionEngine()
        assert engine.name == "Google Cloud Vision"

    def test_recognize_raises_not_implemented(self):
        engine = GoogleVisionEngine()
        img = np.ones((100, 100, 3), dtype=np.uint8) * 255
        with pytest.raises(NotImplementedError, match="not yet implemented"):
            engine.recognize(img)
