"""
Screener Agent — fast, cheap first-pass classification using fine-tuned DeBERTa.

Responsibilities:
1. Predict binary stress label for incoming text.
2. Return a confidence (softmax probability of the predicted class).
3. Flag low-confidence predictions for escalation to the Adversarial Agent.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np

from src.deberta_model import load_finetuned, predict_proba


@dataclass
class ScreenerResult:
    label: int            # 0 or 1
    confidence: float     # softmax prob of the predicted class, in [0.5, 1.0]
    probs: tuple[float, float]  # (P(not stressed), P(stressed))


class ScreenerAgent:
    """Wraps the fine-tuned DeBERTa classifier with a confidence-aware API."""

    def __init__(
        self,
        checkpoint_dir: str | Path,
        *,
        escalation_threshold: float = 0.75,
        device: str | None = None,
    ) -> None:
        self.checkpoint_dir = Path(checkpoint_dir)
        self.escalation_threshold = escalation_threshold
        self._device = device
        self._model = None
        self._tokenizer = None

    def _lazy_load(self) -> None:
        if self._model is None:
            self._model, self._tokenizer = load_finetuned(self.checkpoint_dir)

    def screen(self, text: str) -> ScreenerResult:
        self._lazy_load()
        probs = predict_proba(
            self._model, self._tokenizer, [text],
            batch_size=1, device=self._device,
        )[0]
        label = int(np.argmax(probs))
        confidence = float(probs[label])
        return ScreenerResult(
            label=label,
            confidence=confidence,
            probs=(float(probs[0]), float(probs[1])),
        )

    def should_escalate(self, result: ScreenerResult) -> bool:
        """Low confidence or borderline cases escalate to the Adversarial Agent."""
        return result.confidence < self.escalation_threshold

    def screen_batch(self, texts: list[str]) -> list[ScreenerResult]:
        """Efficient batched inference (single GPU forward pass)."""
        self._lazy_load()
        probs = predict_proba(
            self._model, self._tokenizer, texts,
            batch_size=32, device=self._device,
        )
        results = []
        for p in probs:
            label = int(np.argmax(p))
            results.append(ScreenerResult(
                label=label,
                confidence=float(p[label]),
                probs=(float(p[0]), float(p[1])),
            ))
        return results
