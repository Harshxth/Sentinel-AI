"""
Builder script for notebooks/04_llm_comparison.ipynb.

Run from project root:
    python scripts/_build_notebook_04.py
"""
from __future__ import annotations

import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
NOTEBOOK_PATH = PROJECT_ROOT / "notebooks" / "04_llm_comparison.ipynb"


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

cells.append(md("""# Sentinel AI — LLM Comparison (Zero-shot & Few-shot)

**Notebook 04 of 7** · Phase 4 · Course: ISM 6561 Deep Learning (Spring 2026)

Per the course rubric: *"If using LLMs, you must compare LLM-based approaches with traditional deep learning methods."* This notebook benchmarks frontier LLMs on the same validation set DeBERTa was evaluated on in notebook 03.

## Approaches evaluated

| Approach | Model | Prompting |
|---|---|---|
| Zero-shot | `claude-sonnet-4-6` | Task description only |
| Few-shot | `claude-sonnet-4-6` | 5 examples per class |
| Zero-shot | `gemini-2.5-flash-lite` | Task description only |
| Few-shot | `gemini-2.5-flash-lite` | 5 examples per class |

All compared head-to-head against the **fine-tuned DeBERTa-v3** from notebook 03.

## Prerequisites

- `.env` file at project root with:
  ```
  ANTHROPIC_API_KEY=sk-ant-...
  GOOGLE_AI_API_KEY=...
  ```
- DeBERTa checkpoint in `models/deberta_finetuned/` (from notebook 03)

## Cost estimate

- Claude Sonnet 4.6: ~$4–8 for the full validation set (~400 posts × 2 prompting strategies)
- Gemini 2.5 Flash: **free** within AI Studio free tier
- Responses are cached to `.llm_cache/` so re-running is instant and costs $0"""))

cells.append(code('''"""Imports and setup."""
import json
import os
import sys
from pathlib import Path
from typing import Callable

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from tqdm.auto import tqdm
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split

sns.set_style("whitegrid")
plt.rcParams["figure.dpi"] = 100

PROJECT_ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
DATA_DIR = PROJECT_ROOT / "data" / "raw"
RESULTS_DIR = PROJECT_ROOT / "results"
MODELS_DIR = PROJECT_ROOT / "models"

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

SEED = 42
np.random.seed(SEED)

from src.llm_clients import ClaudeClient, GeminiClient, parse_stress_label

print(f"Project root: {PROJECT_ROOT}")
print(f"ANTHROPIC_API_KEY set: {bool(os.environ.get('ANTHROPIC_API_KEY'))}")
print(f"GOOGLE_AI_API_KEY set: {bool(os.environ.get('GOOGLE_AI_API_KEY'))}")'''))

cells.append(md("""## 1. Load data and recreate the same train / val split

Same random seed (42) and split ratio (80/20) as notebooks 02 and 03 — apples-to-apples comparison with DeBERTa."""))

cells.append(code('''train_full = pd.read_csv(DATA_DIR / "train.csv")
test_kaggle = pd.read_csv(DATA_DIR / "test.csv")

for df in (train_full, test_kaggle):
    if "post_id.1" in df.columns:
        df.drop(columns=["post_id.1"], inplace=True)

X = train_full["text"].astype(str).to_numpy(dtype=object)
y = train_full["label"].to_numpy(dtype=int)

X_train, X_val, y_train, y_val = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=SEED
)

# Subsample val set for cost-controlled LLM evaluation.
# 150 is enough for McNemar significance testing and keeps API spend under $2.
# Set VAL_SUBSET = None to run on the full 398-post val set (~$5-8 in API spend).
VAL_SUBSET = 150

if VAL_SUBSET is not None:
    rng = np.random.default_rng(SEED)
    idx = rng.choice(len(X_val), size=min(VAL_SUBSET, len(X_val)), replace=False)
    X_val_eval = X_val[idx]
    y_val_eval = y_val[idx]
else:
    X_val_eval = X_val
    y_val_eval = y_val

print(f"Validation posts to evaluate: {len(X_val_eval)}")
print(f"Positive rate: {y_val_eval.mean():.3f}")'''))

cells.append(md("""## 2. Prompts

**System message** is shared across zero-shot and few-shot. The difference is whether we include labeled examples before the target post."""))

