"""Tests for the pipeline orchestrator and config."""

import pytest

from arabic_pdf_cleaner.config import (
    OutputFormat,
    ProcessingConfig,
    QualityPreset,
    OCREngine,
    parse_page_range,
)
from arabic_pdf_cleaner.pipeline import PageResult, ProcessingResult


class TestParsePageRange:
    """Tests for page range parsing."""

    def test_single_page(self):
        assert parse_page_range("5", 10) == [4]  # 0-indexed

    def test_range(self):
        assert parse_page_range("1-3", 10) == [0, 1, 2]

    def test_multiple_ranges(self):
        result = parse_page_range("1-3,7,9-10", 10)
        assert result == [0, 1, 2, 6, 8, 9]

    def test_deduplication(self):
        result = parse_page_range("1-5,3-7", 10)
        assert result == [0, 1, 2, 3, 4, 5, 6]

    def test_out_of_bounds_raises(self):
        with pytest.raises(ValueError, match="Invalid page"):
            parse_page_range("0", 10)  # Page 0 doesn't exist

    def test_exceeds_total_raises(self):
        with pytest.raises(ValueError, match="Invalid page"):
            parse_page_range("11", 10)

    def test_inverted_range_raises(self):
        with pytest.raises(ValueError, match="Invalid page range"):
            parse_page_range("5-3", 10)


class TestProcessingConfig:
    """Tests for ProcessingConfig."""

    def test_defaults(self, tmp_path):
        config = ProcessingConfig(
            input_path=tmp_path / "in.pdf",
            output_path=tmp_path / "out.pdf",
        )
        assert config.quality == QualityPreset.BALANCED
        assert config.output_format == OutputFormat.PDF
        assert config.engine == OCREngine.TESSERACT
        assert config.language == "ara"
        assert config.verbose is False

    def test_effective_dpi_from_quality(self, tmp_path):
        config = ProcessingConfig(
            input_path=tmp_path / "in.pdf",
            output_path=tmp_path / "out.pdf",
            quality=QualityPreset.FAST,
        )
        assert config.effective_dpi == 200

    def test_dpi_override(self, tmp_path):
        config = ProcessingConfig(
            input_path=tmp_path / "in.pdf",
            output_path=tmp_path / "out.pdf",
            quality=QualityPreset.FAST,
            dpi=600,
        )
        assert config.effective_dpi == 600  # Override wins

    def test_quality_params(self, tmp_path):
        config = ProcessingConfig(
            input_path=tmp_path / "in.pdf",
            output_path=tmp_path / "out.pdf",
            quality=QualityPreset.BEST,
        )
        params = config.quality_params
        assert "dpi" in params
        assert "denoise_strength" in params
        assert "sauvola_window" in params


class TestProcessingResult:
    """Tests for result dataclasses."""

    def test_empty_result(self):
        result = ProcessingResult()
        assert result.pages_processed == 0
        assert result.page_results == []
        assert result.skipped_pages == []

    def test_page_result(self):
        page = PageResult(page_index=0, skew_angle=1.5, ocr_text="بسم الله")
        assert page.page_index == 0
        assert page.ocr_text == "بسم الله"
        assert page.error is None
