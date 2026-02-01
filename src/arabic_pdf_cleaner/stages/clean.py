"""Stage 3: Clean — Binarize, denoise, and enhance page images.

Implements a document-optimized cleaning pipeline:
    1. CLAHE contrast enhancement
    2. Median denoising
    3. Sauvola binarization (best for degraded Arabic documents)

All operations preserve thin strokes and dots, which are critical for
Arabic script where many letters are distinguished only by dot placement.
"""

from __future__ import annotations

import cv2
import numpy as np
from skimage.filters import threshold_sauvola


def clean_image(
    image: np.ndarray,
    denoise_strength: int = 5,
    sauvola_window: int = 25,
    sauvola_k: float = 0.2,
    clahe_clip: float = 2.0,
    clahe_grid: int = 8,
) -> np.ndarray:
    """Run the full cleaning pipeline on a page image.

    Pipeline order: Grayscale → CLAHE → Denoise → Sauvola → Cleanup

    Args:
        image: Input image as BGR numpy array (H, W, 3) or grayscale (H, W).
        denoise_strength: Median filter kernel size (must be odd). Larger = more
            aggressive denoising but risks losing fine details like dots.
        sauvola_window: Window size for Sauvola binarization. Larger windows
            handle more uneven lighting but may lose local detail.
        sauvola_k: Sauvola sensitivity parameter. Lower = more sensitive to
            faint text (good for faded ink). Default 0.2 works well for
            degraded Arabic books.
        clahe_clip: CLAHE clip limit. Higher = more contrast enhancement.
        clahe_grid: CLAHE tile grid size.

    Returns:
        Cleaned binary image as BGR numpy array (H, W, 3) with values 0 or 255.
    """
    # Convert to grayscale
    if image.ndim == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image.copy()

    # Step 1: CLAHE — enhance local contrast before binarization
    enhanced = apply_clahe(gray, clip_limit=clahe_clip, grid_size=clahe_grid)

    # Step 2: Denoise — median filter removes salt-and-pepper noise
    denoised = apply_median_denoise(enhanced, kernel_size=denoise_strength)

    # Step 3: Sauvola binarization — best for degraded document images
    binary = apply_sauvola(denoised, window_size=sauvola_window, k=sauvola_k)

    # Convert back to 3-channel BGR for consistency in the pipeline
    result = cv2.cvtColor(binary, cv2.COLOR_GRAY2BGR)
    return result


def apply_clahe(
    gray: np.ndarray,
    clip_limit: float = 2.0,
    grid_size: int = 8,
) -> np.ndarray:
    """Apply Contrast Limited Adaptive Histogram Equalization (CLAHE).

    Enhances local contrast without amplifying noise. Applied before
    binarization for best results on degraded scans with uneven lighting.

    Args:
        gray: Grayscale image (H, W).
        clip_limit: Contrast limit for each tile.
        grid_size: Number of tiles in each dimension.

    Returns:
        Contrast-enhanced grayscale image.
    """
    clahe = cv2.createCLAHE(
        clipLimit=clip_limit,
        tileGridSize=(grid_size, grid_size),
    )
    return clahe.apply(gray)


def apply_median_denoise(
    gray: np.ndarray,
    kernel_size: int = 5,
) -> np.ndarray:
    """Apply median filtering to remove salt-and-pepper noise.

    Median filters are excellent for document images because they remove
    noise while preserving edges (unlike Gaussian blur which softens everything).

    Args:
        gray: Grayscale image (H, W).
        kernel_size: Filter kernel size (must be odd, ≥ 1).

    Returns:
        Denoised grayscale image.
    """
    # Ensure kernel size is odd and at least 1
    kernel_size = max(1, kernel_size)
    if kernel_size % 2 == 0:
        kernel_size += 1

    if kernel_size <= 1:
        return gray

    return cv2.medianBlur(gray, kernel_size)


def apply_sauvola(
    gray: np.ndarray,
    window_size: int = 25,
    k: float = 0.2,
) -> np.ndarray:
    """Apply Sauvola binarization (local adaptive thresholding).

    Sauvola is specifically designed for document images and handles:
    - Uneven lighting (yellowed pages, scanner shadows)
    - Variable ink density (faded text)
    - Background patterns (bleed-through, watermarks)

    It's superior to Otsu (global threshold) for degraded Arabic books
    because it computes a threshold per-pixel based on local mean and
    standard deviation.

    Args:
        gray: Grayscale image (H, W).
        window_size: Size of the local window (must be odd). Larger windows
            are more robust to lighting variation but slower.
        k: Sensitivity parameter (0 < k < 1). Lower values detect fainter text.

    Returns:
        Binary image (H, W) with values 0 (ink) and 255 (background).
    """
    # Ensure window size is odd
    if window_size % 2 == 0:
        window_size += 1

    # scikit-image Sauvola implementation
    threshold = threshold_sauvola(gray, window_size=window_size, k=k)
    binary = (gray > threshold).astype(np.uint8) * 255

    return binary
