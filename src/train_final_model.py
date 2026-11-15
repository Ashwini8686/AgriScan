
from pathlib import Path

import joblib
import pandas as pd

from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC


ROOT_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = ROOT_DIR / "reports" / "combined_eda_features.csv"
MODEL_DIR = ROOT_DIR / "models"
MODEL_PATH = MODEL_DIR / "agriscan_svm_rbf_c10.joblib"

FEATURE_COLUMNS = [
    "R_mean", "R_std",
    "G_mean", "G_std",
    "B_mean", "B_std",
    "H_sin", "H_cos",
    "S_mean", "S_std",
    "V_mean", "V_std",
    "contrast", "homogeneity", "energy", "correlation"
]


def main():
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset feature file not found: {DATA_PATH}\n"
            "Make sure reports/combined_eda_features.csv exists."
        )

    data = pd.read_csv(DATA_PATH)

    required_columns = FEATURE_COLUMNS + ["Class"]
    missing = [col for col in required_columns if col not in data.columns]

    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    X = data[FEATURE_COLUMNS].copy()

    label_mapping = {
        "Healthy": 0,
        "Apple Scab": 1
    }

    y = data["Class"].map(label_mapping)

    if y.isna().any():
        unknown_labels = data.loc[y.isna(), "Class"].unique().tolist()
        raise ValueError(f"Unexpected class labels: {unknown_labels}")

    if X.isna().any().any():
        raise ValueError("Feature data contains missing values.")

    model = Pipeline([
        ("scaler", StandardScaler()),
        ("classifier", SVC(
            kernel="rbf",
            C=10,
            class_weight="balanced",
            probability=True,
            random_state=42
        ))
    ])

    print("Training final AgriScan SVM model...")
    model.fit(X, y)

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)

    print("\nTraining completed.")
    print(f"Images used: {len(X)}")
    print(f"Features used: {len(FEATURE_COLUMNS)}")
    print(f"Model saved to: {MODEL_PATH}")


if __name__ == "__main__":
    main()
