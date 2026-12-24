"""Streamlit entry point. Run with python -m streamlit run app.py."""
import streamlit as st

from dashboard.metrics import read
from dashboard.views import performance, experiment, audit
from dashboard.tools import demand, simulator, chat

st.set_page_config(page_title="Zippto · Night Owl", page_icon="🌙", layout="wide")


@st.cache_data
def load_tables():
    return {key: read(key) for key in ("metrics", "buyers", "daily", "audit")}


tables = load_tables()
views = {"Performance": performance, "Fee experiment": experiment, "Demand forecast": demand,
         "Break-even": simulator, "Ask the data": chat, "Data quality": audit}
with st.sidebar:
    st.subheader(":material/bedtime: Zippto Night Owl")
    st.caption("28 Sep – 22 Nov 2026  ·  IST")
    view = st.radio("Workspace", list(views), label_visibility="collapsed")
    st.divider()
    st.caption("Night covers 00:00–03:59 IST. Each week starts on Monday.")
    st.page_link("https://github.com/arpit-k16/zippto-night-owl/blob/main/ANSWERS.md",
                 label="Answers & SQL", icon=":material/open_in_new:")
views[view](tables)
