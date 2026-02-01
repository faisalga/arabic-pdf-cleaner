"""Tests for the deskew stage."""

import numpy as np
import pytest

from arabic_pdf_cleaner.stages.deskew import deskew_image, _rotate_image


class TestDeskewImage:
    """Tests for deskew_image()."""

    def test_returns_tuple(self):
        """deskew_image should return (image, angle) tuple."""
        img = np.ones((100, 100, 3), dtype=np.uint8) * 255
        result = deskew_image(img)
        assert isinstance(result, tuple)
        assert len(result) == 2

    def test_preserves_shape(self):
        """Output image should have same shape as input."""
        img = np.ones((200, 300, 3), dtype=np.uint8) * 255
        result_img, _ = deskew_image(img)
        assert result_img.shape == img.shape

    def test_blank_image_no_rotation(self):
        """A blank white image should have ~0 skew angle."""
        img = np.ones((200, 300, 3), dtype=np.uint8) * 255
        _, angle = deskew_image(img)
        # For a blank image, angle detection may return 0 or a small value
        assert abs(angle) < 5.0

    def test_skip_threshold(self):
        """Small angles below threshold should be skipped (image unchanged)."""
        img = np.ones((200, 300, 3), dtype=np.uint8) * 255
        result_img, _ = deskew_image(img, skip_threshold=10.0)
        np.testing.assert_array_equal(result_img, img)

    def test_grayscale_input(self):
        """Should handle grayscale (2D) input images."""
        img = np.ones((200, 300), dtype=np.uint8) * 255
        result_img, angle = deskew_image(img)
        assert result_img.shape == img.shape


class TestRotateImage:
    """Tests for the internal _rotate_image helper."""

    def test_zero_rotation(self):
        """0-degree rotation should return ~identical image."""
        img = np.ones((100, 100, 3), dtype=np.uint8) * 128
        rotated = _rotate_image(img, 0.0)
        np.testing.assert_array_equal(rotated, img)

    def test_preserves_shape(self):
        """Rotation should preserve image dimensions."""
        img = np.random.randint(0, 255, (200, 300, 3), dtype=np.uint8)
        rotated = _rotate_image(img, 5.0)
        assert rotated.shape == img.shape

    def test_white_background(self):
        """Rotated image corners should be filled with white."""
        img = np.zeros((100, 100, 3), dtype=np.uint8)  # Black image
        rotated = _rotate_image(img, 45.0, background_color=(255, 255, 255))
        # Corners should now be white from the rotation fill
        assert rotated[0, 0, 0] == 255
