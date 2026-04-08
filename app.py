import sys
from pathlib import Path
import streamlit as st

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ui.theme import apply_theme

apply_theme()

upload_page = st.Page("pages/1_Upload.py", title="Dataset Upload", icon=":material/upload_file:")
chat_page = st.Page("pages/2_Chat_Analysis.py", title="Chat Analysis", icon=":material/forum:")

navigator = st.navigation([upload_page, chat_page], position="sidebar")
navigator.run()
