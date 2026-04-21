"""
Builder script for notebooks/06_ablation_study.ipynb.

Run from project root:
    python scripts/_build_notebook_06.py
"""
from __future__ import annotations

import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
NOTEBOOK_PATH = PROJECT_ROOT / "notebooks" / "06_ablation_study.ipynb"


def md(source: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": source}


def code(source: str) -> dict:
    return {
        "cell_type": "code",
        "metadata": {},
        "execution_count": None,
        "outputs": [],
        "source": source,
    }


cells: list[dict] = []

cells.append(md("""# Sentinel AI — Ablation Study

**Notebook 06 of 7** · Phase 6 · Course: ISM 6561 Deep Learning (Spring 2026)

Per the course rubric: *"Ablation studies: If using LLMs or multi-agent systems, show the impact of different components (e.g., with/without LLM, different prompting strategies, different agent configurations)."*

This notebook **quantifies the contribution of each component** in the Sentinel pipeline by comparing six configurations on the held-out validation set.

## Configurations evaluated

| ID | Name | Description |
|---|---|---|
| A | Screener only | Fine-tuned DeBERTa-v3-base alone |
| B | LLM zero-shot only | Claude Sonnet 4.6, no examples |
| C | LLM few-shot only | Claude Sonnet 4.6 with 10 examples |
| D | Naive ensemble | DeBERTa + LLM few-shot, majority vote (always calls both) |
| E | **Sentinel (threshold 0.75)** | Main pipeline — confidence-gated escalation |
| F | Sentinel (threshold 0.65) | More aggressive escalation |
| G | Sentinel (threshold 0.85) | More conservative escalation |

## How configurations reuse existing data

To keep this notebook fast and cheap, we **reuse precomputed predictions**:
- Screener (DeBERTa) predictions from the agent traces (notebook 05)
- LLM predictions from notebook 04's cached responses
- Threshold sweeps just re-apply the Judge policy to existing traces"""))

cells.append(code('''"""Imports."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import accuracy_score, confusion_matrix
from sklearn.model_selection import train_test_split

sns.set_style("whitegrid")
plt.rcParams["figure.dpi"] = 100

PROJECT_ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
DATA_DIR = PROJECT_ROOT / "data" / "raw"
RESULTS_DIR = PROJECT_ROOT / "results"

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

SEED = 42
np.random.seed(SEED)

print(f"Project root: {PROJECT_ROOT}")'''))

cells.append(md("""## 1. Load saved agent traces

The multi-agent notebook (05) saved complete traces for every validation post: Screener label + confidence, Adversarial decision (if called), and Judge's final verdict. We use those traces to reconstruct every configuration without re-running the pipeline."""))

cells.append(code('''TRACES_PATH = RESULTS_DIR / "agent_traces_val.json"

if not TRACES_PATH.exists():
    raise FileNotFoundError(
        f"{TRACES_PATH} not found. Run notebook 05 first."
    )

with open(TRACES_PATH, "r", encoding="utf-8") as f:
    traces_data = json.load(f)

y_true = np.array(traces_data["y_true"], dtype=int)
traces = traces_data["traces"]

# Extract the per-post information we need
screener_labels = np.array([t["screener"]["label"] for t in traces], dtype=int)
screener_confs = np.array([t["screener"]["confidence"] for t in traces], dtype=float)
adv_labels = np.array(
    [t["adversarial"]["label"] if t["adversarial"] else -1 for t in traces],
    dtype=int,
)
adv_was_called = np.array([t["adversarial"] is not None for t in traces], dtype=bool)
pipeline_final_labels = np.array([t["final"]["label"] for t in traces], dtype=int)

print(f"Loaded {len(traces)} traces")
print(f"Positive rate: {y_true.mean():.3f}")
print(f"Escalation rate (threshold={traces_data['escalation_threshold']}): {adv_was_called.mean():.2%}")'''))

cells.append(md("""## 2. Configuration A — Screener only (DeBERTa)

The baseline — what you'd get without any LLM augmentation."""))

cells.append(code('''config_results: dict[str, dict] = {}

A_acc = accuracy_score(y_true, screener_labels)
config_results["A: Screener only"] = {
    "accuracy": A_acc,
    "preds": screener_labels,
    "llm_calls": 0,
    "description": "Fine-tuned DeBERTa-v3-base, no LLM",
}
print(f"A: Screener only      accuracy = {A_acc:.4f}   LLM calls = 0")'''))

cells.append(md("""## 3. Configurations B & C — LLM only (zero-shot / few-shot)

Uses the cached predictions from notebook 04. If you haven't run notebook 04, these cells will note that and skip."""))

cells.append(code('''LLM_CSV = RESULTS_DIR / "llm_comparison.csv"

if LLM_CSV.exists():
    llm_df = pd.read_csv(LLM_CSV)
    print("Loaded LLM comparison results from notebook 04:")
    print(llm_df.to_string(index=False))

    # Reuse reported accuracies (these are on the same val split / subset).
    # NOTE: These are aggregate accuracies; per-post predictions are regenerated
    # via the cache when we rerun run_classifier elsewhere. For the ablation
    # table we compare aggregate numbers.
    zero_shot_row = llm_df[llm_df["model"].str.contains("zero_shot") & llm_df["model"].str.contains("claude")]
    few_shot_row = llm_df[llm_df["model"].str.contains("few_shot") & llm_df["model"].str.contains("claude")]

    if len(zero_shot_row):
        config_results["B: LLM zero-shot (Claude)"] = {
            "accuracy": float(zero_shot_row["val_accuracy"].iloc[0]),
            "preds": None,
            "llm_calls": len(traces),
            "description": "Claude Sonnet 4.6, zero-shot",
        }
    if len(few_shot_row):
        config_results["C: LLM few-shot (Claude)"] = {
            "accuracy": float(few_shot_row["val_accuracy"].iloc[0]),
            "preds": None,
            "llm_calls": len(traces),
            "description": "Claude Sonnet 4.6, 10 few-shot examples",
        }
else:
    print(f"[skip] {LLM_CSV} not found. Run notebook 04 first to populate B/C.")
'''))

cells.append(md("""## 4. Configuration E — Sentinel pipeline at threshold 0.75 (main)

This is what the traces already reflect."""))

cells.append(code('''E_acc = accuracy_score(y_true, pipeline_final_labels)
config_results["E: Sentinel (t=0.75)"] = {
    "accuracy": E_acc,
    "preds": pipeline_final_labels,
    "llm_calls": int(adv_was_called.sum()),
    "description": f"Confidence-gated escalation at 0.75",
}
print(f"E: Sentinel (t=0.75)  accuracy = {E_acc:.4f}   LLM calls = {adv_was_called.sum()}/{len(traces)}")'''))

cells.append(md("""## Interim comparison (end of commit 1 of this notebook)

Thresholds F/G and the naive ensemble D are added in the next commit."""))

cells.append(code('''interim = pd.DataFrame([
    {"config": name, "accuracy": info["accuracy"], "llm_calls": info["llm_calls"]}
    for name, info in config_results.items()
])
print(interim.to_string(index=False))'''))

notebook = {
    "cells": cells,
    "metadata": {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {
            "name": "python",
            "version": "3.11",
            "mimetype": "text/x-python",
            "codemirror_mode": {"name": "ipython", "version": 3},
            "pygments_lexer": "ipython3",
            "nbconvert_exporter": "python",
            "file_extension": ".py",
        },
    },
    "nbformat": 4,
    "nbformat_minor": 5,
}

NOTEBOOK_PATH.parent.mkdir(parents=True, exist_ok=True)
with open(NOTEBOOK_PATH, "w", encoding="utf-8") as f:
    json.dump(notebook, f, indent=1)

print(f"Wrote {NOTEBOOK_PATH}  ({len(cells)} cells)")
