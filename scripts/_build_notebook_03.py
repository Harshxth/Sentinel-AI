"""
Builder script for notebooks/03_deberta_finetune.ipynb.

Run from project root:
    python scripts/_build_notebook_03.py

Writes a fresh notebook each time — edit this file and re-run rather than
editing the generated .ipynb by hand.
"""
from __future__ import annotations

import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
NOTEBOOK_PATH = PROJECT_ROOT / "notebooks" / "03_deberta_finetune.ipynb"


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

cells.append(md("""# Sentinel AI — DeBERTa-v3 Fine-Tuning

**Notebook 03 of 7** · Phase 3 · Course: ISM 6561 Deep Learning (Spring 2026)

This is the notebook that **satisfies the rubric's requirement for a deep learning method implemented in PyTorch or TensorFlow**. We fine-tune `microsoft/deberta-v3-base` — a strong pre-trained transformer — on the Dreaddit stress detection task.

## Why DeBERTa-v3?

- **Disentangled attention** improves word / position representations over BERT/RoBERTa
- Among the best "small" transformer encoders for sentence-level classification (2023-2024 leaderboards)
- **~140M parameters** — fits on a free Colab T4 / Kaggle P100
- Publicly available on Hugging Face Hub

## Runtime guidance

**This notebook requires a GPU.** Recommended runtimes:

| Environment | Time to fine-tune 3 epochs |
|---|---|
| Kaggle Notebook (T4 / P100) | ~6-10 min |
| Google Colab (T4) | ~6-10 min |
| Local CUDA GPU | varies |
| CPU only | 30+ minutes — not recommended |

On CPU the code will still run; it will just be slow.

## Outputs

- Fine-tuned model checkpoint → `models/deberta_finetuned/`
- Validation metrics → appended to `results/baselines_comparison.csv`
- Training curves plot
- (Next commit) Kaggle submission CSV → `results/submissions/deberta_submission.csv`"""))

cells.append(code('''"""Imports and global settings."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import torch

sns.set_style("whitegrid")
plt.rcParams["figure.dpi"] = 100

PROJECT_ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
DATA_DIR = PROJECT_ROOT / "data" / "raw"
RESULTS_DIR = PROJECT_ROOT / "results"
MODELS_DIR = PROJECT_ROOT / "models"
MODELS_DIR.mkdir(exist_ok=True)
RESULTS_DIR.mkdir(exist_ok=True)

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

SEED = 42
torch.manual_seed(SEED)
np.random.seed(SEED)

device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"PyTorch: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"Device: {device}")
if device == "cuda":
    print(f"GPU: {torch.cuda.get_device_name(0)}")'''))

cells.append(md("""## 1. Load data and prepare train / validation split

Same 80/20 stratified split as notebook 02 so results are directly comparable."""))

cells.append(code('''from sklearn.model_selection import train_test_split

train_full = pd.read_csv(DATA_DIR / "train.csv")
test_kaggle = pd.read_csv(DATA_DIR / "test.csv")

for df in (train_full, test_kaggle):
    if "post_id.1" in df.columns:
        df.drop(columns=["post_id.1"], inplace=True)

X = train_full["text"].values
y = train_full["label"].values

X_train, X_val, y_train, y_val = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=SEED
)

print(f"Train: {len(X_train)}   Val: {len(X_val)}   Kaggle test: {len(test_kaggle)}")'''))

cells.append(md("""## 2. Tokenizer and sequence length analysis

Before fine-tuning, sanity-check how posts tokenize. If the 95th percentile token length is well below our `max_length`, we can shorten it to speed up training."""))

cells.append(code('''from src.deberta_model import (
    DEFAULT_MODEL_NAME,
    DEFAULT_MAX_LENGTH,
    load_tokenizer,
    load_model,
    tokenize_batch,
    compute_accuracy,
)

tokenizer = load_tokenizer()
print(f"Tokenizer: {tokenizer.__class__.__name__}")
print(f"Vocab size: {tokenizer.vocab_size}")

# Token length distribution on training split
token_lengths = [len(tokenizer.encode(text, add_special_tokens=True)) for text in X_train[:500]]
print(f"\\nToken length stats (first 500 training posts):")
print(f"  mean={np.mean(token_lengths):.1f}")
print(f"  p95={np.percentile(token_lengths, 95):.0f}")
print(f"  max={max(token_lengths)}")
print(f"\\nUsing max_length = {DEFAULT_MAX_LENGTH}")'''))

cells.append(md("""## 3. Build Hugging Face Datasets

We use `datasets.Dataset.from_dict(...)` rather than a custom PyTorch Dataset so HF Trainer can handle batching, padding, and GPU transfer automatically."""))

cells.append(code('''from datasets import Dataset

train_ds = Dataset.from_dict({"text": list(X_train), "label": y_train.tolist()})
val_ds = Dataset.from_dict({"text": list(X_val), "label": y_val.tolist()})

def tokenize_fn(examples):
    return tokenize_batch(examples, tokenizer, max_length=DEFAULT_MAX_LENGTH)

train_ds = train_ds.map(tokenize_fn, batched=True, remove_columns=["text"])
val_ds = val_ds.map(tokenize_fn, batched=True, remove_columns=["text"])

print(f"Train dataset: {train_ds}")
print(f"Val dataset:   {val_ds}")
print(f"\\nSample tokenized example keys: {list(train_ds[0].keys())}")'''))

cells.append(md("""## 4. Initialize model

Fresh DeBERTa-v3-base checkpoint with a new 2-class classification head. The encoder is pre-trained; only the classification head starts from random initialization."""))

cells.append(code('''model = load_model(num_labels=2)

n_params = sum(p.numel() for p in model.parameters())
n_trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
print(f"Model: {model.config.model_type}")
print(f"Total parameters:     {n_params:>12,}")
print(f"Trainable parameters: {n_trainable:>12,}")'''))

cells.append(md("""## Progress: setup complete

Everything is ready for training — tokenizer, datasets, and model are initialized. The training loop and Kaggle submission come in the next commits."""))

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
