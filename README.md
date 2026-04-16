# Sentinel AI

> Multi-agent stress detection system combining fine-tuned transformers with LLM-based adversarial reasoning for robust identification of overt and masked distress in social media text.

**Course:** ISM 6561 — Deep Learning (Spring 2026)
**Kaggle competition:** [SoAI Community Datathon 2023 — Stress Detection](https://www.kaggle.com/competitions/soaicommunitydatathon23-stress-detection)
**Task:** Binary classification (stressed / not stressed)
**Metric:** Accuracy
**Dataset size:** ~1,987 train / ~853 test posts

---

## Novel contributions

1. **Adversarial masking detection.** A dedicated LLM agent hunts for masked distress signals — sarcasm, dark humor, coded language ("lol it's fine", "not like it matters anyway").
2. **Multi-agent ensemble.** Screener (fine-tuned DeBERTa) → Adversarial (LLM) → Judge (combiner) pipeline with measurable per-agent contribution via ablation.
3. **MCP interoperability.** The fine-tuned classifier is exposed as a Model Context Protocol server, making it callable from Claude Desktop and any MCP-compatible client.

## Tech stack

| Layer | Choice |
|---|---|
| Deep learning | PyTorch + Hugging Face Transformers (DeBERTa-v3-base) |
| Baselines | scikit-learn (LogReg/TF-IDF) + PyTorch (BiLSTM) |
| LLM APIs | Claude Sonnet 4.6 (Anthropic), Gemini 2.5 Flash (Google AI Studio) |
| Agent orchestration | LangGraph |
| Demo | Streamlit |
| Interop | MCP Python SDK |

## Project structure

```
sentinel-ai/
├── notebooks/           # Jupyter notebooks (run in order 01 → 07)
├── src/                 # Reusable Python modules
│   └── agents/          # Multi-agent system components
├── scripts/             # Utility scripts (data download, etc.)
├── demo/                # Streamlit demo app
├── data/                # Raw + processed data (gitignored)
├── results/             # Model outputs, leaderboard screenshots
├── mcp-servers/         # MCP server exposing DeBERTa classifier
├── requirements.txt
├── .env.example
└── .gitignore
```

## Quick start

```bash
# 1. Create virtual environment
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set up Kaggle API credentials
#    Place kaggle.json in ~/.kaggle/ (download from kaggle.com/settings)
#    Then accept the competition rules on the Kaggle page.

# 4. Download competition data
python scripts/download_data.py

# 5. Copy env template and fill in API keys
cp .env.example .env
# Edit .env with your ANTHROPIC_API_KEY and GOOGLE_AI_API_KEY

# 6. Run notebooks in order
jupyter lab notebooks/
```

## Roadmap

- [x] **Phase 0** — Project scaffold
- [ ] **Phase 1** — Exploratory data analysis (`01_eda.ipynb`)
- [ ] **Phase 2** — Baselines: random, majority, logistic regression, PyTorch LSTM (`02_baselines.ipynb`)
- [ ] **Phase 3** — DeBERTa-v3 fine-tuning in PyTorch (`03_deberta_finetune.ipynb`)
- [ ] **Phase 4** — LLM zero-shot / few-shot comparison (`04_llm_comparison.ipynb`)
- [ ] **Phase 5** — Multi-agent system with LangGraph (`05_multiagent_system.ipynb`)
- [ ] **Phase 6** — Ablation study (`06_ablation_study.ipynb`)
- [ ] **Phase 7** — Final Kaggle submission, MCP server, Streamlit demo (`07_kaggle_submission.ipynb`)

## Ethical considerations

- **Not a diagnostic tool.** This is a research exercise, not a clinical instrument.
- **Data provenance.** All training data comes from a public Kaggle competition of anonymized posts.
- **Human oversight required.** In any real deployment scenario, automated stress detection must be paired with human review. This project is intended to augment — not replace — human moderators.
- **LLM bias disclosure.** LLM-based agents may carry biases from their pre-training data. All prompts are documented and an ablation study measures each component's contribution so stakeholders can audit behavior.

## References

- Li, J., Wang, X., Li, H., Yan, Y., Zhang, S., Leong, H.V., Feng, L., Yu, N.X., Li, Q. (2026). *Multi-Agent Causal Reasoning for Suicide Ideation Detection Through Online Conversations*. [arXiv:2602.23577](https://arxiv.org/abs/2602.23577)
- *Detecting Early and Implicit Suicidal Ideation via Longitudinal Post Histories* (2026). [arXiv:2510.14889](https://arxiv.org/pdf/2510.14889)

## License

MIT
