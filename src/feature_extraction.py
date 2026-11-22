from pathlib import Path

import numpy as np
from PIL import Image
from skimage.color import rgb2gray
from skimage.feature import graycomatrix, graycoprops


FEATURE_COLUMNS = [
    "R_mean", "R_std",
    "G_mean", "G_std",
    "B_mean", "B_std",
    "H_sin", "H_cos",
    "S_mean", "S_std",
    "V_mean", "V_std",
    "contrast", "homogeneity",
    "energy", "correlation",
]


def _extract_rgb_features(image):
    rgb = np.asarray(image.convert("RGB"), dtype=np.float64)

    features = []
    for channel in range(3):
        features.extend([
            float(np.mean(rgb[:, :, channel])),
            float(np.std(rgb[:, :, channel])),
        ])

    return features


def _extract_hsv_features(image):
    hsv = np.asarray(image.convert("HSV"), dtype=np.float64)

    hue = hsv[:, :, 0] * (2 * np.pi / 256)

    features = [
        float(np.mean(np.sin(hue))),
        float(np.mean(np.cos(hue))),
    ]

    for channel in (1, 2):
        features.extend([
            float(np.mean(hsv[:, :, channel])),
            float(np.std(hsv[:, :, channel])),
        ])

    return features


def _extract_texture_features(image):
    resized = image.convert("RGB").resize(
        (128, 128),
        Image.Resampling.LANCZOS
    )

    rgb = np.asarray(resized, dtype=np.float64) / 255.0
    gray = rgb2gray(rgb)

    gray_uint8 = (gray * 255).astype(np.uint8)
    quantized = (gray_uint8 // 16).astype(np.uint8)

    glcm = graycomatrix(
        quantized,
        distances=[1, 2],
        angles=[0, np.pi / 4, np.pi / 2, 3 * np.pi / 4],
        levels=16,
        symmetric=True,
        normed=True,
    )

    properties = ["contrast", "homogeneity", "energy", "correlation"]

    return [
        float(np.mean(graycoprops(glcm, prop)))
        for prop in properties
    ]


def extract_features(image_input):
    """
    Extract the 16 features used by the AgriScan SVM model.

    Accepts a PIL Image or an image file path.
    Returns a NumPy array with shape (1, 16).
    """

    if isinstance(image_input, (str, Path)):
        with Image.open(image_input) as image:
            image = image.copy()
    elif isinstance(image_input, Image.Image):
        image = image_input.copy()
    else:
        raise TypeError("Input must be a PIL image or image file path.")

    image = image.convert("RGB")

    features = (
        _extract_rgb_features(image)
        + _extract_hsv_features(image)
        + _extract_texture_features(image)
    )

    result = np.asarray(features, dtype=np.float64)

    if result.shape != (16,):
        raise ValueError(
            f"Expected 16 features, but extracted {result.size}."
        )

    if not np.all(np.isfinite(result)):
        raise ValueError("Feature extraction produced invalid values.")

    return result.reshape(1, -1)