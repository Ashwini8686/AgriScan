
from io import BytesIO

import numpy as np
import pandas as pd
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
    "contrast", "homogeneity", "energy", "correlation"
]


def _extract_rgb_stats(image):
    """Extract RGB channel means and standard deviations."""
    pixels = np.array(image.convert("RGB"), dtype=np.float32)

    features = {}

    for i, channel in enumerate(["R", "G", "B"]):
        features[f"{channel}_mean"] = float(pixels[:, :, i].mean())
        features[f"{channel}_std"] = float(pixels[:, :, i].std())

    return features


def _extract_hsv_stats(image):
    """Extract circular hue and saturation/value statistics."""
    hsv = np.array(image.convert("HSV"), dtype=np.float32)

    hue = hsv[:, :, 0] * (2 * np.pi / 256)

    return {
        "H_sin": float(np.sin(hue).mean()),
        "H_cos": float(np.cos(hue).mean()),
        "S_mean": float(hsv[:, :, 1].mean()),
        "S_std": float(hsv[:, :, 1].std()),
        "V_mean": float(hsv[:, :, 2].mean()),
        "V_std": float(hsv[:, :, 2].std())
    }


def _extract_texture_features(image):
    """Extract GLCM texture features using the notebook's settings."""
    resized = image.convert("RGB").resize((128, 128))
    image_array = np.array(resized)

    gray = rgb2gray(image_array)
    gray_uint8 = (gray * 255).astype(np.uint8)
    gray_levels = (gray_uint8 // 16).astype(np.uint8)

    glcm = graycomatrix(
        gray_levels,
        distances=[1, 2],
        angles=[0, np.pi / 4, np.pi / 2, 3 * np.pi / 4],
        levels=16,
        symmetric=True,
        normed=True
    )

    return {
        "contrast": float(graycoprops(glcm, "contrast").mean()),
        "homogeneity": float(graycoprops(glcm, "homogeneity").mean()),
        "energy": float(graycoprops(glcm, "energy").mean()),
        "correlation": float(graycoprops(glcm, "correlation").mean())
    }


def extract_features(image_input):
    """
    Extract the exact 16 features used by the AgriScan model.

    Accepts:
      - A PIL Image
      - An uploaded file object with read()
      - Image bytes
    """
    if isinstance(image_input, Image.Image):
        image = image_input.copy()

    elif isinstance(image_input, bytes):
        image = Image.open(BytesIO(image_input))

    elif hasattr(image_input, "read"):
        image_input.seek(0)
        image = Image.open(image_input)

    else:
        raise TypeError("Unsupported image input.")

    image = image.convert("RGB")

    if image.width < 32 or image.height < 32:
        raise ValueError("Image is too small. Upload an image at least 32 × 32 pixels.")

    features = {}
    features.update(_extract_rgb_stats(image))
    features.update(_extract_hsv_stats(image))
    features.update(_extract_texture_features(image))

    feature_frame = pd.DataFrame(
        [[features[column] for column in FEATURE_COLUMNS]],
        columns=FEATURE_COLUMNS
    )

    return feature_frame
