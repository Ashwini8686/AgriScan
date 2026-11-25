import streamlit as st
import pandas as pd
import numpy as np
from PIL import Image, ImageStat

from src.prediction import predict_image, load_model
from src.database import save_prediction
from app.components import header, card, probability, verdict


def inspect_image(image):
    notes = []
    brightness = sum(ImageStat.Stat(image.convert("RGB")).mean) / 3
    gray = np.asarray(image.convert("L"), dtype=np.float32)
    sharpness = float(np.var(np.diff(gray, axis=0)) + np.var(np.diff(gray, axis=1)))

    if brightness < 45:
        notes.append("Image appears too dark.")
    elif brightness > 225:
        notes.append("Image may be overexposed.")
    if sharpness < 80:
        notes.append("Image may be blurry.")

    return notes

def get_image_quality(image):
    brightness = sum(
        ImageStat.Stat(image.convert("RGB")).mean
    ) / 3

    gray = np.asarray(
        image.convert("L"),
        dtype=np.float32
    )

    sharpness = float(
        np.var(np.diff(gray, axis=0))
        + np.var(np.diff(gray, axis=1))
    )

    if brightness < 45:
        brightness_status = "Too dark"
    elif brightness > 225:
        brightness_status = "Overexposed"
    else:
        brightness_status = "Acceptable"

    if sharpness < 80:
        sharpness_status = "Possibly blurry"
    else:
        sharpness_status = "Acceptable"

    return brightness, sharpness, brightness_status, sharpness_status
def run_analysis(image, filename):
    try:
        with st.spinner("AgriScan is analyzing the leaf..."):
            model = load_model()
            result = predict_image(image, model)

            save_prediction(
                filename,
                result["prediction"],
                result["healthy_probability"],
                result["scab_probability"]
            )

        st.session_state["ag_result"] = result
        st.session_state["ag_image"] = image
        st.session_state["ag_filename"] = filename
        st.session_state["ag_batch_results"] = st.session_state.get(
            "ag_batch_results", pd.DataFrame()
        )
        st.success("Diagnosis completed successfully.")

    except Exception as exc:
        st.error(f"Diagnosis failed: {exc}")



