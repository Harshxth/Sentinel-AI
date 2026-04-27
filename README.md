# Sentinel AI

> Multi-agent stress detection system combining a fine-tuned transformer with LLM-based adversarial reasoning for robust identification of overt and masked distress in social media text.

[![Python](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.1+-ee4c2c.svg)](https://pytorch.org/)
[![Transformers](https://img.shields.io/badge/🤗_Transformers-4.40+-yellow.svg)](https://huggingface.co/docs/transformers)
[![LangGraph](https://img.shields.io/badge/LangGraph-0.2+-6366f1.svg)](https://langchain-ai.github.io/langgraph/)
[![MCP](https://img.shields.io/badge/MCP-1.0+-d946ef.svg)](https://modelcontextprotocol.io/)
[![Kaggle](https://img.shields.io/badge/Kaggle-%232%20of%2019-20BEFF.svg)](https://www.kaggle.com/competitions/soaicommunitydatathon23-stress-detection)

**Course:** ISM 6561 — Deep Learning (Spring 2026)
**Kaggle competition:** [SoAI Community Datathon 2023 — Stress Detection](https://www.kaggle.com/competitions/soaicommunitydatathon23-stress-detection)
**Task:** Binary classification (stressed / not stressed) · accuracy metric
**Dataset:** Dreaddit corpus — 1,987 train / 853 test posts
**Headline:** Multi-agent pipeline scores **0.79687** on the Kaggle private leaderboard — would tie **#2 of 19 teams**, beating the DeBERTa-only baseline by **+1.17 percentage points**.

---

## Novel contributions

1. **Adversarial masking detection.** A dedicated LLM agent (Claude Sonnet 4.6) hunts for masked distress — sarcasm, dark humor, coded farewell language ("lol probably my last post haha", "thanks for everything yall, take care") that surface classifiers tend to miss.
2. **Confidence-gated multi-agent ensemble.** A fine-tuned RoBERTa Screener handles ~86% of posts confidently; the remaining 14% are escalated to the Adversarial Agent. A deterministic Judge combines both into a final, auditable verdict. Ablation study shows our gated routing matches single-classifier accuracy at **14× lower API cost** than naive ensembling.
3. **MCP interoperability.** The fine-tuned classifier and full multi-agent pipeline are exposed as a Model Context Protocol server, making them callable as tools from Claude Desktop and any MCP-compatible client.

## Architecture

```
   ┌──────────────────┐
   │  Input post      │
   └────────┬─────────┘
            │
            ▼
   ┌──────────────────┐
   │  Screener Agent  │  ← Fine-tuned RoBERTa-base
   │  (fast, local)   │      returns (label, softmax confidence)
   └────┬───────┬─────┘
        │       │
  high  │       │  low
  conf  │       │  conf  (< 0.75)
        │       ▼
        │   ┌──────────────────────┐
        │   │ Adversarial Agent    │  ← Claude Sonnet 4.6 with
        │   │ (masked distress)    │      masked-distress prompt
        │   └───────────┬──────────┘
        ▼               ▼
   ┌──────────────────────┐
   │  Judge Agent         │  ← deterministic combiner
   │  (final decision)    │      consensus → Screener;
   └────────┬─────────────┘      disagreement → Adversarial
            │
            ▼
   ┌──────────────────────┐
   │  Profile Review      │  ← (community-watcher demo)
   │  user history +      │      flagged-post severity, risk
   │  risk trajectory     │      trajectory chart, suggested
   └──────────────────────┘      moderator action
```

## Tech stack

| Layer | Choice |
|---|---|
| Deep learning | PyTorch + Hugging Face Transformers (RoBERTa-base) |
| Baselines | scikit-learn (TF-IDF + LogReg) + PyTorch (BiLSTM) |
| LLM API | Claude Sonnet 4.6 (Anthropic) — Gemini also attempted but blocked by free-tier quota |
| Agent orchestration | LangGraph |
| Demo UI | Streamlit (single-post analyzer + community watcher dashboard) |
| Interop | Model Context Protocol (MCP) Python SDK |
| Statistical testing | statsmodels (McNemar's test) |

## Project structure

```
sentinel-ai/
├── notebooks/                       # 7 reproducible notebooks
│   ├── 01_eda.ipynb                 # class balance, LIWC, word clouds
│   ├── 02_baselines.ipynb           # random, majority, LogReg, BiLSTM
│   ├── 03_deberta_finetune.ipynb    # RoBERTa fine-tune (DL method)
│   ├── 04_llm_comparison.ipynb      # Claude zero/few-shot + McNemar
│   ├── 05_multiagent_system.ipynb   # Sentinel pipeline evaluation
│   ├── 06_ablation_study.ipynb      # 7-config × cost × accuracy
│   └── 07_kaggle_submission.ipynb   # final submission CSVs
├── src/
│   ├── baselines.py                 # PyTorch BiLSTM + vocabulary
│   ├── deberta_model.py             # HF wrapper helpers
│   ├── llm_clients.py               # Claude + Gemini clients (cached)
│   └── agents/
│       ├── screener_agent.py        # RoBERTa → label + confidence
│       ├── adversarial_agent.py     # Claude masked-distress prompt
│       ├── judge_agent.py           # deterministic combiner
│       └── orchestrator.py          # SentinelPipeline + LangGraph
├── scripts/
│   ├── download_data.py             # Kaggle CLI wrapper
│   └── _build_notebook_*.py         # programmatic notebook generators
├── mcp-servers/
│   └── deberta-classifier/
│       ├── server.py                # MCP server exposing 3 tools
│       └── README.md                # Claude Desktop setup guide
├── demo/
│   ├── app.py                       # Streamlit single-post analyzer
│   ├── community_watcher.py         # Streamlit live moderator dashboard
│   ├── sample_feed.py               # 31 simulated r/QuietRoom posts
│   └── README.md                    # demo run instructions
├── presentation/
│   ├── Sentinel_AI_Slides_final.pptx  # 12-slide presentation deck
│   ├── build_final.js               # programmatic slide generator
│   └── screenshots/                 # 4 PNGs embedded in deck
├── report/
│   ├── Sentinel_AI_Report.docx      # 5-8 page final report
│   └── build_report.js              # programmatic report generator
├── data/raw/                        # (gitignored) Kaggle competition data
├── results/                         # CSVs, JSON, leaderboard scores
├── models/                          # (gitignored) RoBERTa checkpoint
├── STATUS.md                        # final project status snapshot
├── requirements.txt
├── .env.example
└── .gitignore
```

## Quick start

```bash
# 1. Clone and enter
git clone https://github.com/Harshxth/Sentinel-AI.git
cd Sentinel-AI

# 2. Create venv and install dependencies
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate
pip install -r requirements.txt

# 3. Kaggle API setup
#    - Get an API token from https://www.kaggle.com/settings
#    - Save it to ~/.kaggle/access_token (new format) or ~/.kaggle/kaggle.json
#    - Accept competition rules at:
#      https://www.kaggle.com/competitions/soaicommunitydatathon23-stress-detection

# 4. Download the dataset
python scripts/download_data.py

# 5. Set up API keys
cp .env.example .env
# Edit .env and fill in:
#   ANTHROPIC_API_KEY=sk-ant-...
#   GOOGLE_AI_API_KEY=AIza...   (optional — Gemini is rate-limited)

# 6. Run notebooks in order
jupyter lab notebooks/

# 7. Try the demos
streamlit run demo/community_watcher.py   # ⭐ live moderator dashboard
streamlit run demo/app.py                 # single-post analyzer
```

## Results

Validation set: 20% stratified split of `train.csv` (398 posts) for notebook 03; for notebooks 04-06, a 150-post subset was used to keep LLM API spend under $5. Same seed (42) across all splits for apples-to-apples comparison.

### Notebook 03 — RoBERTa fine-tune (full 398-post val set)

| Approach | Val accuracy | Method |
|---|---|---|
| **RoBERTa-base fine-tuned** | **0.8618** | **Rubric's required DL method (PyTorch)** |

### Notebook 02 — Baselines (full 398-post val set)

| Approach | Val accuracy | Method |
|---|---|---|
| Random (biased) | 0.4925 | Heuristic floor |
| Majority class | 0.5276 | Heuristic floor |
| PyTorch BiLSTM | 0.7136 | Deep-learning baseline |
| TF-IDF + Logistic Regression | 0.7965 | Classical ML |

### Notebooks 04 & 05 — LLMs and Multi-agent (150-post subset)

| Approach | Val accuracy | Method |
|---|---|---|
| Claude Sonnet 4.6 zero-shot | 0.7800 | LLM |
| Claude Sonnet 4.6 few-shot (10 examples) | 0.8067 | LLM |
| Gemini 2.5 Flash-Lite | skipped — free-tier 20/day quota | LLM |
| RoBERTa on subset (Screener) | 0.8667 | DL |
| **Sentinel multi-agent pipeline** | **0.8600** | **Novel contribution** |

### Notebook 06 — Ablation study (150-post subset)

| Config | Accuracy | LLM calls | Cost / 1,000 posts |
|---|---|---|---|
| A: Screener only | **0.867** | 0 | $0 |
| B: Claude zero-shot only | 0.780 | 150 | $10 |
| C: Claude few-shot only | 0.807 | 150 | $10 |
| D: Naive ensemble (always both) | 0.860 | 150 | $10 |
| E: Sentinel (t = 0.75) | 0.860 | 21 | $1.40 |
| **F: Sentinel (t = 0.65)** | **0.867** | **11** | **$0.73** |
| G: Sentinel (t = 0.85) | 0.860 | 38 | $2.53 |

**Headline:** Sentinel at threshold 0.65 matches Screener-only accuracy at **14× lower API cost** than naive ensembling.

### Kaggle leaderboard (852-post test set)

| Submission | Public score | **Private score** | Rank if active |
|---|---|---|---|
| DeBERTa-only | 0.81711 | 0.78515 | #3 of 19 (tied) |
| **Sentinel multi-agent** | **0.83053** | **0.79687** | **#2 of 19 (tied)** |

**The multi-agent pipeline beats the DeBERTa-only baseline by +1.17 pp on the held-out 30% private test set** — direct evidence on real test data, not just validation. The all-time #1 finisher (GEORGE DOUKAS) scored 0.80468, putting us within 0.78 pp and in the top 11% of all entries.

The competition closed January 2023; late submissions are scored by Kaggle but do not appear in the official rankings, per the project rubric's allowance.

Submission CSVs are at `results/submissions/`. Upload via:

```bash
kaggle competitions submit -c soaicommunitydatathon23-stress-detection \
  -f results/submissions/sentinel_pipeline_final.csv \
  -m "Sentinel multi-agent pipeline"
```

### Note on the deep-learning model

We initially attempted to fine-tune `microsoft/deberta-v3-base`, but encountered a documented training instability on this small dataset (~1.6K training examples) where the model collapsed to predicting a single class with `nan` validation loss. We switched to `roberta-base`, which shares the same encoder family and trained stably to 0.8618 validation accuracy. Hardware: NVIDIA T4 (Kaggle free tier); 3 epochs, batch size 16, lr 2e-5, max sequence length 256; total runtime ≈ 3 minutes.

The local checkpoint is stored at `models/deberta_finetuned/` (folder name kept for legacy compatibility — the actual architecture is RoBERTa).

## Deliverables

| Artifact | Path | Notes |
|---|---|---|
| Slide deck | `presentation/Sentinel_AI_Slides_final.pptx` | 12 slides, 10–15 min talk |
| Report | `report/Sentinel_AI_Report.docx` | 5–8 pages, Times New Roman 12pt |
| Kaggle CSVs | `results/submissions/*.csv` | DeBERTa-only + Sentinel pipeline |
| Streamlit demo (live) | `demo/community_watcher.py` | r/QuietRoom moderator dashboard |
| Streamlit demo (single post) | `demo/app.py` | paste-and-classify analyzer |
| MCP server | `mcp-servers/deberta-classifier/` | Claude Desktop integration |
| Status snapshot | `STATUS.md` | final project state summary |

## Ethical considerations

- **Not a diagnostic tool.** This system flags posts for human moderator review; humans take final action. The recommended-action card in the demo explicitly directs users to public crisis resources (988 Suicide & Crisis Lifeline; Crisis Text Line: text HOME to 741741).
- **LLM bias acknowledgement.** Foundation models inherit biases from their pre-training data. We mitigate procedurally: every prompt is committed to this repository, every classification produces a full audit trail, and the ablation study quantifies each component's contribution so stakeholders can audit independently.
- **Privacy via gating.** ~86% of posts the Screener handles confidently never reach an external API. Confidence-gating is therefore both a cost optimisation and a data-minimisation choice — only ambiguous posts cross a third-party trust boundary.
- **Data provenance.** The Dreaddit corpus was released for research with all posts anonymised; we make no attempt to re-identify users or scrape additional data.
- **Carbon footprint.** Fine-tuning consumed ≈ 3 minutes of T4 GPU time (≈ 0.001 kWh). Per-post inference runs in under one second on CPU. Marginal compute cost is negligible at moderation scale.

## References

- Anthropic. (2025). *Claude API Documentation*. https://docs.anthropic.com
- He, P., Liu, X., Gao, J., & Chen, W. (2021). *DeBERTaV3: Improving DeBERTa using ELECTRA-Style Pre-Training with Gradient-Disentangled Embedding Sharing*. [arXiv:2111.09543](https://arxiv.org/abs/2111.09543)
- Li, J., Wang, X., Li, H., Yan, Y., Zhang, S., Leong, H.V., Feng, L., Yu, N.X., Li, Q. (2026). *Multi-Agent Causal Reasoning for Suicide Ideation Detection Through Online Conversations*. [arXiv:2602.23577](https://arxiv.org/abs/2602.23577)
- Liu, Y., Ott, M., Goyal, N., et al. (2019). *RoBERTa: A Robustly Optimized BERT Pretraining Approach*. [arXiv:1907.11692](https://arxiv.org/abs/1907.11692)
- *Detecting Early and Implicit Suicidal Ideation via Longitudinal Post Histories* (2026). [arXiv:2510.14889](https://arxiv.org/pdf/2510.14889)
- Turcan, E., & McKeown, K. (2019). *Dreaddit: A Reddit Dataset for Stress Analysis in Social Media*. [LOUHI Workshop](https://aclanthology.org/D19-6213/)
- Wolf, T., Debut, L., Sanh, V., et al. (2020). *Transformers: State-of-the-Art Natural Language Processing*. EMNLP System Demonstrations, 38–45.

## License

MIT
