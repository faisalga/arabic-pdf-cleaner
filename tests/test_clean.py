"""Tests for the clean stage."""

import numpy as np
import pytest

from arabic_pdf_cleaner.stages.clean import (
    apply_clahe,
    apply_median_denoise,
    apply_sauvola,
    clean_image,
)


class TestCleanImage:
    """Tests for the full clean_image pipeline."""

    def test_returns_bgr(self):
        """Output should be a 3-channel BGR image."""
        img = np.random.randint(50, 200, (100, 100, 3), dtype=np.uint8)
        result = clean_image(img)
        assert result.ndim == 3
        assert result.shape[2] == 3

    def test_output_is_binary(self):
        """Output should only contain 0 and 255 values (binary)."""
        img = np.random.randint(50, 200, (100, 100, 3), dtype=np.uint8)
        result = clean_image(img)
        unique_values = np.unique(result)
        assert all(v in [0, 255] for v in unique_values)

    def test_preserves_dimensions(self):
        """Output should have same H,W as input."""
        img = np.random.randint(0, 255, (200, 300, 3), dtype=np.uint8)
        result = clean_image(img)
        assert result.shape[:2] == img.shape[:2]

    def test_grayscale_input(self):
        """Should accept grayscale input without error."""
        gray = np.random.randint(50, 200, (100, 100), dtype=np.uint8)
        result = clean_image(gray)
        assert result.ndim == 3  # Should convert to BGR output


class TestCLAHE:
    """Tests for CLAHE contrast enhancement."""

    def test_output_shape(self):
        gray = np.random.randint(50, 200, (100, 100), dtype=np.uint8)
        result = apply_clahe(gray)
        assert result.shape == gray.shape

    def test_improves_contrast(self):
        """CLAHE should increase the dynamic range of a low-contrast image."""
        # Create a low-contrast image (values clustered around 128)
        low_contrast = np.random.randint(100, 150, (100, 100), dtype=np.uint8)
        enhanced = apply_clahe(low_contrast, clip_limit=4.0)
        # Enhanced should have wider value range
        assert enhanced.std() >= low_contrast.std()


class TestMedianDenoise:
    """Tests for median denoising."""

    def test_output_shape(self):
        gray = np.random.randint(0, 255, (100, 100), dtype=np.uint8)
        result = apply_median_denoise(gray, kernel_size=5)
        assert result.shape == gray.shape

    def test_kernel_size_must_be_odd(self):
        """Even kernel sizes should be rounded up to odd."""
        gray = np.random.randint(0, 255, (100, 100), dtype=np.uint8)
        # Should not raise — function handles even kernel sizes internally
        result = apply_median_denoise(gray, kernel_size=4)
        assert result.shape == gray.shape

    def test_kernel_size_one_is_noop(self):
        """Kernel size 1 should return the image unchanged."""
        gray = np.random.randint(0, 255, (100, 100), dtype=np.uint8)
        result = apply_median_denoise(gray, kernel_size=1)
        np.testing.assert_array_equal(result, gray)


class TestSauvola:
    """Tests for Sauvola binarization."""

    def test_output_is_binary(self):
        gray = np.random.randint(50, 200, (100, 100), dtype=np.uint8)
        result = apply_sauvola(gray, window_size=25)
        unique = np.unique(result)
        assert all(v in [0, 255] for v in unique)

    def test_white_image_stays_white(self):
        """A pure white image should remain mostly white after Sauvola."""
        white = np.ones((100, 100), dtype=np.uint8) * 255
        result = apply_sauvola(white)
        # Most pixels should be 255 (white)
        assert np.mean(result) > 200
