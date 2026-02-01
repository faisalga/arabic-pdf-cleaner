"""Abstract base class for OCR engines."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

import numpy as np


@dataclass
class OCRResult:
    """Result of running OCR on a single page image.

    Attributes:
        text: Extracted text content.
        confidence: Overall confidence score (0.0–100.0).
        language: Detected or specified language code.
        details: Optional dict with engine-specific metadata
            (e.g., per-word confidences, bounding boxes).
    """

    text: str
    confidence: float = 0.0
    language: str = ""
    details: dict | None = None


class OCREngineBase(ABC):
    """Abstract base class that all OCR engines must implement.

    Subclasses must implement:
        - recognize(image) → OCRResult
        - name (property) → str

    Optional overrides:
        - is_available() → bool  (check if the engine is installed/configured)
        - supported_languages() → list[str]
    """

    def __init__(self, language: str = "ara") -> None:
        self.language = language

    @property
    @abstractmethod
    def name(self) -> str:
        """Human-readable name of this OCR engine."""
        ...

    @abstractmethod
    def recognize(self, image: np.ndarray) -> OCRResult:
        """Run OCR on a single page image.

        Args:
            image: Page image as numpy array. Can be BGR (H,W,3) or
                grayscale (H,W). The engine should handle conversion.

        Returns:
            OCRResult with extracted text and confidence.
        """
        ...

    def is_available(self) -> bool:
        """Check whether this engine is installed and configured.

        Returns True by default. Override in subclasses that have
        external dependencies (system binaries, API keys, etc.).
        """
        return True

    def supported_languages(self) -> list[str]:
        """Return list of language codes this engine supports.

        Returns a generic list by default. Override for engine-specific lists.
        """
        return [self.language]
