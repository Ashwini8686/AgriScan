
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path

from app.components import render_page_header, section_title


# Locate the project root
BASE_DIR = Path(__file__).resolve().parents[2]
REPORTS_DIR = BASE_DIR / "reports"


def load_report(filename):
    """Load a CSV report if it exists."""
    file_path = REPORTS_DIR / filename

    if not file_path.exists():
        return None

    return pd.read_csv(file_path)


def show_model_insights():

    render_page_header(
        "Model Insights",
        "Explore the evaluation results and performance of the AgriScan machine-learning model."
    )

    # Selected model
    section_title("Selected Machine Learning Model")

    st.markdown(
        """
        ### Support Vector Machine (SVM)

        - **Kernel:** Radial Basis Function (RBF)
        - **Regularization parameter (C):** 10
        - **Class weighting:** Balanced
        - **Classification:** Binary classification
        - **Classes:** Healthy and Apple Scab
        """
    )

    st.info(
        "The SVM model was selected after comparing multiple "
        "machine-learning candidates."
    )

    # Holdout evaluation
    section_title("Holdout Test Performance")

    col1, col2, col3, col4, col5 = st.columns(5)

    metrics = [
        ("Accuracy", "95.60%"),
        ("Precision", "90.77%"),
        ("Recall", "93.65%"),
        ("F1-score", "92.19%"),
        ("ROC-AUC", "98.80%")
    ]

    columns = [col1, col2, col3, col4, col5]

    for column, (label, value) in zip(columns, metrics):
        with column:
            st.metric(label, value)

    st.caption(
        "These metrics are from the held-out test split used during "
        "model evaluation. They are not a separate evaluation of the "
        "final model retrained on the full dataset."
    )

    # Cross-validation
    section_title("Cross-Validation Performance")

    cv_accuracy = 97.03
    cv_precision = 94.02
    cv_recall = 95.43
    cv_f1 = 94.69
    cv_roc_auc = 99.58

    cv_col1, cv_col2, cv_col3, cv_col4, cv_col5 = st.columns(5)

    cv_metrics = [
        ("Mean Accuracy", cv_accuracy),
        ("Mean Precision", cv_precision),
        ("Mean Recall", cv_recall),
        ("Mean F1-score", cv_f1),
        ("Mean ROC-AUC", cv_roc_auc)
    ]

    cv_columns = [
        cv_col1, cv_col2, cv_col3, cv_col4, cv_col5
    ]

    for column, (label, value) in zip(cv_columns, cv_metrics):
        with column:
            st.metric(label, f"{value:.2f}%")

    # Model comparison report
    section_title("Model Comparison")

    comparison = load_report("model_comparison_results.csv")

    if comparison is not None:
        st.dataframe(
            comparison,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.warning(
            "Model comparison report was not found in the reports folder."
        )

    # Cross-validation report
    section_title("SVM Cross-Validation Results")

    cv_report = load_report("svm_cross_validation_results.csv")

    if cv_report is not None:
        st.dataframe(
            cv_report,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.warning(
            "SVM cross-validation report was not found."
        )

    # Performance visualization
    section_title("Performance Visualization")

    performance_data = pd.DataFrame({
        "Metric": [
            "Accuracy",
            "Precision",
            "Recall",
            "F1-score",
            "ROC-AUC"
        ],
        "Holdout Test": [
            95.60,
            90.77,
            93.65,
            92.19,
            98.80
        ],
        "Cross-validation": [
            97.03,
            94.02,
            95.43,
            94.69,
            99.58
        ]
    })

    chart_data = performance_data.set_index("Metric")

    st.bar_chart(
        chart_data,
        y=["Holdout Test", "Cross-validation"],
        y_label="Score (%)",
        y_min=0,
        y_max=100
    )

    # Feature extraction
    section_title("Feature Engineering")

    st.markdown(
        """
        AgriScan uses **16 handcrafted features** extracted from
        apple leaf images.

        | Feature group | Number of features |
        |---|---:|
        | RGB colour features | 6 |
        | HSV colour features | 6 |
        | GLCM texture features | 4 |
        | **Total** | **16** |

        The extracted features are passed through a StandardScaler
        and then classified using the trained SVM model.
        """
    )

    # Research limitation
    st.divider()

    st.warning(
        "**Evaluation limitation:** The reported holdout results use "
        "an image-level split. Performance on entirely unseen leaves "
        "or real-world field images has not yet been established."
    )
