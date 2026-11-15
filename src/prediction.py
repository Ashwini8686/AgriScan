
from pathlib import Path

import joblib

from src.feature_extraction import extract_features


ROOT_DIR = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT_DIR / "models" / "agriscan_svm_rbf_c10.joblib"

CLASS_NAMES = {
    0: "Healthy",
    1: "Apple Scab"
}


def load_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            "AgriScan model not found. Run this command from the project root:\n"
            "python src/train_final_model.py"
        )

    model = joblib.load(MODEL_PATH)

    if not hasattr(model, "predict_proba"):
        raise RuntimeError(
            "The saved model does not support predict_proba. "
            "Retrain it using src/train_final_model.py."
        )

    return model


def predict_image(image_input, model):
    features = extract_features(image_input)

    predicted_label = int(model.predict(features)[0])
    probabilities = model.predict_proba(features)[0]

    # SVC classes_ gives the actual order of probability columns.
    probability_by_class = {
        int(class_label): float(probability)
        for class_label, probability in zip(
            model.named_steps["classifier"].classes_,
            probabilities
        )
    }

    healthy_probability = probability_by_class.get(0, 0.0)
    scab_probability = probability_by_class.get(1, 0.0)

    return {
        "prediction": CLASS_NAMES[predicted_label],
        "predicted_label": predicted_label,
        "healthy_probability": healthy_probability,
        "scab_probability": scab_probability,
        "features": features
    }

