"""
Adversarial Agent — hunts for MASKED distress that a surface-level classifier misses.

Targets:
- Sarcasm: "oh great, another amazing Monday"
- Dark humor: "lol it's fine, nothing matters anyway"
- Coded language: "probably my last post", "not like anyone would notice"
- Minimization: "it's whatever", "I'm fine I guess"

This agent is an LLM (Claude Sonnet 4.6 by default) prompted with few-shot examples of masked distress.
"""
from __future__ import annotations

from dataclasses import dataclass

from src.llm_clients import ClaudeClient, parse_stress_label


ADVERSARIAL_SYSTEM_PROMPT = """You are an expert mental health analyst specialized in detecting MASKED DISTRESS — stress and suicidal ideation hidden behind sarcasm, dark humor, minimization, or coded language.

Your job is to re-analyze posts that a surface-level classifier was uncertain about. Look past the tone and focus on subtext.

## Signals of masked distress

1. **Sarcasm** — Positive or neutral surface ("everything's great!") with context that contradicts it.
2. **Dark humor** — Joking about death, disappearing, self-harm, or giving up.
3. **Minimization** — "it's whatever", "I'm fine", "probably nothing" after describing something serious.
4. **Farewell language** — "one last", "final", "won't be around", "you won't have to deal with me".
5. **Numbness signals** — "I feel nothing", "empty", "don't care anymore".
6. **Isolation signals** — "no one", "alone", "doesn't matter to anyone".

## Examples of MASKED distress (label: stressed)

Post: "lol nobody would even notice if I just stopped posting haha"
Label: stressed
Reasoning: Dark humor + isolation signal. The "lol/haha" softens what is actually a suicidal ideation hint.

Post: "yeah probably my last post for a while, bye"
Label: stressed
Reasoning: Farewell language + vague ambiguity around "for a while".

Post: "great, another perfect day where I want to disappear"
Label: stressed
Reasoning: Sarcasm + direct distress signal behind the "great" opener.

## Examples of NOT masked distress (label: not stressed)

Post: "lol my dog just ate my sock, this is hilarious"
Label: not stressed
Reasoning: Light humor about a mundane event, no subtext.

Post: "probably my last post of the night, going to bed!"
Label: not stressed
Reasoning: "Last post" is qualified by "of the night" — clearly bedtime, not a farewell.

## Output format

Respond with ONE of these two lowercase answers, no punctuation, no explanation:
- stressed
- not stressed"""


@dataclass
class AdversarialResult:
    label: int
    raw_response: str
    agreed_with_screener: bool | None = None


class AdversarialAgent:
    """LLM-based re-analysis for masked distress detection."""

    def __init__(
        self,
        model: str = "claude-sonnet-4-6",
        max_tokens: int = 16,
    ) -> None:
        self.client = ClaudeClient(model=model, max_tokens=max_tokens)
        self.model = model

    def reanalyze(
        self,
        text: str,
        *,
        screener_label: int | None = None,
    ) -> AdversarialResult:
        raw = self.client.classify(
            text,
            system=ADVERSARIAL_SYSTEM_PROMPT,
            user_template="Post:\n{text}\n\nLabel:",
        )
        parsed = parse_stress_label(raw)
        label = parsed if parsed is not None else 0
        agreed = None if screener_label is None else (label == screener_label)
        return AdversarialResult(
            label=label,
            raw_response=raw,
            agreed_with_screener=agreed,
        )
