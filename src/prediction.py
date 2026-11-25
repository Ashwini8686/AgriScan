
from pathlib import Path

import joblib
import numpy as np
from PIL import Image

from src.feature_extraction import extract_features, FEATURE_COLUMNS


ROOT_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = ROOT_DIR / "models" / "agriscan_svm_rbf_c10.joblib"

CLASS_MAPPING = {
    0: "Healthy",
    1: "Apple Scab",
}

ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}


def validate_image(image_input):
    if not isinstance(image_input, Image.Image):
        raise TypeError("Please upload a valid image.")

    if image_input.format and image_input.format.upper() not in ALLOWED_FORMATS:
        raise ValueError("Upload a JPG, JPEG, PNG or WEBP image.")

    if image_input.width < 32 or image_input.height < 32:
        raise ValueError("Image dimensions are too small.")

    if image_input.width > 6000 or image_input.height > 6000:
        raise ValueError("Image dimensions are too large.")

    return image_input.convert("RGB")


def load_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model not found: {MODEL_PATH}")

    return joblib.load(MODEL_PATH)


def predict_image(image_input, model=None):
    image = validate_image(image_input)

    if model is None:
        model = load_model()

    features = extract_features(image)

    if features.shape != (1, 16):
        raise ValueError("Expected exactly 16 extracted features.")

    feature_array = np.asarray(features, dtype=np.float64)
    predicted_class = int(model.predict(feature_array)[0])

    if predicted_class not in CLASS_MAPPING:
        raise ValueError(f"Unknown model class: {predicted_class}")

    probabilities = model.predict_proba(feature_array)[0]

    healthy_probability = 0.0
    scab_probability = 0.0

    for label, probability in zip(model.classes_, probabilities):
        label = int(label)

        if label == 0:
            healthy_probability = float(probability) * 100
        elif label == 1:
            scab_probability = float(probability) * 100

    return {
        "prediction": CLASS_MAPPING[predicted_class],
        "predicted_label": CLASS_MAPPING[predicted_class],
        "healthy_probability": healthy_probability,
        "scab_probability": scab_probability,
        "features": features,
    }
