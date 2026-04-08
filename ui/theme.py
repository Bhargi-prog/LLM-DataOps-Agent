import streamlit as st


def apply_theme() -> None:
    st.set_page_config(
        page_title="AI Data Analyst",
        page_icon=":bar_chart:",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown(
        """
        <style>
        .stApp {
            background: radial-gradient(circle at top, #1d2436 0%, #0c111d 38%, #070b14 100%);
            color: #edf3ff;
        }
        .block-container {
            padding-top: 1.6rem;
            padding-bottom: 2rem;
        }
        .stButton > button {
            border: 0;
            border-radius: 999px;
            background: linear-gradient(90deg, #7c4dff 0%, #00c2ff 100%);
            color: white;
            padding: 0.7rem 1.2rem;
            font-weight: 600;
        }
        .app-shell {
            padding: 1rem 0 0.25rem;
        }
        .glass-card {
            background: rgba(18, 26, 43, 0.78);
            border: 1px solid rgba(173, 198, 255, 0.15);
            border-radius: 22px;
            padding: 1rem 1.1rem;
            box-shadow: 0 22px 50px rgba(0, 0, 0, 0.22);
        }
        .metric-line {
            display: flex;
            gap: 1rem;
            flex-wrap: wrap;
            margin-top: 0.5rem;
        }
        .metric-pill {
            background: rgba(124, 77, 255, 0.12);
            border: 1px solid rgba(124, 77, 255, 0.25);
            border-radius: 999px;
            padding: 0.4rem 0.8rem;
            font-size: 0.95rem;
        }
        .chat-wrap {
            display: flex;
            flex-direction: column;
            gap: 1rem;
        }
        .chat-row {
            display: flex;
            width: 100%;
        }
        .chat-row.user {
            justify-content: flex-end;
        }
        .chat-row.assistant {
            justify-content: flex-start;
        }
        .chat-bubble {
            max-width: 82%;
            padding: 1rem 1.1rem;
            border-radius: 20px;
            border: 1px solid rgba(173, 198, 255, 0.12);
        }
        .chat-bubble.user {
            background: linear-gradient(135deg, rgba(124, 77, 255, 0.32), rgba(0, 194, 255, 0.18));
        }
        .chat-bubble.assistant {
            background: rgba(15, 21, 33, 0.88);
        }
        .section-label {
            font-size: 0.82rem;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: #7dd8ff;
            margin-bottom: 0.3rem;
        }
        .summary-box {
            background: rgba(125, 216, 255, 0.08);
            border-left: 3px solid #7dd8ff;
            padding: 0.75rem 0.9rem;
            border-radius: 12px;
            margin-bottom: 0.8rem;
        }
        .suggestion-chip {
            display: inline-block;
            padding: 0.35rem 0.7rem;
            margin: 0.2rem 0.25rem 0 0;
            border-radius: 999px;
            border: 1px solid rgba(125, 216, 255, 0.24);
            background: rgba(125, 216, 255, 0.08);
            color: #dbeeff;
            font-size: 0.9rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