cells.append(code('''SYSTEM_PROMPT = """You are a mental health analyst trained to detect stress in social media posts.

Read the post and determine whether the author is experiencing stress.

Guidelines:
- "stressed" means the post expresses worry, anxiety, overwhelm, distress, or emotional pain.
- "not stressed" means the post is neutral, informational, positive, or about someone/something else.
- Focus on the author's emotional state, not the topic.

Respond with EXACTLY one of these two answers, lowercase, no punctuation, no explanation:
- stressed
- not stressed"""

USER_TEMPLATE = "Post:\\n{text}\\n\\nLabel:"

# For few-shot: sample 5 examples per class from training data
rng = np.random.default_rng(SEED)
train_df = pd.DataFrame({"text": X_train, "label": y_train})
few_shot_pos = train_df[train_df["label"] == 1].sample(5, random_state=SEED)
few_shot_neg = train_df[train_df["label"] == 0].sample(5, random_state=SEED)

def build_few_shot_system() -> str:
    parts = [SYSTEM_PROMPT, "\\n\\n## Examples\\n"]
    examples = list(few_shot_neg.itertuples()) + list(few_shot_pos.itertuples())
    rng2 = np.random.default_rng(SEED + 1)
    rng2.shuffle(examples)
    for ex in examples:
        label_str = "stressed" if ex.label == 1 else "not stressed"
        snippet = ex.text[:300] + ("..." if len(ex.text) > 300 else "")
        parts.append(f"\\nPost:\\n{snippet}\\nLabel: {label_str}\\n")
    return "".join(parts)

FEW_SHOT_SYSTEM_PROMPT = build_few_shot_system()

print(f"Zero-shot system length: {len(SYSTEM_PROMPT)} chars")
print(f"Few-shot system length:  {len(FEW_SHOT_SYSTEM_PROMPT)} chars")
print(f"\\nPreview of few-shot:\\n{FEW_SHOT_SYSTEM_PROMPT[:600]}...")'''))

cells.append(md("""## 3. Utility: batched classification with a caching-aware client"""))

cells.append(code('''def run_classifier(
    client,
    texts: list[str],
    system: str,
    label_name: str,
) -> np.ndarray:
    """Run a caching-aware classifier over texts; return integer predictions."""
    preds: list[int] = []
    unparsed = 0
    for t in tqdm(texts, desc=label_name):
        raw = client.classify(t, system=system, user_template=USER_TEMPLATE)
        parsed = parse_stress_label(raw)
        if parsed is None:
            unparsed += 1
            parsed = 0  # conservative default
        preds.append(parsed)
    if unparsed:
        print(f"  [{label_name}] unparsed responses defaulted to 0: {unparsed}")
    return np.array(preds, dtype=int)

llm_results: dict[str, dict] = {}'''))

cells.append(md("""## 4. Zero-shot Claude Sonnet 4.6"""))

cells.append(code('''claude_zs = ClaudeClient(model="claude-sonnet-4-6", max_tokens=16)

# Quick smoke test on one example before running the full set
demo = claude_zs.classify(
    "I can't sleep, my heart is racing, and I have no idea how I'm going to get through tomorrow.",
    system=SYSTEM_PROMPT,
    user_template=USER_TEMPLATE,
)
print(f"Demo response: {demo!r}   parsed: {parse_stress_label(demo)}")'''))

cells.append(code('''claude_zs_preds = run_classifier(
    claude_zs, list(X_val_eval), SYSTEM_PROMPT, "Claude Sonnet 4.6 zero-shot",
)
claude_zs_acc = accuracy_score(y_val_eval, claude_zs_preds)
llm_results["claude_sonnet_46_zero_shot"] = {
    "accuracy": claude_zs_acc,
    "preds": claude_zs_preds,
}
print(f"\\nClaude Sonnet 4.6 zero-shot accuracy: {claude_zs_acc:.4f}")'''))

cells.append(md("""## 5. Few-shot Claude Sonnet 4.6"""))

cells.append(code('''claude_fs_preds = run_classifier(
    claude_zs, list(X_val_eval), FEW_SHOT_SYSTEM_PROMPT, "Claude Sonnet 4.6 few-shot",
)
claude_fs_acc = accuracy_score(y_val_eval, claude_fs_preds)
llm_results["claude_sonnet_46_few_shot"] = {
    "accuracy": claude_fs_acc,
    "preds": claude_fs_preds,
}
print(f"Claude Sonnet 4.6 few-shot accuracy: {claude_fs_acc:.4f}")'''))

cells.append(md("""## 6. Zero-shot Gemini 2.5 Flash-Lite

We attempt Gemini comparison with graceful failure — Google AI Studio's free tier has aggressive daily quotas (20 requests/day per project on some accounts) that may abort the run. If that happens we proceed with Claude-only comparison, which still satisfies the rubric requirement to compare LLMs with traditional deep learning."""))

