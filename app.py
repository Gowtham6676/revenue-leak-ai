"""Dashboard: streamlit run app.py (or click Load Sample Data on Streamlit Community Cloud)"""
import runpy

import pandas as pd
import streamlit as st
from config import DATA_DIR, OUT_DIR, OUTBOX_DIR

st.set_page_config(page_title="Revenue Leak AI", layout="wide")
st.title("Revenue Leak AI - Autonomous Recovery System")

DATA_FILES = ("customers.csv", "invoices.csv", "usage.csv", "subscriptions.csv")
ACTIONS_LOG = OUT_DIR / "actions_log.csv"


def run_sample_pipeline() -> None:
    """Generate sample data if needed, then run the full pipeline in-process.

    Uses rule-based fallbacks when Ollama is unavailable, so no API key
    or local server is required on Streamlit Community Cloud.
    """
    with st.spinner("Loading sample data and running the revenue-leak pipeline..."):
        if not all((DATA_DIR / name).exists() for name in DATA_FILES):
            runpy.run_path(str(DATA_DIR / "generate_data.py"), run_name="__main__")
        import main as pipeline

        pipeline.run()


with st.sidebar:
    st.header("Sample data")
    st.write("One click generates the sample SaaS dataset (if needed), detects revenue leaks, and drafts recovery actions.")
    if st.button("Load Sample Data", type="primary"):
        run_sample_pipeline()
        st.rerun()

if not ACTIONS_LOG.exists():
    st.info("No results yet. Click Load Sample Data in the sidebar to run the pipeline on the built-in sample dataset.")
    st.stop()

try:
    df = pd.read_csv(ACTIONS_LOG)
except FileNotFoundError:
    st.error("Run `python main.py` first, or click Load Sample Data.")
    st.stop()

if df.empty:
    st.warning("The actions log is empty. Click Load Sample Data to regenerate it.")
    st.stop()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Leaks found", len(df))
c2.metric("Revenue at risk", f"INR {df.amount.sum():,.0f}")
c3.metric("Expected recovery", f"INR {df.expected_recovery.sum():,.0f}")
c4.metric("Need human approval", int((df.status == "needs_approval").sum()))

st.subheader("Leakage by type")
st.bar_chart(df.groupby("type").amount.sum())

st.subheader("Actions")
f = st.multiselect("Filter status", df.status.unique(), default=list(df.status.unique()))
st.dataframe(df[df.status.isin(f)][["leak_id", "customer_name", "type", "amount", "action", "status", "guardrail_reason"]])

st.subheader("Preview email")
pick = st.selectbox("Leak", df.leak_id)
email_file = OUTBOX_DIR / df[df.leak_id == pick].email_file.iloc[0]
if email_file.exists():
    st.code(email_file.read_text(encoding="utf-8"))
else:
    st.info("Email draft not found for this leak. Click Load Sample Data to regenerate the outbox.")
