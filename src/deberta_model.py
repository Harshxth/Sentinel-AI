"""
DeBERTa-v3 fine-tuning helpers for the stress detection task.

This module wraps Hugging Face transformers so that the same code path can be
reused from `notebooks/03_deberta_finetune.ipynb` (training) and later from the
multi-agent system (inference only).
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import torch
from transformers import (
    AutoModelForSequenceClassification,
    AutoTokenizer,
    PreTrainedModel,
    PreTrainedTokenizerBase,
)

DEFAULT_MODEL_NAME = "microsoft/deberta-v3-base"
DEFAULT_MAX_LENGTH = 256  # p95 word count is < 200; 256 tokens is safe and fast


def load_tokenizer(model_name: str = DEFAULT_MODEL_NAME) -> PreTrainedTokenizerBase:
    """Load the DeBERTa-v3 tokenizer. Uses fast tokenizer when available."""
    return AutoTokenizer.from_pretrained(model_name, use_fast=True)


def load_model(
    model_name: str = DEFAULT_MODEL_NAME,
    num_labels: int = 2,
) -> PreTrainedModel:
    """Load a fresh DeBERTa model head for binary stress classification."""
    return AutoModelForSequenceClassification.from_pretrained(
        model_name,
        num_labels=num_labels,
    )


def tokenize_batch(
    examples: dict,
    tokenizer: PreTrainedTokenizerBase,
    text_column: str = "text",
    max_length: int = DEFAULT_MAX_LENGTH,
) -> dict:
    """Tokenize a batch of examples for use with Hugging Face Datasets.map()."""
    return tokenizer(
        examples[text_column],
        truncation=True,
        padding=False,  # dynamic padding is handled by the data collator
        max_length=max_length,
    )


def compute_accuracy(eval_pred) -> dict[str, float]:
    """Metric function for HF Trainer — returns accuracy on a held-out split."""
    logits, labels = eval_pred
    preds = np.argmax(logits, axis=-1)
    accuracy = float((preds == labels).mean())
    return {"accuracy": accuracy}


@torch.no_grad()
def predict(
    model: PreTrainedModel,
    tokenizer: PreTrainedTokenizerBase,
    texts: list[str],
    *,
    max_length: int = DEFAULT_MAX_LENGTH,
    batch_size: int = 32,
    device: str | None = None,
) -> np.ndarray:
    """Batched inference — returns int array of 0/1 predictions for `texts`."""
    if device is None:
        device = "cuda" if torch.cuda.is_available() else "cpu"
    model = model.to(device)
    model.eval()

    preds: list[int] = []
    for start in range(0, len(texts), batch_size):
        batch = texts[start:start + batch_size]
        enc = tokenizer(
            batch,
            truncation=True,
            padding=True,
            max_length=max_length,
            return_tensors="pt",
        ).to(device)
        logits = model(**enc).logits
        preds.extend(torch.argmax(logits, dim=-1).cpu().numpy().tolist())
    return np.asarray(preds, dtype=int)


@torch.no_grad()
def predict_proba(
    model: PreTrainedModel,
    tokenizer: PreTrainedTokenizerBase,
    texts: list[str],
    *,
    max_length: int = DEFAULT_MAX_LENGTH,
    batch_size: int = 32,
    device: str | None = None,
) -> np.ndarray:
    """Batched inference — returns softmax probabilities with shape (N, 2)."""
    if device is None:
        device = "cuda" if torch.cuda.is_available() else "cpu"
    model = model.to(device)
    model.eval()

    all_probs: list[np.ndarray] = []
    for start in range(0, len(texts), batch_size):
        batch = texts[start:start + batch_size]
        enc = tokenizer(
            batch,
            truncation=True,
            padding=True,
            max_length=max_length,
            return_tensors="pt",
        ).to(device)
        logits = model(**enc).logits
        probs = torch.softmax(logits, dim=-1).cpu().numpy()
        all_probs.append(probs)
    return np.concatenate(all_probs, axis=0)


def load_finetuned(checkpoint_dir: str | Path):
    """Load a previously saved fine-tuned model + tokenizer from disk."""
    checkpoint_dir = Path(checkpoint_dir)
    tokenizer = AutoTokenizer.from_pretrained(checkpoint_dir, use_fast=True)
    model = AutoModelForSequenceClassification.from_pretrained(checkpoint_dir)
    return model, tokenizer