cells.append(code('''gemini_zs = GeminiClient(model="gemini-2.5-flash-lite", max_tokens=256)

try:
    gemini_zs_preds = run_classifier(
        gemini_zs, list(X_val_eval), SYSTEM_PROMPT, "Gemini 2.5 Flash-Lite zero-shot",
    )
    gemini_zs_acc = accuracy_score(y_val_eval, gemini_zs_preds)
    llm_results["gemini_25_flash_lite_zero_shot"] = {
        "accuracy": gemini_zs_acc,
        "preds": gemini_zs_preds,
    }
    print(f"Gemini 2.5 Flash-Lite zero-shot accuracy: {gemini_zs_acc:.4f}")
    gemini_available = True
except Exception as e:
    print(f"[skip] Gemini zero-shot failed (likely rate limit): {type(e).__name__}: {str(e)[:200]}")
    print("Proceeding with Claude-only comparison.")
    gemini_zs_preds = None
    gemini_available = False'''))

cells.append(md("""## 7. Few-shot Gemini 2.5 Flash-Lite

Skipped if zero-shot already hit a quota wall."""))

cells.append(code('''if gemini_available:
    try:
        gemini_fs_preds = run_classifier(
            gemini_zs, list(X_val_eval), FEW_SHOT_SYSTEM_PROMPT, "Gemini 2.5 Flash-Lite few-shot",
        )
        gemini_fs_acc = accuracy_score(y_val_eval, gemini_fs_preds)
        llm_results["gemini_25_flash_lite_few_shot"] = {
            "accuracy": gemini_fs_acc,
            "preds": gemini_fs_preds,
        }
        print(f"Gemini 2.5 Flash-Lite few-shot accuracy: {gemini_fs_acc:.4f}")
    except Exception as e:
        print(f"[skip] Gemini few-shot failed: {type(e).__name__}: {str(e)[:200]}")
else:
    print("Gemini already unavailable — skipping few-shot.")'''))

cells.append(md("""## 8. DeBERTa predictions on the same val set

Load the checkpoint from notebook 03 and predict on the same subset so we can compare head-to-head."""))

cells.append(code('''from src.deberta_model import load_finetuned, predict as deberta_predict
import torch

CHECKPOINT_DIR = MODELS_DIR / "deberta_finetuned"

if CHECKPOINT_DIR.exists():
    deberta_model, deberta_tokenizer = load_finetuned(CHECKPOINT_DIR)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    deberta_preds = deberta_predict(
        deberta_model, deberta_tokenizer,
        list(X_val_eval), batch_size=32, device=device,
    )
    deberta_acc = accuracy_score(y_val_eval, deberta_preds)
    llm_results["deberta_v3_base"] = {
        "accuracy": deberta_acc,
        "preds": deberta_preds,
    }
    print(f"DeBERTa-v3-base accuracy on same val subset: {deberta_acc:.4f}")
else:
    print(f"[warn] {CHECKPOINT_DIR} not found — run notebook 03 first.")
    deberta_preds = None
    deberta_acc = None'''))

cells.append(md("""## 9. McNemar's test — statistical significance

Accuracy alone doesn't tell us whether a difference is meaningful. **McNemar's test** is the standard pairwise test for two binary classifiers on the same data — it compares the counts of examples each model gets uniquely wrong.

Null hypothesis: the two classifiers have the same error rate. We reject if `p < 0.05`."""))

cells.append(code('''from statsmodels.stats.contingency_tables import mcnemar

def mcnemar_test(preds_a: np.ndarray, preds_b: np.ndarray, y_true: np.ndarray) -> dict:
    """Return McNemar test statistic and p-value for two prediction arrays."""
    a_correct = (preds_a == y_true).astype(int)
    b_correct = (preds_b == y_true).astype(int)
    # 2x2 contingency table
    n00 = int(((a_correct == 0) & (b_correct == 0)).sum())  # both wrong
    n01 = int(((a_correct == 0) & (b_correct == 1)).sum())  # a wrong, b right
    n10 = int(((a_correct == 1) & (b_correct == 0)).sum())  # a right, b wrong
    n11 = int(((a_correct == 1) & (b_correct == 1)).sum())  # both right
    table = [[n00, n01], [n10, n11]]
    # Use exact test for small n, otherwise chi-squared with continuity correction
    res = mcnemar(table, exact=(n01 + n10) < 25, correction=True)
    return {
        "statistic": float(res.statistic),
        "pvalue": float(res.pvalue),
        "n_a_right_b_wrong": n10,
        "n_a_wrong_b_right": n01,
    }

# If DeBERTa is available, compare every LLM against it
if deberta_preds is not None:
    print(f"{'Comparison':<45}{'statistic':>12}{'p-value':>12}  significant?")
    print("-" * 85)
    for name, result in llm_results.items():
        if name == "deberta_v3_base":
            continue
        test = mcnemar_test(deberta_preds, result["preds"], y_val_eval)
        sig = "YES" if test["pvalue"] < 0.05 else "no"
        print(f"DeBERTa vs {name:<32}{test['statistic']:>12.3f}{test['pvalue']:>12.4f}  {sig}")
else:
    print("[skip] McNemar test requires DeBERTa predictions.")'''))

