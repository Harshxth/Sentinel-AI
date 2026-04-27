"""
Sentinel AI — Community Watcher

A live moderator dashboard for r/QuietRoom, a fictional mental-health support
community. Watches a stream of incoming posts, classifies each one through the
Sentinel multi-agent pipeline, and surfaces concerning posts in a moderator
queue with full per-user profile review.

Run:
    streamlit run demo/community_watcher.py

What you'll see:
    - Top: live stats (posts screened, escalated to LLM, flagged for review)
    - Left: live feed of incoming posts
    - Right: moderator queue — flagged posts only
    - Click a flagged post to expand its profile review:
        * Account age, karma, flair, bio
        * Full post history in this community with risk classifications
        * Risk trajectory chart (line chart of risk over time)
        * Recommended moderator action

This UI is a thin wrapper on the same fine-tuned model that scored 0.79687 on
the SoAI 2023 stress detection Kaggle leaderboard (#2 of 19 teams).
"""
from __future__ import annotations

import sys
import time
from dataclasses import dataclass
from pathlib import Path

import streamlit as st
import pandas as pd
import altair as alt

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

CHECKPOINT_DIR = PROJECT_ROOT / "models" / "deberta_finetuned"

# ---------------------------------------------------------------------------
# Page config + styling
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="Sentinel AI — r/QuietRoom Watcher",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
      .main > div { max-width: 1500px; }

      .stat-card {
          background: #f8fafc;
          border: 1px solid #e2e8f0;
          border-radius: 10px;
          padding: 14px 18px;
          text-align: center;
      }
      .stat-value { font-size: 2rem; font-weight: 800; color: #1e293b; }
      .stat-label { color: #64748b; font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.06em; }

      .post-card {
          background: #ffffff;
          border: 1px solid #e2e8f0;
          border-radius: 8px;
          padding: 12px 16px;
          margin-bottom: 10px;
          box-shadow: 0 1px 2px rgba(0,0,0,0.04);
      }
      .post-card.ok      { border-left: 4px solid #22c55e; }
      .post-card.review  { border-left: 4px solid #f97316; }
      .post-card.flagged { border-left: 4px solid #ef4444; background: #fef2f2; }

      .post-meta { color: #64748b; font-size: 0.78rem; margin-bottom: 4px; }
      .post-text { color: #1e293b; font-size: 0.94rem; line-height: 1.45; }

      .verdict-pill {
          display: inline-block; padding: 2px 10px; border-radius: 999px;
          font-size: 0.78rem; font-weight: 700; margin-left: 6px;
      }
      .verdict-ok      { background: #dcfce7; color: #166534; }
      .verdict-review  { background: #ffedd5; color: #9a3412; }
      .verdict-flagged { background: #fee2e2; color: #991b1b; }

      .escalated-badge {
          display: inline-block; padding: 1px 7px; border-radius: 4px;
          background: #e0e7ff; color: #3730a3; font-size: 0.7rem;
          margin-left: 6px;
      }

      .profile-header {
          display: flex; justify-content: space-between; align-items: center;
          padding: 8px 0; border-bottom: 1px solid #e2e8f0; margin-bottom: 12px;
      }
      .profile-name { font-size: 1.1rem; font-weight: 700; color: #1e293b; }
      .profile-meta { color: #64748b; font-size: 0.85rem; }

      .recommend-card {
          background: #fef2f2; border: 1px solid #ef4444; border-radius: 8px;
          padding: 12px 16px; margin: 12px 0; color: #7f1d1d;
      }
      .recommend-card .label {
          color: #b91c1c; font-size: 0.78rem; text-transform: uppercase;
          letter-spacing: 0.06em; margin-bottom: 4px;
      }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Sidebar — controls
# ---------------------------------------------------------------------------

from demo.sample_feed import (
    COMMUNITY,
    COMMUNITY_DESCRIPTION,
    get_feed,
    get_user_post_history,
    get_user_profile,
)

with st.sidebar:
    st.title("🛡️ Sentinel AI")
    st.markdown(
        f"**Community Watcher** — moderator dashboard for `r/{COMMUNITY}`.\n\n"
        f"_{COMMUNITY_DESCRIPTION}_"
    )

    st.divider()
    st.subheader("Pipeline controls")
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
    start_button = st.button("▶ Start watching", type="primary", use_container_width=True)
    stop_button = st.button("⏸ Reset", use_container_width=True)

    st.divider()
    st.caption(
        "Same fine-tuned RoBERTa model scored 0.79687 on Kaggle private "
        "leaderboard (#2 of 19). Not a diagnostic tool — flagged posts go "
        "to a human moderator."
    )


# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------

st.markdown(f"# 🛡️ r/{COMMUNITY} — Live Moderator Watch")
st.caption(
    "Sentinel AI screens every incoming post. Confident classifications stay quiet; "
    "uncertain posts escalate to the LLM Adversarial Agent for masked-distress review. "
    "Click any flagged post for a full user profile review."
)


# ---------------------------------------------------------------------------
# Session state
# ---------------------------------------------------------------------------

if "all_processed" not in st.session_state:
    st.session_state.all_processed = []   # every processed (post, verdict) tuple
if "moderator_queue" not in st.session_state:
    st.session_state.moderator_queue = []  # flagged-only post IDs (for ordering)
if "verdicts_by_id" not in st.session_state:
    st.session_state.verdicts_by_id = {}   # post_id -> verdict dict
if "stats" not in st.session_state:
    st.session_state.stats = {"screened": 0, "escalated": 0, "flagged": 0}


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
# Helper: render a feed card
# ---------------------------------------------------------------------------

def render_feed_card(post: dict, verdict: dict) -> str:
    klass = "flagged" if verdict["label"] == 1 else (
        "review" if verdict["escalated"] else "ok"
    )
    pill_text = "STRESSED" if verdict["label"] == 1 else "OK"
    pill_class = f"verdict-{klass}"
    escalated_badge = (
        '<span class="escalated-badge">LLM REVIEWED</span>' if verdict["escalated"] else ""
    )
    snippet = (post["text"][:240] + ("…" if len(post["text"]) > 240 else "")
               ).replace("<", "&lt;").replace(">", "&gt;")
    posted = post["posted_at"].strftime("%b %d, %I:%M %p")
    return (
        f'<div class="post-card {klass}">'
        f'<div class="post-meta">u/{post["author"]} · {posted} · '
        f'↑{post["score"]} · 💬{post["num_comments"]} · '
        f'conf {verdict["confidence"]:.2f}{escalated_badge}'
        f'<span class="verdict-pill {pill_class}">{pill_text}</span></div>'
        f'<div class="post-text">{snippet}</div></div>'
    )


# ---------------------------------------------------------------------------
# Helper: profile drawer for a flagged post
# ---------------------------------------------------------------------------

def recommend_action(history: list[dict], verdicts: dict) -> tuple[str, str]:
    """Return (severity_label, recommended_action) based on user's history."""
    flagged = [p for p in history if verdicts.get(p["id"], {}).get("label") == 1]
    n_flagged = len(flagged)
    n_total = len(history)
    if n_total == 0:
        return ("UNKNOWN", "No prior history.")
    if n_flagged >= 3:
        return (
            "HIGH",
            "Three or more flagged posts in the last 30 days. "
            "Escalate to senior moderator. Consider direct outreach with crisis resources "
            "(988 Suicide & Crisis Lifeline, Crisis Text Line: HOME to 741741).",
        )
    if n_flagged >= 2:
        return (
            "MEDIUM",
            "Pattern of distress posts. Send supportive DM with mental-health resources. "
            "Monitor for further escalation.",
        )
    if n_flagged >= 1:
        return (
            "LOW",
            "Single flagged post. Add to weekly review list; check for follow-up posts.",
        )
    return ("LOW", "First flagged post for this user. Manual review recommended.")


def render_user_profile_drawer(post: dict):
    """Render an expandable profile review for a flagged post's author."""
    author = post["author"]
    profile = get_user_profile(author)

    user_history = [
        entry for entry in st.session_state.all_processed
        if entry["post"]["author"] == author
    ]

    # Sort chronologically
    user_history.sort(key=lambda e: e["post"]["posted_at"])

    if profile is None:
        st.warning(f"No profile data for u/{author}.")
        return

    # Header
    st.markdown(
        f'<div class="profile-header">'
        f'<div><span class="profile-name">u/{profile.username}</span> '
        f'<span class="profile-meta">· {profile.flair or "no flair"}</span></div>'
        f'<div class="profile-meta">'
        f'{profile.account_age_days}d old · {profile.karma} karma'
        f'</div></div>',
        unsafe_allow_html=True,
    )

    if profile.bio:
        st.markdown(f"_{profile.bio}_")

    # Recommended action
    severity, action = recommend_action(
        [e["post"] for e in user_history], st.session_state.verdicts_by_id,
    )
    severity_color = {"HIGH": "#ef4444", "MEDIUM": "#f97316", "LOW": "#eab308"}.get(
        severity, "#94a3b8"
    )
    st.markdown(
        f'<div class="recommend-card">'
        f'<div class="label">Recommended action · severity '
        f'<b style="color:{severity_color};">{severity}</b></div>'
        f'<div>{action}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    # Risk trajectory
    if len(user_history) >= 2:
        st.markdown("**Risk trajectory** (this user's posts in r/QuietRoom)")
        traj_df = pd.DataFrame([
            {
                "posted_at": e["post"]["posted_at"],
                "risk": e["verdict"]["confidence"] if e["verdict"]["label"] == 1
                else 1 - e["verdict"]["confidence"],
                "label": "stressed" if e["verdict"]["label"] == 1 else "ok",
            }
            for e in user_history
        ])
        line = (
            alt.Chart(traj_df)
            .mark_line(point=True, color="#6366f1", strokeWidth=2)
            .encode(
                x=alt.X("posted_at:T", title="Posted at"),
                y=alt.Y("risk:Q", title="P(stressed)", scale=alt.Scale(domain=[0, 1])),
                tooltip=["posted_at:T", "risk:Q", "label:N"],
            )
            .properties(height=150)
        )
        threshold_line = (
            alt.Chart(pd.DataFrame({"y": [0.5]}))
            .mark_rule(color="#ef4444", strokeDash=[4, 4])
            .encode(y="y:Q")
        )
        st.altair_chart(line + threshold_line, use_container_width=True)

    # Full history list
    st.markdown(f"**Post history** ({len(user_history)} post{'s' if len(user_history) != 1 else ''})")
    for entry in reversed(user_history):
        p, v = entry["post"], entry["verdict"]
        st.markdown(render_feed_card(p, v), unsafe_allow_html=True)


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


def repaint_feed():
    feed_placeholder.empty()
    with feed_placeholder:
        if not st.session_state.all_processed:
            st.info("Click ▶ Start watching in the sidebar to begin streaming r/QuietRoom posts.")
        else:
            for entry in reversed(st.session_state.all_processed[-15:]):
                st.markdown(
                    render_feed_card(entry["post"], entry["verdict"]),
                    unsafe_allow_html=True,
                )


def repaint_queue():
    queue_placeholder.empty()
    with queue_placeholder:
        if not st.session_state.moderator_queue:
            st.success("✓ No posts flagged. Queue is clear.")
        else:
            # Show flagged in reverse chronological order
            flagged_entries = [
                e for e in reversed(st.session_state.all_processed)
                if e["verdict"]["label"] == 1
            ]
            for entry in flagged_entries:
                p, v = entry["post"], entry["verdict"]
                with st.expander(
                    f"u/{p['author']} · {p['posted_at'].strftime('%b %d')} "
                    f"· conf {v['confidence']:.2f}",
                    expanded=False,
                ):
                    render_user_profile_drawer(p)


repaint_feed()
repaint_queue()


# ---------------------------------------------------------------------------
# Reset handler
# ---------------------------------------------------------------------------

if stop_button:
    st.session_state.all_processed = []
    st.session_state.moderator_queue = []
    st.session_state.verdicts_by_id = {}
    st.session_state.stats = {"screened": 0, "escalated": 0, "flagged": 0}
    st.rerun()


# ---------------------------------------------------------------------------
# Main streaming logic
# ---------------------------------------------------------------------------

if start_button:
    if not CHECKPOINT_DIR.exists():
        st.error(
            f"DeBERTa checkpoint not found at `{CHECKPOINT_DIR}`. "
            "Run `notebooks/03_deberta_finetune.ipynb` first."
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

    posts = get_feed()
    if not posts:
        st.warning("No posts to stream.")
        st.stop()

    # Reset state for a fresh run
    st.session_state.all_processed = []
    st.session_state.moderator_queue = []
    st.session_state.verdicts_by_id = {}
    st.session_state.stats = {"screened": 0, "escalated": 0, "flagged": 0}

    progress = st.progress(0, text="Starting watcher...")

    for i, post in enumerate(posts):
        trace = pipeline.run(post["text"])

        verdict = {
            "label": trace.final.label,
            "confidence": trace.final.confidence,
            "escalated": trace.escalated,
            "source": trace.final.source,
        }

        st.session_state.verdicts_by_id[post["id"]] = verdict
        st.session_state.all_processed.append({"post": post, "verdict": verdict})

        st.session_state.stats["screened"] += 1
        if trace.escalated:
            st.session_state.stats["escalated"] += 1
        if trace.final.label == 1:
            st.session_state.stats["flagged"] += 1
            st.session_state.moderator_queue.append(post["id"])

        progress.progress(
            (i + 1) / len(posts),
            text=f"Screened {i + 1}/{len(posts)} · "
                 f"{st.session_state.stats['flagged']} flagged · "
                 f"{st.session_state.stats['escalated']} escalated to LLM",
        )

        # Repaint live
        repaint_feed()
        repaint_queue()

        if speed_sec > 0:
            time.sleep(speed_sec)

    progress.empty()
    st.success(
        f"✓ Stream complete. Screened {st.session_state.stats['screened']} posts, "
        f"flagged {st.session_state.stats['flagged']} for moderator review, "
        f"escalated {st.session_state.stats['escalated']} to the LLM. "
        f"Click any flagged post in the queue to see the user's full profile."
    )
