
import streamlit as st
import pandas as pd

from app.components import render_page_header, section_title
from src.database import get_prediction_history, clear_prediction_history


def show_history():

    render_page_header(
        "Prediction History",
        "View and manage previously analyzed apple leaf images."
    )

    section_title("Saved Predictions")

    try:
        history = get_prediction_history()

        if history is None:
            st.info("No prediction history available yet.")
            return

        # Support either a DataFrame or a list of records.
        if isinstance(history, pd.DataFrame):
            df = history.copy()
        else:
            df = pd.DataFrame(history)

        if df.empty:
            st.info(
                "No predictions have been saved yet. "
                "Analyze an image to start building your history."
            )
            return

        # Display summary metrics
        total = len(df)

        healthy_count = (
            df["prediction"] == "Healthy"
        ).sum() if "prediction" in df.columns else 0

        scab_count = (
            df["prediction"] == "Apple Scab"
        ).sum() if "prediction" in df.columns else 0

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Total Predictions", total)

        with col2:
            st.metric("Healthy Results", int(healthy_count))

        with col3:
            st.metric("Apple Scab Results", int(scab_count))

        st.divider()

        section_title("Prediction Records")

        # Newest records first, when an ID column exists.
        if "id" in df.columns:
            df = df.sort_values("id", ascending=False)

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        # Download history
        csv_data = df.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="Download History as CSV",
            data=csv_data,
            file_name="agriscan_prediction_history.csv",
            mime="text/csv"
        )

        st.divider()

        section_title("Manage History")

        st.warning(
            "Clearing history permanently deletes the saved prediction "
            "records from the local SQLite database."
        )

        confirm = st.checkbox(
            "I understand that this action cannot be undone."
        )

        if st.button(
            "Clear Prediction History",
            type="secondary",
            disabled=not confirm
        ):
            clear_prediction_history()
            st.success("Prediction history cleared.")
            st.rerun()

    except Exception as error:
        st.error(f"Could not load prediction history: {error}")