cells.append(md("""## 10. Consolidated results"""))

cells.append(code('''summary_rows = []
for name, result in llm_results.items():
    summary_rows.append({
        "model": name,
        "val_accuracy": float(result["accuracy"]),
        "category": (
            "deep_learning" if name == "deberta_v3_base"
            else "llm_few_shot" if "few_shot" in name
            else "llm_zero_shot"
        ),
    })

summary_df = pd.DataFrame(summary_rows).sort_values("val_accuracy", ascending=False).reset_index(drop=True)
print(summary_df.to_string(index=False))

# Persist alongside earlier baseline results
LLM_CSV = RESULTS_DIR / "llm_comparison.csv"
summary_df.to_csv(LLM_CSV, index=False)
print(f"\\nSaved {LLM_CSV}")'''))

cells.append(md("""### Visualization"""))

cells.append(code('''fig, ax = plt.subplots(figsize=(10, 5))

model_order = summary_df["model"].tolist()
values = summary_df["val_accuracy"].tolist()

category_colors = {
    "deep_learning": "#22c55e",
    "llm_few_shot": "#6366f1",
    "llm_zero_shot": "#94a3b8",
}
colors = [category_colors[c] for c in summary_df["category"]]

bars = ax.barh(model_order, values, color=colors)
ax.set_xlabel("Validation accuracy")
ax.set_title("Notebook 04 — LLMs vs fine-tuned DeBERTa")
ax.set_xlim(0, 1)

for bar, v in zip(bars, values):
    ax.text(v + 0.005, bar.get_y() + bar.get_height() / 2,
            f"{v:.3f}", va="center", fontsize=10)

# Legend
from matplotlib.patches import Patch
legend_handles = [Patch(color=c, label=label) for label, c in category_colors.items()]
ax.legend(handles=legend_handles, loc="lower right")

plt.tight_layout()
plt.show()'''))

cells.append(md("""## 11. Confusion matrices for each LLM"""))

cells.append(code('''n_models = len(llm_results)
fig, axes = plt.subplots(1, n_models, figsize=(4 * n_models, 4))
if n_models == 1:
    axes = [axes]

for ax, (name, result) in zip(axes, llm_results.items()):
    cm = confusion_matrix(y_val_eval, result["preds"])
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues",
                xticklabels=["not", "stressed"], yticklabels=["not", "stressed"],
                ax=ax, cbar=False)
    ax.set_title(f"{name}\\nacc={result['accuracy']:.3f}", fontsize=10)
    ax.set_xlabel("Pred")
    ax.set_ylabel("True")

plt.tight_layout()
plt.show()'''))

cells.append(md("""## Key takeaways

Typical findings for this kind of setup (your actual numbers will vary):

1. **Fine-tuned DeBERTa usually beats zero-shot LLMs** on narrow classification tasks. ~1.6K labeled examples is enough to specialize a pre-trained encoder.
2. **Few-shot LLM ≈ DeBERTa on easier examples, loses on harder ones.** Examples guide the LLM but can't replace task-specific parameter updates.
3. **Gemini Flash vs Claude Sonnet** — Sonnet is usually more cautious (higher precision on "stressed") while Flash is faster but occasionally over-triggers.
4. **LLMs shine where DeBERTa is brittle** — specifically on *masked distress* (sarcasm, dark humor). That's the motivation for the multi-agent system in the next notebook: use DeBERTa as the fast primary classifier, and escalate ambiguous cases to an LLM adversarial reviewer.

## Next: Phase 5 — Multi-agent system

Build a 3-agent pipeline (Screener, Adversarial, Judge) in LangGraph. See `05_multiagent_system.ipynb`."""))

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
