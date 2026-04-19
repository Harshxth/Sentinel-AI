"""
Judge Agent — combines Screener and Adversarial outputs into a final decision.

Policy (simple, auditable):

| Screener conf. | Adversarial called? | Final label rule |
|---|---|---|
| >= threshold | no  | use Screener label |
| <  threshold | yes | if Adversarial agrees with Screener, use Screener; else use Adversarial |

Rationale:
- High-confidence Screener calls are trusted (it's a specialized classifier on this task).
- Low-confidence calls get a second opinion. If the LLM agrees, we keep the Screener.
  If the LLM disagrees, we defer to the LLM because it was specifically prompted to
  look for the masked distress the Screener tends to miss.
"""
from __future__ import annotations

from dataclasses import dataclass

from src.agents.adversarial_agent import AdversarialResult
from src.agents.screener_agent import ScreenerResult


@dataclass
class JudgeDecision:
    label: int
    confidence: float  # Screener confidence if Screener final, else fixed LLM confidence
    source: str         # "screener" | "adversarial" | "consensus"
    screener: ScreenerResult
    adversarial: AdversarialResult | None


class JudgeAgent:
    """Deterministic combiner for Screener + Adversarial outputs."""

    def __init__(
        self,
        *,
        adversarial_override_confidence: float = 0.85,
    ) -> None:
        # When the LLM overrides the screener, we report this confidence.
        # Tunable; 0.85 reflects that the LLM is pretty sure we have masked distress.
        self.adversarial_override_confidence = adversarial_override_confidence

    def decide(
        self,
        screener: ScreenerResult,
        adversarial: AdversarialResult | None,
    ) -> JudgeDecision:
        if adversarial is None:
            return JudgeDecision(
                label=screener.label,
                confidence=screener.confidence,
                source="screener",
                screener=screener,
                adversarial=None,
            )

        if adversarial.label == screener.label:
            return JudgeDecision(
                label=screener.label,
                confidence=max(screener.confidence, self.adversarial_override_confidence),
                source="consensus",
                screener=screener,
                adversarial=adversarial,
            )

        # Disagreement → trust adversarial (specialized for masked distress)
        return JudgeDecision(
            label=adversarial.label,
            confidence=self.adversarial_override_confidence,
            source="adversarial",
            screener=screener,
            adversarial=adversarial,
        )
