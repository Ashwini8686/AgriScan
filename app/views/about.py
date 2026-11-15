
import streamlit as st

from app.components import render_page_header, section_title


def show_about():

    render_page_header(
        "About AgriScan",
        "Understanding the project, its methodology and the technology behind it."
    )

    section_title("Project Introduction")

    st.markdown(
        """
        **AgriScan** is a machine-learning-based apple leaf disease
        detection system designed to classify apple leaf images
        into two categories:

        - Healthy
        - Apple Scab

        The system uses handcrafted colour and texture features
        extracted from leaf images and a Support Vector Machine
        classifier to make predictions.
        """
    )

    section_title("Project Objectives")

    objectives = [
        "Develop an image-based apple leaf classification system.",
        "Extract meaningful colour and texture features.",
        "Train and evaluate machine-learning classification models.",
        "Build an interactive interface for image-based predictions.",
        "Maintain a history of previous predictions."
    ]

    for objective in objectives:
        st.markdown(f"- {objective}")

    section_title("Dataset Information")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Images", "2,275")

    with col2:
        st.metric("Healthy", "1,645")

    with col3:
        st.metric("Apple Scab", "630")

    st.markdown(
        """
        **Dataset source:** PlantVillage

        **Image resolution:** 256 × 256 pixels

        **Classification type:** Binary classification
        """
    )

    section_title("Machine Learning Methodology")

    steps = [
        ("01. Dataset Preparation",
         "Select and validate healthy and Apple Scab images."),

        ("02. Feature Extraction",
         "Extract RGB, HSV and GLCM texture features."),

        ("03. Data Preparation",
         "Prepare the feature matrix and apply feature scaling."),

        ("04. Model Training",
         "Train and compare machine-learning classification models."),

        ("05. Model Evaluation",
         "Evaluate the selected model using cross-validation and a holdout test split."),

        ("06. Prediction",
         "Use the trained SVM model to classify uploaded apple leaf images.")
    ]

    for heading, description in steps:
        with st.container(border=True):
            st.markdown(f"**{heading}**")
            st.write(description)

    section_title("Technology Stack")

    technologies = {
        "Programming Language": "Python",
        "Frontend": "Streamlit",
        "Machine Learning": "Scikit-learn",
        "Image Processing": "Pillow, NumPy, Scikit-image",
        "Data Analysis": "Pandas",
        "Visualization": "Matplotlib",
        "Model Storage": "Joblib",
        "Database": "SQLite"
    }

    for technology, tool in technologies.items():
        st.markdown(f"**{technology}:** {tool}")

    section_title("Limitations")

    st.warning(
        """
        - The current model supports only Healthy and Apple Scab classes.
        - The model uses handcrafted features rather than deep learning.
        - Evaluation used an image-level split, not a leaf-level or
          field-level independent test.
        - Performance on real-world images under different lighting
          and environmental conditions requires further validation.
        - Predictions are not a substitute for expert agricultural diagnosis.
        """
    )

    st.divider()

    st.markdown(
        """
        <div style="text-align:center; color:#718477; padding:15px;">
            <h3 style="color:#174D36;">AgriScan</h3>
            Machine Learning-Based Apple Leaf Disease Detection System
            <br>
            Academic Project | 2026
        </div>
        """,
        unsafe_allow_html=True
    )
