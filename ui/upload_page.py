from pathlib import Path

import streamlit as st

from backend.config import settings
from backend.data_manager import SUPPORTED_EXTENSIONS, dataset_profile, load_dataframe, schema_context
from backend.insights import generate_chat_suggestions, generate_upload_insights
from memory.session_memory import SessionMemory


def render_upload_page() -> None:
    memory = SessionMemory()
    st.markdown("<div class='app-shell'>", unsafe_allow_html=True)
    st.title("Dataset Upload")
    st.caption("Upload a CSV or Excel file, inspect the schema, and jump straight into analyst-style chat.")

    uploaded_file = st.file_uploader(
        "Choose a dataset",
        type=list(SUPPORTED_EXTENSIONS),
        help="Supported formats: CSV, XLS, XLSX",
    )

    if not uploaded_file:
        st.info("Upload a dataset to unlock preview, schema details, auto insights, and the analysis chat.")
        st.markdown("</div>", unsafe_allow_html=True)
        return

    settings.uploads_dir.mkdir(parents=True, exist_ok=True)
    saved_path = settings.uploads_dir / uploaded_file.name
    saved_path.write_bytes(uploaded_file.getbuffer())

    dataframe = load_dataframe(Path(saved_path))
    profile = dataset_profile(dataframe)
    schema = schema_context(dataframe)
    insights = generate_upload_insights(dataframe)
    suggestions = generate_chat_suggestions(dataframe)
    memory.set_dataset(uploaded_file.name, dataframe, schema, insights, suggestions)

    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.subheader("Dataset Preview")
    st.dataframe(profile["preview"], use_container_width=True)
    st.markdown(
        f"""
        <div class="metric-line">
          <div class="metric-pill">Rows: {profile["shape"]["rows"]:,}</div>
          <div class="metric-pill">Columns: {profile["shape"]["columns"]}</div>
          <div class="metric-pill">File: {uploaded_file.name}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)

    col1, col2 = st.columns([1.1, 1])
    with col1:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.subheader("Columns and Types")
        st.dataframe(profile["columns"], use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)
    with col2:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.subheader("Auto Insights")
        for insight in insights:
            st.markdown(f"- {insight}")
        st.markdown("</div>", unsafe_allow_html=True)

    if st.button("Start Analysis", use_container_width=True):
        st.switch_page("pages/2_Chat_Analysis.py")

    st.markdown("</div>", unsafe_allow_html=True)
