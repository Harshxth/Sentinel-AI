"""
Builder script for notebooks/01_eda.ipynb.

Run from project root:
    python scripts/_build_notebook_01.py

Writes a fresh notebook each time — do NOT edit 01_eda.ipynb by hand,
edit this file and re-run instead.
"""
from __future__ import annotations

import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
NOTEBOOK_PATH = PROJECT_ROOT / "notebooks" / "01_eda.ipynb"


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

cells.append(md("""# Sentinel AI — Exploratory Data Analysis

**Notebook 01 of 7** · Phase 1 · Course: ISM 6561 Deep Learning (Spring 2026)

This notebook performs exploratory analysis of the [SoAI Community Datathon 2023 — Stress Detection](https://www.kaggle.com/competitions/soaicommunitydatathon23-stress-detection) dataset. The dataset is the **Dreaddit corpus** — Reddit posts from mental-health-related subreddits, labeled for stress (1) vs. non-stress (0).

## Goals

1. Understand class balance and dataset structure
2. Characterize text properties (length, vocabulary)
3. Examine per-subreddit distributions
4. Identify top LIWC lexical features correlated with stress
5. Inspect social metadata (karma, upvote ratio, comments)
6. Visualize distinctive vocabulary via word clouds
7. Save summary statistics for downstream notebooks

## Outputs

- Plots rendered inline
- Summary JSON written to `results/eda_summary.json`"""))

cells.append(code('''"""Imports and global settings."""
import json
import re
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from wordcloud import WordCloud, STOPWORDS

sns.set_style("whitegrid")
plt.rcParams["figure.dpi"] = 100

# Resolve project root whether notebook is run from notebooks/ or project root
PROJECT_ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
DATA_DIR = PROJECT_ROOT / "data" / "raw"
RESULTS_DIR = PROJECT_ROOT / "results"
RESULTS_DIR.mkdir(exist_ok=True)

print(f"Project root: {PROJECT_ROOT}")
print(f"Data dir:     {DATA_DIR}")'''))

cells.append(md("""## 1. Load data and clean columns

The raw `train.csv` has a duplicate column name `post_id` (appears twice). Pandas auto-renames the second occurrence to `post_id.1`, which is redundant with `id` and safe to drop."""))

cells.append(code('''train = pd.read_csv(DATA_DIR / "train.csv")
test = pd.read_csv(DATA_DIR / "test.csv")

# Drop duplicate post_id column (pandas renames second occurrence to post_id.1)
for df in (train, test):
    if "post_id.1" in df.columns:
        df.drop(columns=["post_id.1"], inplace=True)

print(f"train: {train.shape}")
print(f"test:  {test.shape}")
print(f"\\nFirst 10 columns: {list(train.columns[:10])}")'''))

cells.append(md("""## 2. Dataset overview

Group the ~120 columns by purpose so we can reason about them in chunks."""))

cells.append(code('''text_cols = ["post_id", "subreddit", "sentence_range", "text", "id", "label", "confidence"]
social_cols = [c for c in train.columns if c.startswith("social_")]
syntax_cols = [c for c in train.columns if c.startswith("syntax_")]
liwc_cols = [c for c in train.columns if c.startswith("lex_liwc_")]
dal_cols = [c for c in train.columns if c.startswith("lex_dal_")]
other_cols = [c for c in train.columns
              if c not in text_cols + social_cols + syntax_cols + liwc_cols + dal_cols]

print(f"Text/meta columns:  {len(text_cols)}")
print(f"Social columns:     {len(social_cols)} -> {social_cols}")
print(f"Syntax columns:     {len(syntax_cols)} -> {syntax_cols}")
print(f"LIWC columns:       {len(liwc_cols)}")
print(f"DAL columns:        {len(dal_cols)} -> {dal_cols}")
print(f"Other columns:      {other_cols}")

missing = train.isna().sum()
missing = missing[missing > 0]
print(f"\\nColumns with missing values: {len(missing)}")
if len(missing):
    print(missing)'''))

cells.append(md("""## 3. Class balance

How balanced is the target? The majority-class accuracy sets the floor any serious model must beat."""))

