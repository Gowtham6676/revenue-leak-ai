> **Live Demo:** [https://revenue-leak-ai-vkpvpczamknrmxjpwt3cj3.streamlit.app/](https://revenue-leak-ai-vkpvpczamknrmxjpwt3cj3.streamlit.app/)

# Revenue Leak AI - Autonomous Revenue Recovery System

Multi-agent system (Python + Ollama) that finds money a SaaS business is silently losing and
runs the recovery workflow with human-in-the-loop guardrails.

## Overview

Revenue Leak AI scans customers, invoices, usage, and subscriptions for five kinds of
revenue leaks, prioritises them by expected recovery value, then runs a three-agent
workflow over each leak:

1. **Detect** - pandas rules find overdue invoices, failed payments, unbilled overage,
   missed renewals, and churn risk. Rules are cheap, fast, and explainable.
2. **Strategist agent** - chooses the best recovery action (LLM JSON, validated against
   an allow-list, with a rule-based fallback).
3. **Writer agent** - drafts the customer email (LLM-generated, or template fallback).
4. **Guardrail agent** - auto-approves low-risk actions; flags amounts at/above the
   approval threshold, escalations, and retention offers as needs_approval.

Results land in `output/actions_log.csv`, email drafts in `output/outbox/`, and a summary
in `output/report.md`. A Streamlit dashboard visualises leaks, revenue at risk, expected
recovery, and the approval queue. The system never crashes without an LLM: if Ollama is
not running, every agent falls back to deterministic rules/templates.

## Tech stack

- **Python 3.10+**
- **Streamlit** - dashboard (`app.py`)
- **pandas** - data loading and detection rules
- **requests** - thin client for the local Ollama REST API
- **Ollama (optional)** - local LLM (default llama3.2); rule-based fallbacks cover every step

## Run locally

```bash
python -m venv venv && venv\Scripts\activate     # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
ollama pull llama3.2 && ollama serve             # optional; works without it
python data/generate_data.py
python main.py
streamlit run app.py
```

## Deploy on Streamlit Community Cloud

1. Push this repo to GitHub (branch `main`).
2. Go to share.streamlit.io, sign in with GitHub, and click **New app**.
3. Select this repository, branch `main`, main file path **`app.py`**, then **Deploy**.
   No secrets are required - the app runs on rule-based fallbacks.
4. Once live, paste the app URL into the **Live Demo** placeholder at the top of this README.

### Secrets (optional)

Settings are read from environment variables first, then Streamlit secrets (`st.secrets`),
then defaults - see `config.py`. To override the optional Ollama endpoint on Streamlit
Cloud, add under **App settings -> Secrets** in the Streamlit Cloud UI:

```toml
OLLAMA_URL = "https://your-ollama-endpoint"
OLLAMA_MODEL = "llama3.2"
```

Never commit a real `.streamlit/secrets.toml` to the repo.

### Try it in one click

Open the deployed app and click **Load Sample Data** in the sidebar. It generates the
sample dataset if needed, runs the full detection pipeline, and refreshes the dashboard.

## Architecture

Detect (pandas rules) -> Prioritize (expected value) -> Strategist agent (LLM, JSON) ->
Writer agent (LLM) -> Guardrail agent (policy) -> Act (outbox) -> Report/Dashboard

## Screenshots

### Dashboard
![Dashboard](screenshots/dashboard.png)

### Agent run in terminal
![Terminal run](screenshots/terminal-run.png)

### Generated report
![Report](screenshots/report.png)
