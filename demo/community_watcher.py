"""
Sentinel AI — Community Watcher

A live moderator dashboard that watches a stream of incoming Reddit posts,
classifies each one through the multi-agent pipeline, and routes flagged
posts into a moderator queue for human review.

Run:
    streamlit run demo/community_watcher.py

What you'll see on screen:
    - Top: live stats (posts screened, escalated to LLM, flagged for review)
    - Left: live feed of incoming posts (simulated subreddit stream)
    - Right: moderator queue — only the flagged posts, sorted by risk

This is what you would deploy as a community moderation tool.
"""
from __future__ import annotations

import sys
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

CHECKPOINT_DIR = PROJECT_ROOT / "models" / "deberta_finetuned"

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="Sentinel AI — Community Watcher",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
      .main > div { max-width: 1400px; }

      .stat-card {
          background: #1a1d27;
          border: 1px solid #2d3142;
          border-radius: 10px;
          padding: 14px 18px;
          text-align: center;
      }
      .stat-value { font-size: 2rem; font-weight: 800; color: #e2e8f0; }
      .stat-label { color: #94a3b8; font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.06em; }

      .post-card {
          background: #1a1d27;
          border: 1px solid #2d3142;
          border-radius: 8px;
          padding: 12px 16px;
          margin-bottom: 10px;
      }
      .post-card.ok      { border-left: 4px solid #22c55e; }
      .post-card.review  { border-left: 4px solid #f97316; }
      .post-card.flagged { border-left: 4px solid #ef4444; }

      .post-meta { color: #94a3b8; font-size: 0.78rem; margin-bottom: 4px; }
      .post-text { color: #e2e8f0; font-size: 0.94rem; }
      .verdict-pill {
          display: inline-block; padding: 2px 10px; border-radius: 999px;
          font-size: 0.78rem; font-weight: 700; margin-left: 6px;
      }
      .verdict-ok      { background: #166534; color: #bbf7d0; }
      .verdict-review  { background: #9a3412; color: #fed7aa; }
      .verdict-flagged { background: #991b1b; color: #fecaca; }

      .escalated-badge {
          display: inline-block; padding: 1px 7px; border-radius: 4px;
          background: #3730a3; color: #c7d2fe; font-size: 0.7rem;
          margin-left: 6px;
      }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Sidebar — controls
# ---------------------------------------------------------------------------

with st.sidebar:
    st.title("🛡️ Sentinel AI")
    st.markdown("**Community Watcher** — live moderation dashboard.")

    st.divider()
    st.subheader("Controls")
    threshold = st.slider(
        "Escalation threshold",
        min_value=0.50, max_value=0.95, value=0.70, step=0.05,
        help="Posts below this Screener confidence are escalated to the LLM Adversarial Agent.",
    )
    speed = st.select_slider(
        "Stream speed",
        options=["slow (3s/post)", "normal (1.5s/post)", "fast (0.5s/post)", "instant"],
        value="normal (1.5s/post)",
    )
    speed_sec = {"slow (3s/post)": 3.0, "normal (1.5s/post)": 1.5,
                 "fast (0.5s/post)": 0.5, "instant": 0.0}[speed]

    st.divider()
    st.subheader("Feed source")
    feed_source = st.radio(
        "Choose feed",
        ["Simulated subreddit (30 posts)", "Custom paste"],
        index=0,
    )

    st.divider()
    start_button = st.button("▶ Start watching", type="primary", use_container_width=True)
    stop_button = st.button("⏸ Pause / Reset", use_container_width=True)

    st.divider()
    st.caption(
        "Sentinel AI · ISM 6561 final project · "
        "Not a diagnostic tool — flagged posts go to a human moderator."
    )


# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------

st.markdown("# 🛡️ Sentinel AI — Community Watcher")
st.caption(
    "Live monitoring of an incoming social-media feed. Posts are screened by a "
    "fine-tuned transformer; uncertain cases are escalated to an LLM Adversarial "
    "Agent. Concerning posts surface in the moderator queue on the right."
)


# ---------------------------------------------------------------------------
# Session state
# ---------------------------------------------------------------------------

if "feed_posts" not in st.session_state:
    st.session_state.feed_posts = []          # already-processed posts (history)
if "moderator_queue" not in st.session_state:
    st.session_state.moderator_queue = []     # flagged posts only
if "stats" not in st.session_state:
    st.session_state.stats = {"screened": 0, "escalated": 0, "flagged": 0}
if "is_running" not in st.session_state:
    st.session_state.is_running = False


# ---------------------------------------------------------------------------
# Stats row
# ---------------------------------------------------------------------------

stats = st.session_state.stats
c1, c2, c3, c4 = st.columns(4)
with c1:
    st.markdown(
        f'<div class="stat-card"><div class="stat-value">{stats["screened"]}</div>'
        f'<div class="stat-label">Posts screened</div></div>',
        unsafe_allow_html=True,
    )
with c2:
    st.markdown(
        f'<div class="stat-card"><div class="stat-value">{stats["escalated"]}</div>'
        f'<div class="stat-label">Escalated to LLM</div></div>',
        unsafe_allow_html=True,
    )
with c3:
    st.markdown(
        f'<div class="stat-card"><div class="stat-value">{stats["flagged"]}</div>'
        f'<div class="stat-label">Flagged for review</div></div>',
        unsafe_allow_html=True,
    )
with c4:
    rate = (stats["escalated"] / stats["screened"]) if stats["screened"] else 0
    st.markdown(
        f'<div class="stat-card"><div class="stat-value">{rate:.0%}</div>'
        f'<div class="stat-label">Escalation rate</div></div>',
        unsafe_allow_html=True,
    )

st.divider()


# ---------------------------------------------------------------------------
# Two-column layout: live feed | moderator queue
# ---------------------------------------------------------------------------

feed_col, queue_col = st.columns([3, 2])

with feed_col:
    st.markdown("### 📡 Live feed")
    feed_placeholder = st.container()

with queue_col:
    st.markdown("### 🚨 Moderator queue")
    queue_placeholder = st.container()


def render_feed_card(post: dict, verdict: dict) -> str:
    """Render a single post card in the feed."""
    klass = "flagged" if verdict["label"] == 1 else (
        "review" if verdict["escalated"] else "ok"
    )
    pill_class = f"verdict-{klass}"
    pill_text = "STRESSED" if verdict["label"] == 1 else "OK"
    escalated_badge = (
        '<span class="escalated-badge">LLM REVIEWED</span>'
        if verdict["escalated"] else ""
    )
    snippet = (post["text"][:240] + ("…" if len(post["text"]) > 240 else "")
               ).replace("<", "&lt;").replace(">", "&gt;")
    return (
        f'<div class="post-card {klass}">'
        f'<div class="post-meta">r/{post["subreddit"]} · u/{post["author"]} · '
        f'conf {verdict["confidence"]:.2f}{escalated_badge}'
        f'<span class="verdict-pill {pill_class}">{pill_text}</span></div>'
        f'<div class="post-text">{snippet}</div></div>'
    )


def render_queue_card(item: dict) -> str:
    """Render a single moderator-queue card."""
    snippet = (item["text"][:220] + ("…" if len(item["text"]) > 220 else "")
               ).replace("<", "&lt;").replace(">", "&gt;")
    src_badge = (
        '<span class="escalated-badge">LLM</span>'
        if item["source"] in ("adversarial", "consensus") else ""
    )
    return (
        f'<div class="post-card flagged">'
        f'<div class="post-meta">r/{item["subreddit"]} · u/{item["author"]} · '
        f'conf {item["confidence"]:.2f} · src {item["source"]}{src_badge}'
        f'<span class="verdict-pill verdict-flagged">FLAGGED</span></div>'
        f'<div class="post-text">{snippet}</div></div>'
    )


# Render whatever's already in state
with feed_placeholder:
    if not st.session_state.feed_posts:
        st.info("Click ▶ Start watching to begin the live feed.")
    else:
        for entry in reversed(st.session_state.feed_posts[-12:]):
            st.markdown(entry["html"], unsafe_allow_html=True)

with queue_placeholder:
    if not st.session_state.moderator_queue:
        st.success("✓ No posts flagged yet. Queue is clear.")
    else:
        for item in reversed(st.session_state.moderator_queue):
            st.markdown(render_queue_card(item), unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Reset handler
# ---------------------------------------------------------------------------

if stop_button:
    st.session_state.feed_posts = []
    st.session_state.moderator_queue = []
    st.session_state.stats = {"screened": 0, "escalated": 0, "flagged": 0}
    st.session_state.is_running = False
    st.rerun()


# ---------------------------------------------------------------------------
# Main streaming logic
# ---------------------------------------------------------------------------

def get_posts_to_stream() -> list[dict]:
    """Return the list of posts to feed through the pipeline."""
    if feed_source == "Simulated subreddit (30 posts)":
        from demo.sample_feed import get_feed
        return get_feed()
    return []


if start_button:
    if not CHECKPOINT_DIR.exists():
        st.error(
            f"DeBERTa checkpoint not found at `{CHECKPOINT_DIR}`. "
            "Run `notebooks/03_deberta_finetune.ipynb` (on a GPU) first."
        )
        st.stop()

    from src.agents.orchestrator import SentinelPipeline

    @st.cache_resource
    def get_pipeline(_threshold: float) -> SentinelPipeline:
        return SentinelPipeline(
            checkpoint_dir=CHECKPOINT_DIR,
            escalation_threshold=_threshold,
        )

    with st.spinner("Loading model..."):
        pipeline = get_pipeline(threshold)

    posts = get_posts_to_stream()
    if not posts:
        st.warning("No posts to stream.")
        st.stop()

    # Reset state for a fresh run
    st.session_state.feed_posts = []
    st.session_state.moderator_queue = []
    st.session_state.stats = {"screened": 0, "escalated": 0, "flagged": 0}

    progress = st.progress(0, text="Starting watcher...")

    for i, post in enumerate(posts):
        # Run the multi-agent pipeline on the post
        trace = pipeline.run(post["text"])

        verdict = {
            "label": trace.final.label,
            "confidence": trace.final.confidence,
            "escalated": trace.escalated,
            "source": trace.final.source,
        }

        # Append to feed
        st.session_state.feed_posts.append({
            "post": post,
            "verdict": verdict,
            "html": render_feed_card(post, verdict),
        })

        # Update stats
        st.session_state.stats["screened"] += 1
        if trace.escalated:
            st.session_state.stats["escalated"] += 1
        if trace.final.label == 1:
            st.session_state.stats["flagged"] += 1
            # Add to moderator queue
            st.session_state.moderator_queue.append({
                "subreddit": post["subreddit"],
                "author": post["author"],
                "text": post["text"],
                "confidence": trace.final.confidence,
                "source": trace.final.source,
                "posted_at": post["posted_at"].isoformat(),
            })

        # Update progress + visible cards
        progress.progress(
            (i + 1) / len(posts),
            text=f"Screened {i + 1}/{len(posts)} posts · "
                 f"{st.session_state.stats['flagged']} flagged · "
                 f"{st.session_state.stats['escalated']} escalated",
        )

        # Re-render the visible feed and queue (last N items)
        with feed_placeholder:
            feed_placeholder.empty()
            for entry in reversed(st.session_state.feed_posts[-12:]):
                st.markdown(entry["html"], unsafe_allow_html=True)

        with queue_placeholder:
            queue_placeholder.empty()
            if not st.session_state.moderator_queue:
                st.success("✓ No posts flagged yet. Queue is clear.")
            else:
                for item in reversed(st.session_state.moderator_queue):
                    st.markdown(render_queue_card(item), unsafe_allow_html=True)

        if speed_sec > 0:
            time.sleep(speed_sec)

    progress.empty()
    st.success(
        f"✓ Stream complete. Screened {st.session_state.stats['screened']} posts, "
        f"flagged {st.session_state.stats['flagged']} for moderator review, "
        f"escalated {st.session_state.stats['escalated']} to the LLM."
    )
