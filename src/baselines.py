"""
PyTorch baseline components: vocabulary, tokenizer, dataset, and bidirectional LSTM classifier.

Used by notebooks/02_baselines.ipynb to implement the first deep learning baseline
(required by the course rubric).
"""
from __future__ import annotations

import random
import re
from collections import Counter
from dataclasses import dataclass, field

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import Dataset


def set_seed(seed: int = 42) -> None:
    """Seed Python, NumPy, and PyTorch RNGs for reproducible training runs."""
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False


def tokenize(text: str) -> list[str]:
    """Lowercase, strip URLs, keep alphanumerics and apostrophes."""
    text = re.sub(r"http\S+", "", str(text).lower())
    text = re.sub(r"[^a-z0-9\s']", " ", text)
    return text.split()


@dataclass
class Vocabulary:
    """Word-level vocabulary with reserved PAD=0 and UNK=1 tokens."""

    max_size: int = 30_000
    min_freq: int = 2
    word2idx: dict[str, int] = field(default_factory=lambda: {"<pad>": 0, "<unk>": 1})
    idx2word: list[str] = field(default_factory=lambda: ["<pad>", "<unk>"])

    def build(self, texts: list[str]) -> None:
        counter: Counter[str] = Counter()
        for text in texts:
            counter.update(tokenize(text))
        for word, count in counter.most_common(self.max_size - 2):
            if count < self.min_freq:
                break
            self.word2idx[word] = len(self.idx2word)
            self.idx2word.append(word)

    def encode(self, text: str, max_len: int) -> list[int]:
        tokens = tokenize(text)[:max_len]
        ids = [self.word2idx.get(tok, 1) for tok in tokens]
        ids += [0] * (max_len - len(ids))
        return ids

    def __len__(self) -> int:
        return len(self.idx2word)


class TextDataset(Dataset):
    """Tokenize-and-pad dataset for binary text classification."""

    def __init__(
        self,
        texts: list[str],
        labels: list[int] | np.ndarray | None,
        vocab: Vocabulary,
        max_len: int = 200,
    ) -> None:
        self.texts = list(texts)
        self.labels = list(labels) if labels is not None else None
        self.vocab = vocab
        self.max_len = max_len

    def __len__(self) -> int:
        return len(self.texts)

    def __getitem__(self, idx: int):
        x = torch.tensor(self.vocab.encode(self.texts[idx], self.max_len), dtype=torch.long)
        if self.labels is None:
            return x
        y = torch.tensor(float(self.labels[idx]), dtype=torch.float)
        return x, y


class BiLSTMClassifier(nn.Module):
    """Bidirectional LSTM over token embeddings, pooled via final hidden states."""

    def __init__(
        self,
        vocab_size: int,
        embed_dim: int = 128,
        hidden_dim: int = 128,
        num_layers: int = 2,
        dropout: float = 0.3,
    ) -> None:
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, embed_dim, padding_idx=0)
        self.lstm = nn.LSTM(
            embed_dim,
            hidden_dim,
            num_layers=num_layers,
            batch_first=True,
            bidirectional=True,
            dropout=dropout if num_layers > 1 else 0.0,
        )
        self.dropout = nn.Dropout(dropout)
        self.fc = nn.Linear(hidden_dim * 2, 1)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        emb = self.embedding(x)
        _, (h, _) = self.lstm(emb)
        # h has shape (num_layers * 2, batch, hidden). Concat the last layer's
        # forward (h[-2]) and backward (h[-1]) hidden states.
        h_final = torch.cat([h[-2], h[-1]], dim=1)
        return self.fc(self.dropout(h_final)).squeeze(-1)


def train_lstm(
    model: nn.Module,
    train_loader,
    val_loader,
    *,
    epochs: int = 5,
    lr: float = 1e-3,
    device: str = "cpu",
) -> dict[str, list[float]]:
    """Train a binary-classification LSTM with BCE loss. Returns per-epoch history."""
    model = model.to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)
    criterion = nn.BCEWithLogitsLoss()
    history: dict[str, list[float]] = {"train_loss": [], "val_loss": [], "val_acc": []}

    for epoch in range(epochs):
        model.train()
        running_loss = 0.0
        for x, y in train_loader:
            x, y = x.to(device), y.to(device)
            optimizer.zero_grad()
            logits = model(x)
            loss = criterion(logits, y)
            loss.backward()
            optimizer.step()
            running_loss += loss.item() * x.size(0)
        train_loss = running_loss / len(train_loader.dataset)

        model.eval()
        val_loss = 0.0
        correct = 0
        with torch.no_grad():
            for x, y in val_loader:
                x, y = x.to(device), y.to(device)
                logits = model(x)
                val_loss += criterion(logits, y).item() * x.size(0)
                preds = (torch.sigmoid(logits) > 0.5).float()
                correct += (preds == y).sum().item()
        val_loss /= len(val_loader.dataset)
        val_acc = correct / len(val_loader.dataset)

        history["train_loss"].append(train_loss)
        history["val_loss"].append(val_loss)
        history["val_acc"].append(val_acc)

        print(
            f"Epoch {epoch + 1}/{epochs}  "
            f"train_loss={train_loss:.4f}  "
            f"val_loss={val_loss:.4f}  "
            f"val_acc={val_acc:.4f}"
        )

    return history


@torch.no_grad()
def predict_lstm(model: nn.Module, loader, device: str = "cpu") -> np.ndarray:
    """Return 0/1 predictions for every example in `loader`."""
    model = model.to(device)
    model.eval()
    preds: list[float] = []
    for batch in loader:
        x = batch[0] if isinstance(batch, (tuple, list)) else batch
        x = x.to(device)
        logits = model(x)
        preds.extend((torch.sigmoid(logits) > 0.5).float().cpu().numpy().tolist())
    return np.asarray(preds, dtype=int)
