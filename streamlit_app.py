import streamlit as st


page = st.Page(
    "pages/cavalieri.py",
    title="카발리에리 도구",
    icon="📐",
    default=True,
)
navigation = st.navigation([page], position="sidebar")
navigation.run()
