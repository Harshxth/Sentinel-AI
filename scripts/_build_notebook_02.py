"""
Builder script for notebooks/02_baselines.ipynb.

Run from project root:
    python scripts/_build_notebook_02.py

Writes a fresh notebook each time — edit this file and re-run rather than
editing the generated .ipynb by hand.
"""
from __future__ import annotations

import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
NOTEBOOK_PATH = PROJECT_ROOT / "notebooks" / "02_baselines.ipynb"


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

cells.append(md("""# Sentinel AI — Baselines

**Notebook 02 of 7** · Phase 2 · Course: ISM 6561 Deep Learning (Spring 2026)

Per the course rubric, we must compare our methods against simple baselines on the competition metric (**accuracy**) and beat them. This notebook establishes:

1. **Random guess** — coin flip
2. **Majority class** — always predict the most common label
3. **TF-IDF + Logistic Regression** — strong classical baseline
4. **PyTorch Bi-LSTM** — first deep learning method (satisfies the "at least one DL method in PyTorch/TF" requirement)

All are evaluated on an internal validation split of `train.csv` (the Kaggle `test.csv` has hidden labels).

Results are aggregated at the end and written to `results/baselines_comparison.csv` for reference by later notebooks."""))

cells.append(code('''"""Imports and configuration."""
import json
import random
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.pipeline import Pipeline

sns.set_style("whitegrid")
plt.rcParams["figure.dpi"] = 100

PROJECT_ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
DATA_DIR = PROJECT_ROOT / "data" / "raw"
RESULTS_DIR = PROJECT_ROOT / "results"
RESULTS_DIR.mkdir(exist_ok=True)

# Reproducibility
SEED = 42
random.seed(SEED)
np.random.seed(SEED)

print(f"Project root: {PROJECT_ROOT}")'''))

cells.append(md("""## 1. Load data and create train / validation split

We split `train.csv` into 80% train / 20% validation, stratified by label. The Kaggle `test.csv` has hidden labels and is only used for generating submission CSVs."""))

cells.append(code('''train_full = pd.read_csv(DATA_DIR / "train.csv")
test_kaggle = pd.read_csv(DATA_DIR / "test.csv")

# Drop duplicate post_id column if present
for df in (train_full, test_kaggle):
    if "post_id.1" in df.columns:
        df.drop(columns=["post_id.1"], inplace=True)

X = train_full["text"].values
y = train_full["label"].values

X_train, X_val, y_train, y_val = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=SEED
)

print(f"Train: {len(X_train):>5}  (pos rate = {y_train.mean():.3f})")
print(f"Val:   {len(X_val):>5}  (pos rate = {y_val.mean():.3f})")
print(f"Test (Kaggle, no labels): {len(test_kaggle)}")

# Track all baseline results here
baseline_results = {}'''))

cells.append(md("""## 2. Random baseline

Flip a fair-ish coin biased toward the training set's class prior. Expected accuracy ~ `max(p, 1-p)` plus noise."""))

cells.append(code('''rng = np.random.default_rng(SEED)
p_pos = y_train.mean()

random_preds = rng.binomial(1, p_pos, size=len(y_val))
random_acc = accuracy_score(y_val, random_preds)

baseline_results["random"] = random_acc
print(f"Random-guess accuracy (biased by training prior p={p_pos:.3f}): {random_acc:.4f}")'''))

cells.append(md("""## 3. Majority class baseline

Always predict the training set's most common label."""))

cells.append(code('''majority_class = int(np.bincount(y_train).argmax())
majority_preds = np.full(len(y_val), majority_class)
majority_acc = accuracy_score(y_val, majority_preds)

baseline_results["majority_class"] = majority_acc
print(f"Majority class: {majority_class}  ->  accuracy = {majority_acc:.4f}")'''))

cells.append(md("""## 4. TF-IDF + Logistic Regression

A strong and well-understood classical baseline for text classification. We tune `C` (inverse regularization strength) via 5-fold cross-validation on the training split."""))

cells.append(code('''pipeline = Pipeline([
    ("tfidf", TfidfVectorizer(
        ngram_range=(1, 2),
        min_df=2,
        max_df=0.95,
        sublinear_tf=True,
        strip_accents="unicode",
    )),
    ("clf", LogisticRegression(max_iter=1000, random_state=SEED)),
])

grid = GridSearchCV(
    pipeline,
    param_grid={"clf__C": [0.1, 0.5, 1.0, 2.0, 5.0]},
    cv=5,
    scoring="accuracy",
    n_jobs=-1,
)
grid.fit(X_train, y_train)

logreg_preds = grid.predict(X_val)
logreg_acc = accuracy_score(y_val, logreg_preds)

baseline_results["tfidf_logreg"] = logreg_acc
print(f"Best C: {grid.best_params_['clf__C']}  |  CV accuracy: {grid.best_score_:.4f}")
print(f"Validation accuracy: {logreg_acc:.4f}")
print(f"\\nClassification report on validation set:")
print(classification_report(y_val, logreg_preds, target_names=["not stressed", "stressed"]))'''))

cells.append(md("""### Confusion matrix for Logistic Regression

Which direction are the errors? False positives (flagging non-stress as stress) vs false negatives (missing real stress)."""))

cells.append(code('''cm = confusion_matrix(y_val, logreg_preds)
fig, ax = plt.subplots(figsize=(5, 4))
sns.heatmap(cm, annot=True, fmt="d", cmap="Blues",
            xticklabels=["Not stressed", "Stressed"],
            yticklabels=["Not stressed", "Stressed"], ax=ax)
ax.set_xlabel("Predicted")
ax.set_ylabel("True")
ax.set_title("TF-IDF + Logistic Regression — confusion matrix")
plt.tight_layout()
plt.show()'''))

cells.append(md("""## Interim results

| Model | Validation accuracy |
|---|---|
| Random (biased) | see above |
| Majority class | see above |
| TF-IDF + LogReg | see above |

The deep learning baseline (PyTorch Bi-LSTM) will be added in the next commit."""))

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