def show_diagnosis(image, filename, result, threshold):
    left, right = st.columns([1.15, 1])

    with left:
        st.markdown("### ORIGINAL LEAF")
        st.image(image, use_container_width=True)
        st.caption(filename)

    with right:
        st.markdown("### AI DIAGNOSIS")

        score = verdict(result, threshold)

        if score < threshold:
            st.warning(
                "Uncertain result. Retake the photograph "
                "and seek verification."
            )
        elif result["prediction"] == "Apple Scab":
            st.error("Likely Apple Scab")
            st.write(
                "The model classified this image as Apple Scab. "
                "Inspect the leaf for olive-brown or dark lesions."
            )
        else:
            st.success("Likely Healthy")
            st.write(
                "The model classified this image as Healthy. "
                "Continue monitoring the plant for changes."
            )

        st.markdown("#### MODEL PROBABILITY ESTIMATES")

        healthy = result["healthy_probability"]
        scab = result["scab_probability"]

        st.write(f"Healthy: {healthy:.2f}%")
        st.progress(max(0.0, min(1.0, healthy / 100)))

        st.write(f"Apple Scab: {scab:.2f}%")
        st.progress(max(0.0, min(1.0, scab / 100)))

        st.caption(
            "These are SVM probability estimates, "
            "not calibrated field probabilities."
        )

        st.caption(
            "A score below 100% does not necessarily indicate "
            "disease presence. It represents the model's estimated "
            "score for the alternative class."
        )

    st.divider()

    st.markdown("## DETAILED IMAGE ANALYSIS")

    # Image quality
    st.markdown("### 1. Image Quality Assessment")

    brightness, sharpness, brightness_status, sharpness_status = (
        get_image_quality(image)
    )

    q1, q2, q3 = st.columns(3)

    q1.metric("Brightness", f"{brightness:.2f}/255")
    q2.metric("Sharpness", f"{sharpness:.2f}")
    q3.metric("Image dimensions", f"{image.width} × {image.height}")

    st.write(f"**Brightness assessment:** {brightness_status}")
    st.write(f"**Sharpness assessment:** {sharpness_status}")

    # Extracted features
    features = np.asarray(result["features"]).ravel()

    names = [
        "R_mean", "R_std",
        "G_mean", "G_std",
        "B_mean", "B_std",
        "H_sin", "H_cos",
        "S_mean", "S_std",
        "V_mean", "V_std",
        "contrast", "homogeneity",
        "energy", "correlation"
    ]

    explanations = [
        "Average red-channel intensity.",
        "Variation in red-channel intensity.",
        "Average green-channel intensity.",
        "Variation in green-channel intensity.",
        "Average blue-channel intensity.",
        "Variation in blue-channel intensity.",
        "Circular hue representation using sine.",
        "Circular hue representation using cosine.",
        "Average colour saturation.",
        "Variation in colour saturation.",
        "Average image brightness in HSV.",
        "Variation in image brightness.",
        "Measures local grayscale texture contrast.",
        "Measures local grayscale texture uniformity.",
        "Measures texture-pattern uniformity.",
        "Measures grayscale texture correlation."
    ]

    groups = (
        ["RGB Colour"] * 6
        + ["HSV Colour"] * 6
        + ["GLCM Texture"] * 4
    )

    feature_df = pd.DataFrame({
        "Category": groups,
        "Feature": names,
        "Extracted Value": features,
        "What it measures": explanations
    })

    # Colour analysis
    
    st.markdown("### 2. Colour Analysis")

    st.write(
        "AgriScan examines the distribution of red, green and blue "
        "intensities, along with hue, saturation and brightness. "
        "These measurements describe the overall colour characteristics "
        "of the uploaded image."
    )

    rgb = features[:6]
    hsv = features[6:12]

    # RGB Colour Distribution Chart
    st.markdown("#### RGB Colour Distribution")

    rgb_chart = pd.DataFrame({
        "Channel": ["Red", "Green", "Blue"],
        "Mean Intensity": [
            features[0],
            features[2],
            features[4]
        ]
    }).set_index("Channel")

    st.bar_chart(rgb_chart)

    st.caption(
        "Shows the average intensity of each RGB colour channel "
        "in the uploaded leaf image."
    )

    # RGB Variation Chart
    st.markdown("#### RGB Colour Variation")

    rgb_variation = pd.DataFrame({
        "Channel": ["Red", "Green", "Blue"],
        "Standard Deviation": [
            features[1],
            features[3],
            features[5]
        ]
    }).set_index("Channel")

    st.bar_chart(rgb_variation)

    st.caption(
        "Higher standard deviation indicates greater variation "
        "in pixel intensity within that colour channel."
    )

    # HSV Colour Characteristics
    st.markdown("#### HSV Colour Characteristics")

    hsv_chart = pd.DataFrame({
        "Channel": ["Saturation", "Brightness"],
        "Mean Value": [
            features[8],
            features[10]
        ]
    }).set_index("Channel")

    st.bar_chart(hsv_chart)

    st.caption(
        "Saturation describes colour intensity, while brightness "
        "describes the value component of the HSV representation."
    )

    # RGB Metrics
    c1, c2, c3 = st.columns(3)

    c1.metric("Mean Red", f"{rgb[0]:.2f}")
    c2.metric("Mean Green", f"{rgb[2]:.2f}")
    c3.metric("Mean Blue", f"{rgb[4]:.2f}")

    # HSV Metrics
    c1, c2, c3 = st.columns(3)

    c1.metric("Hue sine", f"{hsv[0]:.4f}")
    c2.metric("Hue cosine", f"{hsv[1]:.4f}")
    c3.metric("Mean Saturation", f"{hsv[2]:.2f}")

    st.caption(
        "RGB and HSV values are image-level measurements. "
        "They do not independently identify a disease."
    )

    # Texture analysis
    
    # GLCM Texture Analysis Chart
    st.markdown("#### Texture Feature Distribution")

    texture_chart = pd.DataFrame({
        "Feature": [
            "Contrast",
            "Homogeneity",
            "Energy",
            "Correlation"
        ],
        "Value": [
            features[12],
            features[13],
            features[14],
            features[15]
        ]
    }).set_index("Feature")

    st.bar_chart(texture_chart)

    st.caption(
        "GLCM features describe image texture, including "
        "pixel variation, similarity and spatial relationships."
    )

    # Full feature table
    st.markdown("### 4. Complete Feature Extraction Report")

    st.write(
        "The following table contains all 16 numerical features "
        "passed to the trained SVM classifier."
    )

    st.dataframe(
        feature_df,
        use_container_width=True,
        hide_index=True
    )

    # Final explanation
    st.markdown("### 5. How AgriScan Reached Its Prediction")

    st.write(
        f"AgriScan extracted 16 numerical features from "
        f"'{filename}'. These features represent the image's "
        "colour distribution and grayscale texture patterns."
    )

    st.write(
        "The extracted feature vector was passed to the trained "
        "Support Vector Machine (SVM) classifier using an RBF kernel. "
        "The classifier produced the final class prediction and "
        "probability estimates."
    )

    st.info(
        f"Final model prediction: {result['prediction']}. "
        "This is an automated screening result, not a "
        "confirmed plant disease diagnosis."
    )



