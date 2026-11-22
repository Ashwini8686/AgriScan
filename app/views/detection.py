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

        probability("Healthy", result["healthy_probability"])
        probability("Apple Scab", result["scab_probability"])

        st.caption("SVM probability estimates; not calibrated field probabilities.")

        if score < threshold:
            st.warning("Uncertain result. Retake the photograph and seek verification.")
        elif result["prediction"] == "Apple Scab":
            st.error("Likely Apple Scab. Inspect for olive-brown to dark lesions and check nearby leaves.")
        else:
            st.success("Likely Healthy. Continue routine monitoring.")

    with st.expander("Technical analysis — 16 extracted features"):
        names = [
            "R_mean", "R_std", "G_mean", "G_std",
            "B_mean", "B_std", "H_sin", "H_cos",
            "S_mean", "S_std", "V_mean", "V_std",
            "contrast", "homogeneity", "energy", "correlation"
        ]
        st.dataframe(
            pd.DataFrame({
                "Feature": names,
                "Value": result["features"].ravel()
            }),
            use_container_width=True,
            hide_index=True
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
