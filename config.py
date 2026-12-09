"""Central settings. Change these instead of hunting through code."""
import os
from pathlib import Path


def _secret(name: str, default: str) -> str:
    """Read a setting from the environment, then Streamlit secrets, then a default.

    Locally: set an env var (e.g. OLLAMA_URL) or put it in .streamlit/secrets.toml.
    On Streamlit Community Cloud: add it under App settings -> Secrets
    (never commit a real secrets.toml to the repo).
    """
    value = os.getenv(name)
    if value:
        return value
    try:
        import streamlit as st

        value = st.secrets.get(name)
    except Exception:
        return default
    return str(value) if value else default


BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
OUT_DIR = BASE_DIR / "output"
OUTBOX_DIR = OUT_DIR / "outbox"

COMPANY_NAME = "CloudNest Software"      # the fictional business we are protecting
SENDER_NAME = "Billing Team"

# Optional. The app works without Ollama (rule-based fallbacks in llm.py/agents.py),
# so no secret is required to run on Streamlit Community Cloud.
OLLAMA_URL = _secret("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = _secret("OLLAMA_MODEL", "llama3.2")  # qwen2.5, mistral, llama3.1...

# Guardrail: anything bigger than this needs a human to approve (real businesses do this!)
APPROVAL_THRESHOLD = 2000
