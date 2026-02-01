"""Configuration and settings for the Arabic PDF Cleaner pipeline."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Optional


class QualityPreset(str, Enum):
    """Processing quality presets that trade speed for accuracy."""

    FAST = "fast"
    BALANCED = "balanced"
    BEST = "best"


class OutputFormat(str, Enum):
    """Supported output formats."""

    PDF = "pdf"
    DOCX = "docx"
    EPUB = "epub"


class OCREngine(str, Enum):
    """Available OCR engine backends."""

    TESSERACT = "tesseract"
    GOOGLE_VISION = "google-vision"


# Quality preset → DPI and processing parameters
QUALITY_PARAMS: dict[QualityPreset, dict] = {
    QualityPreset.FAST: {
        "dpi": 200,
        "denoise_strength": 3,
        "sauvola_window": 15,
        "skip_deskew_threshold": 0.3,
    },
    QualityPreset.BALANCED: {
        "dpi": 300,
        "denoise_strength": 5,
        "sauvola_window": 25,
        "skip_deskew_threshold": 0.5,
    },
    QualityPreset.BEST: {
        "dpi": 400,
        "denoise_strength": 5,
        "sauvola_window": 35,
        "skip_deskew_threshold": 0.8,
    },
}


def parse_page_range(pages_str: str, total_pages: int) -> list[int]:
    """Parse a page range string like '1-5,10,15-20' into a list of 0-indexed page numbers.

    Args:
        pages_str: Comma-separated ranges (1-indexed, inclusive).
        total_pages: Total number of pages in the document.

    Returns:
        Sorted list of 0-indexed page numbers.

    Raises:
        ValueError: If the range string is malformed or out of bounds.
    """
    pages: set[int] = set()
    for part in pages_str.split(","):
        part = part.strip()
        if "-" in part:
            start_str, end_str = part.split("-", 1)
            start, end = int(start_str), int(end_str)
            if start < 1 or end > total_pages or start > end:
                raise ValueError(
                    f"Invalid page range '{part}': must be 1-{total_pages}"
                )
            pages.update(range(start - 1, end))  # Convert to 0-indexed
        else:
            page = int(part)
            if page < 1 or page > total_pages:
                raise ValueError(
                    f"Invalid page number {page}: must be 1-{total_pages}"
                )
            pages.add(page - 1)  # Convert to 0-indexed
    return sorted(pages)


@dataclass
class ProcessingConfig:
    """Full configuration for a processing run."""

    # I/O
    input_path: Path
    output_path: Path
    output_format: OutputFormat = OutputFormat.PDF

    # Processing
    quality: QualityPreset = QualityPreset.BALANCED
    dpi: Optional[int] = None  # If set, overrides quality preset DPI
    language: str = "ara"
    pages: Optional[str] = None  # Raw page range string, e.g. "1-5,10"

    # OCR
    engine: OCREngine = OCREngine.TESSERACT

    # Runtime
    verbose: bool = False

    # Derived (populated during processing)
    page_indices: list[int] = field(default_factory=list)

    @property
    def effective_dpi(self) -> int:
        """Return the DPI to use — explicit override or quality preset default."""
        if self.dpi is not None:
            return self.dpi
        return QUALITY_PARAMS[self.quality]["dpi"]

    @property
    def quality_params(self) -> dict:
        """Return the full parameter dict for the current quality preset."""
        return QUALITY_PARAMS[self.quality]
