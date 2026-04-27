"""
Multi-agent orchestrator — routes text through Screener → (Adversarial?) → Judge.

Implemented two ways:

1. `SentinelPipeline.run(text)` — plain Python pipeline (simple, deterministic).
2. `build_langgraph_app(pipeline)` — the same pipeline expressed as a LangGraph
   StateGraph for visualization and compatibility with the broader LangGraph
   ecosystem (required by course rubric note about multi-agent frameworks).

Both produce identical predictions. Use the plain pipeline for evaluation loops
(faster, no graph-construction overhead); use LangGraph for the demo app and
architecture diagrams.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Optional, TypedDict

from src.agents.adversarial_agent import AdversarialAgent, AdversarialResult
from src.agents.judge_agent import JudgeAgent, JudgeDecision
from src.agents.screener_agent import ScreenerAgent, ScreenerResult


@dataclass
class AgentTrace:
    """Full audit trail for one classification — used in the ablation study."""

    text: str
    screener: ScreenerResult
    escalated: bool
    adversarial: AdversarialResult | None
    final: JudgeDecision

    def to_dict(self) -> dict[str, Any]:
        return {
            "text": self.text[:200] + ("..." if len(self.text) > 200 else ""),
            "screener": {
                "label": self.screener.label,
                "confidence": self.screener.confidence,
                "probs": list(self.screener.probs),
            },
            "escalated": self.escalated,
            "adversarial": (
                {
                    "label": self.adversarial.label,
                    "raw_response": self.adversarial.raw_response,
                    "agreed_with_screener": self.adversarial.agreed_with_screener,
                }
                if self.adversarial is not None
                else None
            ),
            "final": {
                "label": self.final.label,
                "confidence": self.final.confidence,
                "source": self.final.source,
            },
        }


class SentinelPipeline:
    """Plain-Python orchestrator for Screener → (Adversarial) → Judge."""

    def __init__(
        self,
        checkpoint_dir: str | Path,
        *,
        escalation_threshold: float = 0.75,
        adversarial_model: str = "claude-sonnet-4-6",
        device: str | None = None,
    ) -> None:
        self.screener = ScreenerAgent(
            checkpoint_dir=checkpoint_dir,
            escalation_threshold=escalation_threshold,
            device=device,
        )
        self.adversarial = AdversarialAgent(model=adversarial_model)
        self.judge = JudgeAgent()

    def run(self, text: str) -> AgentTrace:
        screener_result = self.screener.screen(text)
        if self.screener.should_escalate(screener_result):
            adversarial_result = self.adversarial.reanalyze(
                text, screener_label=screener_result.label,
            )
            escalated = True
        else:
            adversarial_result = None
            escalated = False
        final = self.judge.decide(screener_result, adversarial_result)
        return AgentTrace(
            text=text,
            screener=screener_result,
            escalated=escalated,
            adversarial=adversarial_result,
            final=final,
        )

    def run_batch(self, texts: list[str]) -> list[AgentTrace]:
        traces: list[AgentTrace] = []
        # Batch screener (cheap and fast) then sequentially call adversarial only
        # for the minority of posts that need escalation.
        screener_results = self.screener.screen_batch(texts)
        for text, scr in zip(texts, screener_results):
            if self.screener.should_escalate(scr):
                adv = self.adversarial.reanalyze(text, screener_label=scr.label)
                escalated = True
            else:
                adv = None
                escalated = False
            final = self.judge.decide(scr, adv)
            traces.append(AgentTrace(
                text=text, screener=scr, escalated=escalated,
                adversarial=adv, final=final,
            ))
        return traces


# ---------------------------------------------------------------------------
# LangGraph wrapper (optional — only constructed if the import succeeds)
# ---------------------------------------------------------------------------

# Defined at module scope so LangGraph's get_type_hints can resolve forward
# references without needing locals from build_langgraph_app().
class _SentinelState(TypedDict, total=False):
    text: str
    screener: Any
    adversarial: Any  # Optional[AdversarialResult] but Any avoids forward-ref hassle
    final: Any
    escalated: bool

def build_langgraph_app(pipeline: SentinelPipeline):
    """
    Express the same pipeline as a LangGraph StateGraph.

    Returns a compiled graph whose `.invoke({"text": ...})` matches
    `pipeline.run(text)`. Requires `langgraph` package.
    """
    try:
        from langgraph.graph import END, START, StateGraph
    except ImportError as e:
        raise ImportError(
            "langgraph is required for build_langgraph_app(). "
            "Install with: pip install langgraph"
        ) from e

    # Use module-level types so LangGraph can resolve TypedDict forward refs.
    State = _SentinelState

    def screener_node(state: State) -> State:
        result = pipeline.screener.screen(state["text"])
        return {"screener": result}

    def adversarial_node(state: State) -> State:
        result = pipeline.adversarial.reanalyze(
            state["text"], screener_label=state["screener"].label,
        )
        return {"adversarial": result, "escalated": True}

    def judge_node(state: State) -> State:
        adv = state.get("adversarial")
        final = pipeline.judge.decide(state["screener"], adv)
        return {"final": final, "escalated": state.get("escalated", False)}

    def route_after_screener(state: State) -> str:
        return "adversarial" if pipeline.screener.should_escalate(state["screener"]) else "judge"

    graph = StateGraph(State)
    graph.add_node("screener", screener_node)
    graph.add_node("adversarial", adversarial_node)
    graph.add_node("judge", judge_node)

    graph.add_edge(START, "screener")
    graph.add_conditional_edges(
        "screener", route_after_screener,
        {"adversarial": "adversarial", "judge": "judge"},
    )
    graph.add_edge("adversarial", "judge")
    graph.add_edge("judge", END)

    return graph.compile()