cells.append(code('''fig, ax = plt.subplots(1, 2, figsize=(12, 4))

counts = train["label"].value_counts().sort_index()
counts.plot(kind="bar", ax=ax[0], color=["#22c55e", "#ef4444"])
ax[0].set_title("Training set: class counts")
ax[0].set_xlabel("Label")
ax[0].set_ylabel("Count")
ax[0].set_xticklabels(["Not stressed (0)", "Stressed (1)"], rotation=0)
for i, v in enumerate(counts):
    ax[0].text(i, v + 10, str(v), ha="center", fontweight="bold")

props = counts / counts.sum()
ax[1].pie(props, labels=["Not stressed", "Stressed"], autopct="%1.1f%%",
          colors=["#22c55e", "#ef4444"], startangle=90)
ax[1].set_title("Training set: class proportion")

plt.tight_layout()
plt.show()

maj_acc = counts.max() / len(train)
print(f"\\nMajority-class accuracy (baseline floor): {maj_acc:.4f}")'''))

cells.append(md("""## 4. Text length distribution

Post length informs the choice of max sequence length for transformer fine-tuning."""))

cells.append(code('''train["word_count"] = train["text"].str.split().str.len()
train["char_count"] = train["text"].str.len()

fig, axes = plt.subplots(1, 2, figsize=(14, 4))

for label_val, color in zip([0, 1], ["#22c55e", "#ef4444"]):
    axes[0].hist(train.loc[train["label"] == label_val, "word_count"],
                 bins=40, alpha=0.55, label=f"label={label_val}", color=color)
axes[0].set_title("Word count distribution by class")
axes[0].set_xlabel("Words per post")
axes[0].set_ylabel("Frequency")
axes[0].legend()

axes[1].boxplot(
    [train.loc[train["label"] == 0, "char_count"],
     train.loc[train["label"] == 1, "char_count"]],
    labels=["Not stressed", "Stressed"],
)
axes[1].set_title("Character count by class")
axes[1].set_ylabel("Characters")

plt.tight_layout()
plt.show()

print("Length summary by class:")
print(train.groupby("label")[["word_count", "char_count"]].describe().round(1))'''))

cells.append(md("""## 5. Subreddit distribution

The source subreddit is metadata that may leak class signal. Let's see how each subreddit's stress rate compares to the overall mean."""))

cells.append(code('''fig, axes = plt.subplots(1, 2, figsize=(14, 5))

sub_counts = train["subreddit"].value_counts()
sub_counts.plot(kind="barh", ax=axes[0], color="#6366f1")
axes[0].set_title("Posts per subreddit (train)")
axes[0].set_xlabel("Count")

sub_stress = train.groupby("subreddit")["label"].agg(["mean", "count"]).sort_values("mean")
axes[1].barh(sub_stress.index, sub_stress["mean"], color="#ef4444")
axes[1].set_title("Stress rate per subreddit")
axes[1].set_xlabel("P(label = 1)")
axes[1].axvline(train["label"].mean(), color="black", linestyle="--", label="Overall mean")
axes[1].legend()
for i, (idx, row) in enumerate(sub_stress.iterrows()):
    axes[1].text(row["mean"] + 0.01, i, f"n={int(row['count'])}", va="center", fontsize=9)

plt.tight_layout()
plt.show()

print(sub_stress.round(3))'''))

cells.append(md("""## 6. Sample posts

Qualitative inspection — a handful of examples from each class."""))

cells.append(code('''for label_val in [0, 1]:
    print(f"\\n{'=' * 80}")
    print(f"LABEL = {label_val}  ({'not stressed' if label_val == 0 else 'stressed'})")
    print(f"{'=' * 80}")
    sample = train[train["label"] == label_val].sample(3, random_state=42)
    for i, (_, row) in enumerate(sample.iterrows(), 1):
        snippet = row["text"][:400] + ("..." if len(row["text"]) > 400 else "")
        print(f"\\n[{i}] subreddit=r/{row['subreddit']}  confidence={row['confidence']:.2f}")
        print(f"    {snippet}")'''))

cells.append(md("""## 7. LIWC features most correlated with stress

LIWC (Linguistic Inquiry and Word Count) features are well-studied psycholinguistic categories. Which ones correlate strongest with the stress label?"""))

cells.append(code('''corr = train[liwc_cols + ["label"]].corr()["label"].drop("label").sort_values()

top_neg = corr.head(10)
top_pos = corr.tail(10)
top = pd.concat([top_neg, top_pos])

fig, ax = plt.subplots(figsize=(10, 8))
colors = ["#22c55e" if v < 0 else "#ef4444" for v in top.values]
ax.barh(range(len(top)), top.values, color=colors)
ax.set_yticks(range(len(top)))
ax.set_yticklabels([c.replace("lex_liwc_", "") for c in top.index])
ax.axvline(0, color="black", linewidth=0.5)
ax.set_title("LIWC features most correlated with stress label")
ax.set_xlabel("Pearson correlation with label")
plt.tight_layout()
plt.show()

print("\\nTop 10 negative correlations (higher value -> LESS stress):")
print(top_neg.round(3))
print("\\nTop 10 positive correlations (higher value -> MORE stress):")
print(top_pos.round(3))'''))

