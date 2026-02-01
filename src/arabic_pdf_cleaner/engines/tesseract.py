"""Tesseract OCR engine wrapper.

Uses pytesseract to interface with Tesseract 5.x.
Tesseract must be installed separately:
    macOS:  brew install tesseract tesseract-lang
    Linux:  apt install tesseract-ocr tesseract-ocr-ara
    Windows: https://github.com/UB-Mannheim/tesseract/wiki
"""

from __future__ import annotations

import shutil

import cv2
import numpy as np
import pytesseract

from arabic_pdf_cleaner.engines.base import OCREngineBase, OCRResult


class TesseractEngine(OCREngineBase):
    """OCR engine using Tesseract 5.x via pytesseract.

    Uses the LSTM engine (--oem 1) for best Arabic recognition.
    Page segmentation mode 6 (assume uniform block of text) works
    well for book pages after deskewing.
    """

    def __init__(
        self,
        language: str = "ara",
        oem: int = 1,
        psm: int = 6,
    ) -> None:
        """Initialize Tesseract engine.

        Args:
            language: Tesseract language code. Use 'ara' for Arabic,
                'ara+eng' for bilingual.
            oem: OCR Engine Mode.
                0 = Legacy only, 1 = LSTM only (best), 2 = Legacy + LSTM, 3 = Default
            psm: Page Segmentation Mode.
                6 = Assume uniform block of text (good for book pages).
                3 = Fully automatic (good default).
        """
        super().__init__(language=language)
        self.oem = oem
        self.psm = psm

    @property
    def name(self) -> str:
        return "Tesseract"

    def recognize(self, image: np.ndarray) -> OCRResult:
        """Run Tesseract OCR on a page image.

        Args:
            image: Page image as numpy array (BGR or grayscale).

        Returns:
            OCRResult with extracted Arabic text and confidence score.

        Raises:
            RuntimeError: If Tesseract is not installed or language pack is missing.
        """
        if not self.is_available():
            raise RuntimeError(
                "Tesseract is not installed or not found in PATH. "
                "Install it: brew install tesseract tesseract-lang (macOS) "
                "or apt install tesseract-ocr tesseract-ocr-ara (Linux)"
            )

        # Convert to grayscale if needed (Tesseract works best with grayscale)
        if image.ndim == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image

        config = f"--oem {self.oem} --psm {self.psm}"

        try:
            # Get text
            text = pytesseract.image_to_string(
                gray,
                lang=self.language,
                config=config,
            )

            # Get confidence data
            data = pytesseract.image_to_data(
                gray,
                lang=self.language,
                config=config,
                output_type=pytesseract.Output.DICT,
            )

            # Calculate average confidence (ignoring -1 = no confidence)
            confidences = [
                int(c) for c in data["conf"] if int(c) >= 0
            ]
            avg_confidence = (
                sum(confidences) / len(confidences) if confidences else 0.0
            )

        except pytesseract.TesseractError as exc:
            raise RuntimeError(
                f"Tesseract failed. Is the '{self.language}' language pack installed? "
                f"Error: {exc}"
            ) from exc

        return OCRResult(
            text=text.strip(),
            confidence=avg_confidence,
            language=self.language,
            details={"oem": self.oem, "psm": self.psm},
        )

    def is_available(self) -> bool:
        """Check if Tesseract binary is installed and in PATH."""
        return shutil.which("tesseract") is not None

    def supported_languages(self) -> list[str]:
        """Return languages available in the local Tesseract installation."""
        if not self.is_available():
            return []
        try:
            langs = pytesseract.get_languages()
            return [l for l in langs if l != "osd"]
        except Exception:
            return [self.language]
