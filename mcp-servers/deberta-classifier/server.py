"""
MCP server exposing Sentinel AI's fine-tuned DeBERTa stress classifier.

Once configured in Claude Desktop (see README.md in this directory), users can
ask Claude things like:

    "Is this Reddit post stressed? [paste]"

and Claude will call the `classify_stress` tool on this server to get a label +
confidence from the fine-tuned model. Also exposes `classify_with_reasoning`
which wraps the full Sentinel multi-agent pipeline.

Run locally to verify the server starts:

    python mcp-servers/deberta-classifier/server.py
"""
from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Any

# Make `src/` importable whether the server is launched from the repo root or
# from the mcp-servers/ subdirectory.
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from mcp.server.fastmcp import FastMCP

from src.agents.orchestrator import SentinelPipeline
from src.agents.screener_agent import ScreenerAgent


CHECKPOINT_DIR = PROJECT_ROOT / "models" / "deberta_finetuned"

# Create the MCP server
mcp = FastMCP("sentinel-deberta")


# Lazy singletons so the server starts even if the checkpoint isn't ready yet.
_screener: ScreenerAgent | None = None
_pipeline: SentinelPipeline | None = None


def _get_screener() -> ScreenerAgent:
    global _screener
    if _screener is None:
        if not CHECKPOINT_DIR.exists():
            raise FileNotFoundError(
                f"DeBERTa checkpoint not found at {CHECKPOINT_DIR}. "
                "Run notebook 03 (03_deberta_finetune.ipynb) first."
            )
        _screener = ScreenerAgent(checkpoint_dir=CHECKPOINT_DIR)
    return _screener


def _get_pipeline() -> SentinelPipeline:
    global _pipeline
    if _pipeline is None:
        if not CHECKPOINT_DIR.exists():
            raise FileNotFoundError(
                f"DeBERTa checkpoint not found at {CHECKPOINT_DIR}. "
                "Run notebook 03 first."
            )
        _pipeline = SentinelPipeline(checkpoint_dir=CHECKPOINT_DIR)
    return _pipeline


@mcp.tool()
def classify_stress(text: str) -> dict[str, Any]:
    """
    Classify a social media post as stressed or not stressed using the
    Sentinel AI fine-tuned DeBERTa-v3 model.

    Returns a dict with:
      - label: "stressed" or "not stressed"
      - label_int: 1 or 0
      - confidence: float in [0.5, 1.0] — softmax probability of the predicted class
      - probabilities: {"not_stressed": float, "stressed": float}
      - model: "deberta-v3-base (fine-tuned on Dreaddit)"
    """
    screener = _get_screener()
    result = screener.screen(text)
    return {
        "label": "stressed" if result.label == 1 else "not stressed",
        "label_int": int(result.label),
        "confidence": round(result.confidence, 4),
        "probabilities": {
            "not_stressed": round(result.probs[0], 4),
            "stressed": round(result.probs[1], 4),
        },
        "model": "deberta-v3-base (fine-tuned on Dreaddit)",
    }


@mcp.tool()
def classify_with_reasoning(text: str) -> dict[str, Any]:
    """
    Classify a post using the full Sentinel multi-agent pipeline:
    Screener (DeBERTa) -> if low confidence, Adversarial (Claude) -> Judge.

    Returns a dict with:
      - final_label: "stressed" or "not stressed"
      - screener: {label, confidence}
      - escalated: whether the LLM Adversarial Agent was consulted
      - adversarial: if escalated, the LLM's label
      - decision_source: "screener" | "consensus" | "adversarial"

    Use this when you want interpretable reasoning for why a post was flagged,
    not just a label. Slower than classify_stress (~1-3 seconds if escalated).
    """
    pipeline = _get_pipeline()
    trace = pipeline.run(text)
    return {
        "final_label": "stressed" if trace.final.label == 1 else "not stressed",
        "final_confidence": round(trace.final.confidence, 4),
        "screener": {
            "label": "stressed" if trace.screener.label == 1 else "not stressed",
            "confidence": round(trace.screener.confidence, 4),
        },
        "escalated": trace.escalated,
        "adversarial": (
            {
                "label": "stressed" if trace.adversarial.label == 1 else "not stressed",
                "agreed_with_screener": trace.adversarial.agreed_with_screener,
            }
            if trace.adversarial is not None
            else None
        ),
        "decision_source": trace.final.source,
    }


@mcp.tool()
def model_info() -> dict[str, Any]:
    """Return metadata about the loaded model and pipeline configuration."""
    return {
        "name": "sentinel-deberta",
        "description": (
            "Multi-agent stress detection for social media posts. "
            "Wraps a fine-tuned DeBERTa-v3 classifier plus an optional "
            "LLM-based adversarial reviewer for masked-distress cases."
        ),
        "checkpoint_dir": str(CHECKPOINT_DIR),
        "checkpoint_exists": CHECKPOINT_DIR.exists(),
        "project": "Sentinel AI (ISM 6561 final project)",
        "competition": "soaicommunitydatathon23-stress-detection",
        "tools_available": ["classify_stress", "classify_with_reasoning", "model_info"],
    }


if __name__ == "__main__":
    # stdio transport is the default for Claude Desktop integration
    mcp.run()