cells.append(md("""## 8. Social signals by class

Do Reddit-native signals (karma, upvote ratio, comment count) differ between classes?"""))

cells.append(code('''fig, axes = plt.subplots(1, 3, figsize=(14, 4))

social_features = ["social_karma", "social_upvote_ratio", "social_num_comments"]
for ax, feat in zip(axes, social_features):
    for label_val, color in zip([0, 1], ["#22c55e", "#ef4444"]):
        data = train.loc[train["label"] == label_val, feat]
        ax.hist(data, bins=40, alpha=0.55, label=f"label={label_val}", color=color)
    ax.set_title(feat)
    ax.legend()
    if feat in {"social_karma", "social_num_comments"}:
        ax.set_yscale("log")

plt.tight_layout()
plt.show()

print("Summary by class:")
print(train.groupby("label")[social_features].agg(["mean", "median"]).round(2))'''))

cells.append(md("""## 9. Word clouds

Qualitative visualization of the dominant vocabulary per class. **Not a model input — just a sanity check.**"""))

cells.append(code('''def clean_text(s: str) -> str:
    s = re.sub(r"http\\S+", "", str(s).lower())
    s = re.sub(r"[^a-z\\s]", " ", s)
    return s

extra_stop = {"im", "ive", "dont", "doesnt", "didnt", "youre", "thats", "ill", "i"}
stopwords = set(STOPWORDS) | extra_stop

fig, axes = plt.subplots(1, 2, figsize=(16, 6))
for ax, label_val, cmap, title in zip(
    axes, [0, 1], ["Greens", "Reds"], ["not stressed", "stressed"]
):
    blob = " ".join(train.loc[train["label"] == label_val, "text"].map(clean_text))
    wc = WordCloud(
        width=800, height=500, background_color="white",
        stopwords=stopwords, colormap=cmap, max_words=100
    ).generate(blob)
    ax.imshow(wc, interpolation="bilinear")
    ax.set_title(f"label = {label_val}  ({title})", fontsize=13)
    ax.axis("off")

plt.tight_layout()
plt.show()'''))

cells.append(md("""## 10. Save summary statistics

Persist key numbers so downstream notebooks can reference them without re-running EDA."""))

cells.append(code('''summary = {
    "train_n": int(len(train)),
    "test_n": int(len(test)),
    "class_counts": {int(k): int(v) for k, v in train["label"].value_counts().to_dict().items()},
    "majority_class_accuracy": float(train["label"].value_counts().max() / len(train)),
    "word_count": {
        "mean": float(train["word_count"].mean()),
        "median": float(train["word_count"].median()),
        "p95": float(train["word_count"].quantile(0.95)),
        "max": int(train["word_count"].max()),
    },
    "subreddits": sorted(train["subreddit"].unique().tolist()),
    "n_liwc_features": len(liwc_cols),
    "n_social_features": len(social_cols),
    "top_positive_liwc": {k: float(v) for k, v in corr.tail(5).items()},
    "top_negative_liwc": {k: float(v) for k, v in corr.head(5).items()},
}

with open(RESULTS_DIR / "eda_summary.json", "w") as f:
    json.dump(summary, f, indent=2)

print("Saved results/eda_summary.json\\n")
print(json.dumps(summary, indent=2))'''))

cells.append(md("""## Key insights

1. **Class balance is near 50/50**, so majority-class accuracy (~0.52) is a weak floor — any serious model must clear it comfortably.
2. **Text length is moderate** — most posts fit inside DeBERTa's 512-token window, but we'll verify token-level lengths in notebook 03 before fine-tuning.
3. **Subreddit leakage risk.** Different subreddits have substantially different base rates of stress. Cross-validation folds should be stratified by subreddit to prevent inflated scores.
4. **LIWC features are strong univariate predictors** — this suggests a hybrid (text + tabular) model could outperform text-only.
5. **Social signals are noisy, long-tailed** — use log-transform or tree-based models that handle raw distributions well.

## Next: Phase 2 — Baselines

- Random and majority-class baselines
- TF-IDF + Logistic Regression (strong classical baseline)
- PyTorch BiLSTM on tokenized text (first deep learning baseline)

All evaluated on **accuracy** (the competition metric). See `02_baselines.ipynb`."""))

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
