"""Image utility functions for the Arabic PDF Cleaner pipeline."""

from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np
from PIL import Image


def load_image(path: Path) -> np.ndarray:
    """Load an image file as a BGR numpy array.

    Args:
        path: Path to an image file (PNG, JPEG, TIFF, etc.).

    Returns:
        Image as numpy array in BGR format (H, W, 3).

    Raises:
        FileNotFoundError: If the file doesn't exist.
        ValueError: If the file can't be decoded as an image.
    """
    if not path.exists():
        raise FileNotFoundError(f"Image not found: {path}")

    img = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError(f"Could not decode image: {path}")
    return img


def save_image(image: np.ndarray, path: Path, quality: int = 95) -> Path:
    """Save a numpy array as an image file.

    Args:
        image: Image as numpy array (BGR for color, grayscale for single-channel).
        path: Output file path. Format is inferred from extension.
        quality: JPEG quality (1–100). Ignored for PNG.

    Returns:
        Path to the saved file.
    """
    path.parent.mkdir(parents=True, exist_ok=True)

    params = []
    if path.suffix.lower() in (".jpg", ".jpeg"):
        params = [cv2.IMWRITE_JPEG_QUALITY, quality]
    elif path.suffix.lower() == ".png":
        params = [cv2.IMWRITE_PNG_COMPRESSION, 6]

    cv2.imwrite(str(path), image, params)
    return path


def to_grayscale(image: np.ndarray) -> np.ndarray:
    """Convert an image to grayscale if it isn't already.

    Args:
        image: Input image (BGR or grayscale).

    Returns:
        Grayscale image (H, W).
    """
    if image.ndim == 3:
        return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    return image


def to_pil(image: np.ndarray) -> Image.Image:
    """Convert a BGR numpy array to a PIL Image (RGB).

    Args:
        image: BGR numpy array (H, W, 3) or grayscale (H, W).

    Returns:
        PIL Image in RGB mode.
    """
    if image.ndim == 3:
        rgb = image[:, :, ::-1]
        return Image.fromarray(rgb)
    return Image.fromarray(image)


def from_pil(pil_image: Image.Image) -> np.ndarray:
    """Convert a PIL Image to a BGR numpy array.

    Args:
        pil_image: PIL Image (any mode).

    Returns:
        BGR numpy array (H, W, 3).
    """
    arr = np.array(pil_image.convert("RGB"))
    return arr[:, :, ::-1].copy()


def resize_image(
    image: np.ndarray,
    max_width: int | None = None,
    max_height: int | None = None,
) -> np.ndarray:
    """Resize an image to fit within max dimensions while preserving aspect ratio.

    Args:
        image: Input image.
        max_width: Maximum width in pixels (None = no limit).
        max_height: Maximum height in pixels (None = no limit).

    Returns:
        Resized image (or original if already within bounds).
    """
    h, w = image.shape[:2]
    scale = 1.0

    if max_width and w > max_width:
        scale = min(scale, max_width / w)
    if max_height and h > max_height:
        scale = min(scale, max_height / h)

    if scale >= 1.0:
        return image

    new_w = int(w * scale)
    new_h = int(h * scale)
    return cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_AREA)
