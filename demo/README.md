# Sentinel AI — Streamlit Demo

Interactive UI for the multi-agent stress detection pipeline.

## Run

```bash
# From project root
streamlit run demo/app.py
```

Opens at http://localhost:8501.

## Prerequisites

1. **DeBERTa checkpoint** at `../models/deberta_finetuned/` — produce via `notebooks/03_deberta_finetune.ipynb`.
2. **`.env`** at project root with `ANTHROPIC_API_KEY` (required if a post's Screener confidence falls below the escalation threshold and the Adversarial Agent is called).
3. **Python deps** installed: `pip install -r ../requirements.txt`

## Features

- **Paste any post** and hit Analyze — the app walks through the Screener → (optional Adversarial) → Judge pipeline and shows every intermediate decision.
- **Escalation threshold slider** in the sidebar — dial it live to see how threshold affects which posts get LLM review.
- **Three sample posts** you can click: clearly stressed, neutral, and masked-distress (sarcastic farewell).
- **Full audit trail** — expandable JSON view shows every agent's output for debugging / defending decisions.

## For the classroom presentation

Leave the app running on `localhost:8501`, project from laptop. Sample script:

1. Paste the "clearly stressed" example → Screener nails it, no LLM call, fast.
2. Paste the "neutral" example → Screener nails it, no LLM call.
3. Paste the "masked distress" example → Screener probably hedges with low confidence, Adversarial catches the sarcastic farewell, Judge agrees with Adversarial. Final label flips from the Screener's guess.
4. Slide the threshold up to 0.90 on the same masked post → Adversarial doesn't fire, Screener's wrong guess wins. Shows the trade-off.

This is a better demo than a static Kaggle leaderboard screenshot.

## Optional: public deployment

Streamlit Community Cloud (free) — connect your GitHub repo and deploy in ~2 clicks:

1. [share.streamlit.io](https://share.streamlit.io) → New app
2. Repo: `Harshxth/Sentinel-AI`
3. Branch: `main`
4. Main file: `demo/app.py`
5. Add secrets (ANTHROPIC_API_KEY) in the Streamlit dashboard
6. Done — your URL: `https://harshxth-sentinel-ai.streamlit.app`

Skip if you're demoing locally — not required by the rubric.
