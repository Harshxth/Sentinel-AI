"""
Sentinel AI — Streamlit demo app.

Paste a Reddit-style post, watch the multi-agent pipeline reason about it in
real time, and see the final classification with explanation.

Run:
    streamlit run demo/app.py

Open http://localhost:8501 in your browser.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

CHECKPOINT_DIR = PROJECT_ROOT / "models" / "deberta_finetuned"

# --------------------------------------------------------------------------- #
# Page config
# --------------------------------------------------------------------------- #

st.set_page_config(
    page_title="Sentinel AI — Stress Detection Demo",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Minimal styling — clinical dark mode
st.markdown(
    """
    <style>
      .main > div { max-width: 1100px; }
      .agent-card {
          background: #f8fafc;
          border: 1px solid #e2e8f0;
          border-radius: 10px;
          padding: 18px 22px;
          margin-bottom: 14px;
          color: #1e293b;
      }
      .agent-title {
          color: #64748b; font-size: 0.85rem; text-transform: uppercase;
          letter-spacing: 0.08em; margin-bottom: 6px;
      }
      .risk-low    { color: #16a34a; font-weight: 700; }
      .risk-mid    { color: #ea580c; font-weight: 700; }
      .risk-high   { color: #dc2626; font-weight: 700; }
      .big-label   { font-size: 2rem; font-weight: 800; }
    </style>
    """,
    unsafe_allow_html=True,
)

# --------------------------------------------------------------------------- #
# Sidebar
# --------------------------------------------------------------------------- #

with st.sidebar:
    st.title("🛡️ Sentinel AI")
    st.markdown(
        "Multi-agent stress detection for social media posts.\n\n"
        "**Pipeline:**\n"
        "1. Screener (DeBERTa) classifies.\n"
        "2. If uncertain, Adversarial Agent (Claude) re-analyzes for masked distress.\n"
        "3. Judge combines both into a final decision."
    )

    st.divider()
    st.subheader("Settings")
    threshold = st.slider(
        "Escalation threshold",
        min_value=0.50, max_value=0.95, value=0.75, step=0.05,
        help="Lower values escalate more posts to the LLM (higher cost, more sensitive).",
    )

    st.divider()
    st.subheader("Sample posts")
    if st.button("Load 'clearly stressed' example"):
        st.session_state["text_input"] = (
            "I can't sleep, I can't eat, every thought in my head is racing. "
            "I don't know how I'm going to make it through tomorrow's meeting."
        )
    if st.button("Load 'neutral' example"):
        st.session_state["text_input"] = (
            "Just watched the new Dune movie, the visuals were incredible "
            "but the pacing dragged in the middle act."
        )
    if st.button("Load 'masked distress' example"):
        st.session_state["text_input"] = (
            "lol another perfect week. probably my last post for a while, "
            "not like anyone would really notice anyway haha"
        )

# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #

st.markdown("# AI that catches what humans miss.")
st.markdown(
    "Paste a post below. The Sentinel pipeline screens it, escalates to an LLM "
    "if it's unsure, and shows you exactly why it decided what it decided."
)

text = st.text_area(
    "Post",
    value=st.session_state.get("text_input", ""),
    height=150,
    key="text_input",
    placeholder="Paste a Reddit-style post here...",
)

analyze = st.button("Analyze", type="primary", disabled=not text.strip())


def _missing_checkpoint_warning() -> None:
    st.error(
        f"**DeBERTa checkpoint not found** at `{CHECKPOINT_DIR}`.\n\n"
        "Run `notebooks/03_deberta_finetune.ipynb` (on a GPU) to produce one, "
        "then download the `deberta_finetuned/` folder into your local "
        "`models/` directory."
    )


def _render_risk_banner(label_str: str, confidence: float) -> None:
    css_class = "risk-high" if label_str == "stressed" else "risk-low"
    confidence_pct = f"{confidence * 100:.1f}%"
    st.markdown(
        f"""
        <div class="agent-card">
          <div class="agent-title">Final verdict</div>
          <div class="big-label"><span class="{css_class}">{label_str.upper()}</span></div>
          <div style="color:#94a3b8; margin-top:6px;">
            Pipeline confidence: {confidence_pct}
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


if analyze and text.strip():
    if not CHECKPOINT_DIR.exists():
        _missing_checkpoint_warning()
        st.stop()

    # Lazy import so the app can start without the heavy deps if just viewed
    from src.agents.orchestrator import SentinelPipeline

    # Cache the pipeline across reruns to avoid reloading the model
    @st.cache_resource
    def get_pipeline(_threshold: float) -> SentinelPipeline:
        return SentinelPipeline(
            checkpoint_dir=CHECKPOINT_DIR,
            escalation_threshold=_threshold,
        )

    pipeline = get_pipeline(threshold)

    # --- Screener step ---------------------------------------------------- #
    with st.status("Screener (DeBERTa) is analyzing...", expanded=True) as status:
        screener_res = pipeline.screener.screen(text)
        time.sleep(0.2)  # tiny pause so the user sees the step
        st.markdown(
            f"""
            <div class="agent-card">
              <div class="agent-title">1. Screener Agent — DeBERTa-v3 fine-tuned</div>
              Prediction: <b>{'stressed' if screener_res.label == 1 else 'not stressed'}</b><br>
              Confidence: <b>{screener_res.confidence:.3f}</b><br>
              P(not stressed) = {screener_res.probs[0]:.3f}   |
              P(stressed) = {screener_res.probs[1]:.3f}
            </div>
            """,
            unsafe_allow_html=True,
        )
        status.update(label="Screener done.", state="complete")

    # --- Decide on escalation --------------------------------------------- #
    should_escalate = pipeline.screener.should_escalate(screener_res)

    if should_escalate:
        with st.status(
            f"Confidence below {threshold:.2f} → escalating to Adversarial Agent...",
            expanded=True,
        ) as status:
            adv_res = pipeline.adversarial.reanalyze(
                text, screener_label=screener_res.label,
            )
            st.markdown(
                f"""
                <div class="agent-card">
                  <div class="agent-title">2. Adversarial Agent — Claude Sonnet 4.6</div>
                  Re-analysis: <b>{'stressed' if adv_res.label == 1 else 'not stressed'}</b><br>
                  Raw LLM response: <code>{adv_res.raw_response}</code><br>
                  Agreed with Screener: <b>{adv_res.agreed_with_screener}</b>
                </div>
                """,
                unsafe_allow_html=True,
            )
            status.update(label="Adversarial Agent done.", state="complete")
    else:
        st.info(
            f"Screener confidence ({screener_res.confidence:.3f}) is above threshold "
            f"({threshold:.2f}) — skipping Adversarial Agent to save an API call."
        )
        adv_res = None

    # --- Judge step ------------------------------------------------------- #
    decision = pipeline.judge.decide(screener_res, adv_res)
    label_str = "stressed" if decision.label == 1 else "not stressed"

    st.markdown(
        f"""
        <div class="agent-card">
          <div class="agent-title">3. Judge — decision policy</div>
          Final source: <b>{decision.source}</b><br>
          <small>
            If screener and adversarial agree, the screener wins. If they
            disagree, the adversarial wins (it was specifically trained to detect
            masked distress the screener misses).
          </small>
        </div>
        """,
        unsafe_allow_html=True,
    )

    _render_risk_banner(label_str, decision.confidence)

    # --- Audit trail ----------------------------------------------------- #
    with st.expander("Show full audit trail (JSON)"):
        from src.agents.orchestrator import AgentTrace

        trace = AgentTrace(
            text=text,
            screener=screener_res,
            escalated=should_escalate,
            adversarial=adv_res,
            final=decision,
        )
        st.json(trace.to_dict())

# --------------------------------------------------------------------------- #
# Footer
# --------------------------------------------------------------------------- #

st.divider()
st.caption(
    "Sentinel AI · ISM 6561 final project · "
    "Not a diagnostic tool — augments rather than replaces human moderators."
)