def show():
    header(
        "AGRISCAN DIAGNOSTICS",
        "Apple leaf disease analysis",
        "Upload a specimen and review the machine learning diagnosis."
    )

    threshold = st.slider("Display confidence threshold (%)", 50, 95, 65, 5)

    upload_tab, camera_tab, batch_tab = st.tabs(
        ["UPLOAD SPECIMEN", "CAMERA CAPTURE", "BATCH ANALYSIS"]
    )

    with upload_tab:
        uploaded = st.file_uploader(
            "Select an apple leaf photograph",
            type=["jpg", "jpeg", "png", "webp"],
            key="ag_upload"
        )

        if uploaded:
            try:
                image = Image.open(uploaded)
                image.load()
                image = image.convert("RGB")

                for note in inspect_image(image):
                    st.warning(note)

                left, right = st.columns([1.15, 1])

                with left:
                    st.markdown("### SPECIMEN PREVIEW")
                    st.image(image, use_container_width=True)

                with right:
                    st.markdown("### SPECIMEN DETAILS")
                    card(
                        "IMAGE INFORMATION",
                        f"Filename: {uploaded.name}<br>Dimensions: {image.width} × {image.height}<br>Colour: RGB"
                    )

                    if st.button("RUN AI DIAGNOSIS", type="primary", use_container_width=True):
                        run_analysis(image, uploaded.name)

                if (
                    st.session_state.get("ag_filename") == uploaded.name
                    and "ag_result" in st.session_state
                ):
                    st.divider()
                    st.markdown("## DIAGNOSTIC REPORT")
                    show_diagnosis(
                        st.session_state["ag_image"],
                        st.session_state["ag_filename"],
                        st.session_state["ag_result"],
                        threshold
                    )

            except Exception as exc:
                st.error(f"Image processing error: {exc}")

        else:
            st.info("Upload an apple leaf photograph to begin diagnosis.")

    with camera_tab:
        st.markdown("### Capture specimen")
        camera = st.camera_input("Capture apple leaf", key="ag_camera")

        if camera:
            image = Image.open(camera)
            image.load()
            image = image.convert("RGB")

            if st.button("ANALYZE CAPTURE", type="primary"):
                run_analysis(image, "Camera_capture.jpg")

            if (
                st.session_state.get("ag_filename") == "Camera_capture.jpg"
                and "ag_result" in st.session_state
            ):
                st.divider()
                show_diagnosis(
                    st.session_state["ag_image"],
                    "Camera_capture.jpg",
                    st.session_state["ag_result"],
                    threshold
                )

    with batch_tab:
        files = st.file_uploader(
            "Select up to 20 apple leaf images",
            type=["jpg", "jpeg", "png", "webp"],
            accept_multiple_files=True,
            key="ag_batch_upload"
        )

        if len(files) > 20:
            st.warning("Maximum 20 images per batch.")

        elif files and st.button("ANALYZE BATCH", type="primary"):
            model = load_model()
            rows = []
            errors = []
            progress = st.progress(0)

            for i, file in enumerate(files):
                try:
                    image = Image.open(file)
                    image.load()
                    image = image.convert("RGB")
                    result = predict_image(image, model)

                    save_prediction(
                        file.name,
                        result["prediction"],
                        result["healthy_probability"],
                        result["scab_probability"]
                    )

                    rows.append({
                        "Image": file.name,
                        "Prediction": result["prediction"],
                        "Healthy (%)": round(result["healthy_probability"], 2),
                        "Apple Scab (%)": round(result["scab_probability"], 2)
                    })

                except Exception as exc:
                    errors.append(f"{file.name}: {exc}")

                progress.progress((i + 1) / len(files))

            st.session_state["ag_batch_results"] = pd.DataFrame(rows)

            if errors:
                with st.expander("Images with errors"):
                    st.write(errors)

        if "ag_batch_results" in st.session_state:
            df = st.session_state["ag_batch_results"]

            if not df.empty:
                a, b, c = st.columns(3)
                a.metric("ANALYZED", len(df))
                b.metric("APPLE SCAB", int((df["Prediction"] == "Apple Scab").sum()))
                c.metric("HEALTHY", int((df["Prediction"] == "Healthy").sum()))

                st.dataframe(df, use_container_width=True, hide_index=True)

                st.download_button(
                    "DOWNLOAD BATCH REPORT",
                    df.to_csv(index=False).encode("utf-8"),
                    "agriscan_batch_report.csv",
                    "text/csv"
                )

    st.caption("AgriScan is an academic screening prototype, not a definitive diagnosis system.")
