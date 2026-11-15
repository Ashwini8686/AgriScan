
import streamlit as st
import textwrap
from app.components import (
    render_page_header,
    metric_card,
    section_title
)


def show_overview():

    # ==========================================
    # 1. PROJECT INTRODUCTION
    # ==========================================

    render_page_header(
        "Welcome to AgriScan",
        "Machine Learning-Based Apple Leaf Disease Detection System"
    )

    st.markdown(
        """
        AgriScan is an image-based machine learning application
        developed to classify apple leaf images into two categories:
        **Healthy** and **Apple Scab**.

        The system extracts numerical colour and texture features
        from uploaded leaf images and uses a trained Support Vector
        Machine (SVM) classifier to generate predictions.
        """
    )

    st.divider()

    # ==========================================
    # 2. PROBLEM STATEMENT
    # ==========================================

    section_title("The Problem We Address")

    st.markdown(
        """
        Plant diseases can affect crop health and agricultural
        productivity. Identifying visible symptoms in leaf images
        is one way to support disease screening.

        However, manually examining every leaf can be time-consuming.
        This project explores how machine learning can analyse
        apple leaf images and distinguish between healthy leaves
        and leaves showing Apple Scab.
        """
    )

    # ==========================================
    # 3. PROJECT OBJECTIVES
    # ==========================================

    section_title("Project Objectives")

    objectives = [
        "Prepare a dataset containing healthy and Apple Scab apple leaf images.",
        "Extract meaningful colour and texture information from images.",
        "Build a numerical feature dataset for machine learning.",
        "Train and compare classification models.",
        "Evaluate the selected model using appropriate metrics.",
        "Develop an interactive application for image-based predictions."
    ]

    for objective in objectives:
        st.markdown(f"- {objective}")

    st.divider()

    # ==========================================
    # 4. DATASET OVERVIEW
    # ==========================================

    section_title("Dataset Overview")

    st.markdown(
        """
        The project uses a selected subset of the
        **PlantVillage dataset** containing two apple leaf classes.
        The original images have a resolution of 256 × 256 pixels.
        """
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        metric_card("Total Images", "2,275", "Dataset images")

    with col2:
        metric_card("Healthy", "1,645", "Healthy leaf images")

    with col3:
        metric_card("Apple Scab", "630", "Diseased leaf images")

    with col4:
        metric_card("Resolution", "256 × 256", "Original images")

    section_title("Class Distribution")

    healthy_percentage = 1645 / 2275 * 100
    scab_percentage = 630 / 2275 * 100

    st.markdown("**Healthy — 1,645 images (72.31%)**")
    st.progress(healthy_percentage / 100)

    st.markdown("**Apple Scab — 630 images (27.69%)**")
    st.progress(scab_percentage / 100)

    st.markdown(
    """
    <div style="
        background:#D8ECF5;
        border:1px solid #BDDCEB;
        border-radius:12px;
        padding:16px;
        color:#294A3A;
        line-height:1.6;">
        <strong>Dataset observation</strong><br>
        The dataset is imbalanced: the Healthy class contains
        more images than the Apple Scab class. This is important
        when evaluating classification performance.
    </div>
    """,
    unsafe_allow_html=True
)

    st.divider()

    # ==========================================
    # 5. FEATURE ENGINEERING
    # ==========================================

    section_title("Feature Engineering")

    st.markdown(
        """
        Instead of feeding raw images directly into a deep learning
        model, AgriScan uses handcrafted numerical features.

        Each image is represented by **16 extracted features**
        grouped into three categories.
        """
    )

    feature_col1, feature_col2, feature_col3 = st.columns(3)

    with feature_col1:
        with st.container(border=True):
            st.markdown("### RGB Features")
            st.metric("Features", "6")
            st.write(
                "Mean and standard deviation of the Red, Green "
                "and Blue colour channels."
            )

    with feature_col2:
        with st.container(border=True):
            st.markdown("### RGB Features")
            st.metric("Features", "6")
            st.write(
                "Mean and standard deviation of the Red, Green "
                "and Blue colour channels."
            )

    with feature_col3:
        with st.container(border=True):
            st.markdown("### RGB Features")
            st.metric("Features", "6")
            st.write(
                "Mean and standard deviation of the Red, Green "
                "and Blue colour channels."
            )

    st.markdown(
        """
        **Total feature vector: 16 numerical values per image.**
        """
    )

    st.divider()

    # ==========================================
    # 6. MACHINE LEARNING PIPELINE
    # ==========================================

    section_title("How AgriScan Works")

    pipeline = [
        (
            "01 — Dataset Preparation",
            "Select and validate healthy and Apple Scab images."
        ),
        (
            "02 — Image Processing",
            "Prepare image data for colour and texture analysis."
        ),
        (
            "03 — Feature Extraction",
            "Calculate 16 RGB, HSV and GLCM features."
        ),
        (
            "04 — Feature Scaling",
            "StandardScaler transforms features before classification."
        ),
        (
            "05 — Model Training",
            "Train and compare machine learning classifiers."
        ),
        (
            "06 — Model Evaluation",
            "Evaluate performance using cross-validation and a holdout split."
        ),
        (
            "07 — Disease Prediction",
            "Use the trained SVM model to classify an uploaded image."
        ),
        (
            "08 — Result Storage",
            "Save prediction details in the SQLite database."
        )
    ]

    for heading, description in pipeline:
        with st.container(border=True):
            st.markdown(f"**{heading}**")
            st.write(description)

    st.divider()

    # ==========================================
    # 7. SELECTED MODEL
    # ==========================================

    section_title("Selected Machine Learning Model")

    st.markdown(
        """
        ### Support Vector Machine (SVM)

        AgriScan uses a Support Vector Machine classifier with
        a Radial Basis Function (RBF) kernel.

        The selected configuration is:

        - **Algorithm:** Support Vector Machine
        - **Kernel:** RBF
        - **Regularization parameter:** C = 10
        - **Class weighting:** Balanced
        - **Feature scaling:** StandardScaler
        - **Classification:** Binary classification
        """
    )

    # ==========================================
    # 8. MODEL EVALUATION
    # ==========================================

    section_title("Model Evaluation")

    st.markdown(
        """
        The selected model was evaluated using cross-validation
        and a separate holdout test experiment.
        """
    )

    eval_col1, eval_col2 = st.columns(2)

    with eval_col1:
        st.markdown("### Cross-validation")

        metric_card("Mean Accuracy", "97.03%", "Across validation folds")
        metric_card("Mean Precision", "94.02%", "Positive prediction quality")
        metric_card("Mean Recall", "95.43%", "Positive class detection")
        metric_card("Mean F1-score", "94.69%", "Precision-recall balance")
        metric_card("Mean ROC-AUC", "99.58%", "Ranking performance")

    with eval_col2:
        st.markdown("### Holdout Test")

        metric_card("Accuracy", "95.60%", "Held-out test split")
        metric_card("Precision", "90.77%", "Positive prediction quality")
        metric_card("Recall", "93.65%", "Positive class detection")
        metric_card("F1-score", "92.19%", "Precision-recall balance")
        metric_card("ROC-AUC", "98.80%", "Ranking performance")

    st.caption(
        "These are results from the model evaluation experiment. "
        "The final deployed model was subsequently trained using "
        "the complete dataset."
    )

    # ==========================================
    # 9. TECHNOLOGY STACK
    # ==========================================

    section_title("Technology Stack")

    technologies = [
        ("Python", "Core programming language"),
        ("Streamlit", "Interactive web application"),
        ("Scikit-learn", "Machine learning and SVM"),
        ("NumPy", "Numerical operations"),
        ("Pandas", "Dataset and feature management"),
        ("Pillow", "Image loading and processing"),
        ("Scikit-image", "GLCM texture feature extraction"),
        ("Matplotlib", "Data visualization"),
        ("Joblib", "Model serialization"),
        ("SQLite", "Prediction history storage")
    ]

    for technology, purpose in technologies:
        st.markdown(f"**{technology}:** {purpose}")

    st.divider()

    # ==========================================
    # 10. LIMITATIONS
    # ==========================================

    section_title("Current Project Limitations")

    limitations = [
        "The model currently supports only Healthy and Apple Scab classes.",
        "The model uses handcrafted features rather than a CNN.",
        "The evaluation uses an image-level split, not an independent leaf-level split.",
        "Generalisation to real-world field images has not been established.",
        "The application is an academic screening prototype, not a professional diagnosis system."
    ]

    for limitation in limitations:
        st.markdown(f"- {limitation}")

    # ==========================================
    # 11. FUTURE SCOPE
    # ==========================================

    section_title("Future Scope")

    future_scope = [
        "Expand the dataset to include additional apple leaf diseases.",
        "Evaluate performance on independently collected field images.",
        "Investigate CNN-based image classification approaches.",
        "Explore model explainability and feature importance.",
        "Improve the application with additional agricultural support features."
    ]

    for item in future_scope:
        st.markdown(f"- {item}")

    # ==========================================
    # 12. FINAL NOTE
    # ==========================================

    st.divider()

    with st.container(border=True):
        st.subheader("AgriScan")

        st.markdown(
            "**Machine Learning-Based Apple Leaf Disease Detection System**"
        )

        st.write(
            "An academic project exploring image processing, "
            "feature engineering and machine learning for "
            "apple leaf classification."
        )