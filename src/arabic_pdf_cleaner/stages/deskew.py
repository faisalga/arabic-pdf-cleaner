"""Stage 2: Deskew — Detect and correct page tilt.

Uses the `deskew` library for angle detection (projection profile method)
and OpenCV for rotation via affine transform.
"""

from __future__ import annotations

import cv2
import numpy as np
from deskew import determine_skew


def deskew_image(
    image: np.ndarray,
    skip_threshold: float = 0.5,
    max_angle: float = 15.0,
) -> tuple[np.ndarray, float]:
    """Detect skew angle and rotate the image to correct it.

    Args:
        image: Input image as BGR numpy array (H, W, 3).
        skip_threshold: Minimum absolute angle (degrees) to bother correcting.
            Below this, the image is returned unchanged.
        max_angle: Maximum plausible skew angle. Larger detected angles are
            likely errors (e.g., marginal notes confusing detection) and are skipped.

    Returns:
        Tuple of (corrected_image, detected_angle_degrees).
        If correction was skipped, the original image is returned with the
        detected angle (which may be 0.0 if detection failed).
    """
    # Convert to grayscale for skew detection
    if image.ndim == 3:
        grayscale = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        grayscale = image

    # Detect skew angle
    angle = determine_skew(grayscale)

    # determine_skew can return None on failure
    if angle is None:
        return image, 0.0

    angle = float(angle)

    # Skip if angle is negligible or implausibly large
    if abs(angle) < skip_threshold or abs(angle) > max_angle:
        return image, angle

    # Rotate the image
    rotated = _rotate_image(image, angle)
    return rotated, angle


def _rotate_image(
    image: np.ndarray,
    angle: float,
    background_color: tuple[int, int, int] = (255, 255, 255),
) -> np.ndarray:
    """Rotate an image by the given angle (degrees) around its center.

    Uses OpenCV's warpAffine with a white background fill, which is
    appropriate for document images.

    Args:
        image: Input image (H, W, C) or (H, W).
        angle: Rotation angle in degrees (positive = counter-clockwise).
        background_color: BGR color for the border fill.

    Returns:
        Rotated image with same dimensions.
    """
    h, w = image.shape[:2]
    center = (w // 2, h // 2)

    rotation_matrix = cv2.getRotationMatrix2D(center, angle, 1.0)

    if image.ndim == 2:
        border_value = background_color[0]
    else:
        border_value = background_color

    rotated = cv2.warpAffine(
        image,
        rotation_matrix,
        (w, h),
        flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=border_value,
    )

    return rotated
