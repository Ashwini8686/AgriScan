
import streamlit as st
from PIL import Image
from pathlib import Path

from app.components import render_page_header, section_title

from src.prediction import predict_image, load_model
from src.database import save_prediction


@st.cache_resource
def get_model():
    return load_model()


def show_detection():

    render_page_header(
        "Apple Leaf Disease Detection",
        "Upload an apple leaf image to identify whether it is Healthy or affected by Apple Scab."
    )

    section_title("Upload Your Leaf Image")

    uploaded_file = st.file_uploader(
        "Choose an apple leaf image",
        type=["jpg", "jpeg", "png"],
        help="Upload a clear image of a single apple leaf."
    )

    if uploaded_file is None:
        st.info("Upload an image to start disease detection.")

        col1, col2 = st.columns(2)

        with col1:
            st.success("Healthy")

        with col2:
            st.warning("Apple Scab")

        return

    try:
        image = Image.open(uploaded_file).convert("RGB")

        col1, col2 = st.columns(2)

        with col1:
            st.image(
                image,
                caption="Uploaded Apple Leaf",
                use_container_width=True
            )

        with col2:
            st.markdown("### Image Information")
            st.write(f"**Filename:** {uploaded_file.name}")
            st.write(f"**Dimensions:** {image.width} × {image.height}")
            st.write(f"**Format:** {uploaded_file.type}")

        st.divider()

        if st.button(
            "Analyze Leaf Image",
            type="primary",
            use_container_width=True
        ):

            with st.spinner("Analyzing apple leaf..."):

                model = get_model()
                result = predict_image(image, model)

                prediction = result["prediction"]

                healthy_probability = result["healthy_probability"]
                scab_probability = result["scab_probability"]

                # Save prediction to SQLite
                save_prediction(
                    filename=uploaded_file.name,
                    prediction=prediction,
                    healthy_probability=healthy_probability,
                    scab_probability=scab_probability
                )

            st.session_state["last_prediction"] = result
            st.session_state["last_filename"] = uploaded_file.name

            st.success("Analysis completed and prediction saved!")

        # Display latest prediction
        result = st.session_state.get("last_prediction")

        if result is not None:

            prediction = result["prediction"]

            healthy_probability = result["healthy_probability"]
            scab_probability = result["scab_probability"]

            st.divider()
            section_title("Detection Result")

            if prediction == "Healthy":
                st.success("Prediction: Healthy Apple Leaf")

            else:
                st.error("Prediction: Apple Scab Detected")

            st.markdown("### Prediction Probabilities")

            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    "Healthy",
                    f"{healthy_probability * 100:.2f}%"
                )
                st.progress(healthy_probability)

            with col2:
                st.metric(
                    "Apple Scab",
                    f"{scab_probability * 100:.2f}%"
                )
                st.progress(scab_probability)

            with st.expander("View Extracted Features"):

                st.write("16 handcrafted colour and texture features")

                st.dataframe(
                    result["features"],
                    use_container_width=True
                )

            st.caption(
                "AgriScan is an academic machine-learning prototype. "
                "Its prediction is not a substitute for professional "
                "agricultural diagnosis."
            )

    except Exception as error:
        st.error(f"An error occurred: {error}")
