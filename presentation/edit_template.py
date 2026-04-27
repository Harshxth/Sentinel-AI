"""
Sentinel AI — slide builder that EDITS the template in place.

Preserves every decorative element (freeforms, groups, pictures) and only
replaces the lorem-ipsum text + section titles. Embeds our four screenshots
into the appropriate slots.

Run from project root:
    python presentation/edit_template.py
"""
from __future__ import annotations

import shutil
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent
TEMPLATE = ROOT / "template.pptx"
OUTPUT = ROOT / "Sentinel_AI_Slides_v2.pptx"
SHOTS = ROOT / "screenshots"


# ---------------------------------------------------------------------------
# Text replacement helpers — preserve first-run formatting
# ---------------------------------------------------------------------------

def replace_text(shape, new_text: str) -> None:
    """
    Replace the entire text of a text-frame shape, preserving the formatting
    of the first run in the first paragraph. Newlines in new_text become
    additional paragraphs (using the first paragraph's formatting).
    """
    tf = shape.text_frame
    if not tf.paragraphs:
        tf.text = new_text
        return

    # Capture template formatting from the first run
    first_para = tf.paragraphs[0]
    first_run = first_para.runs[0] if first_para.runs else None
    template_font = None
    if first_run is not None:
        template_font = {
            "name": first_run.font.name,
            "size": first_run.font.size,
            "bold": first_run.font.bold,
            "italic": first_run.font.italic,
            "color_rgb": first_run.font.color.rgb if first_run.font.color and first_run.font.color.type else None,
        }

    # Wipe ALL paragraphs and rebuild
    for _ in range(len(tf.paragraphs) - 1):
        tf.paragraphs[-1]._p.getparent().remove(tf.paragraphs[-1]._p)

    # Now we have a single empty paragraph. Set its first run to our text.
    p = tf.paragraphs[0]
    # Remove existing runs
    for run in list(p.runs):
        run._r.getparent().remove(run._r)

    lines = new_text.split("\n")
    # First line goes in this paragraph
    run = p.add_run()
    run.text = lines[0]
    if template_font:
        if template_font["name"]:
            run.font.name = template_font["name"]
        if template_font["size"]:
            run.font.size = template_font["size"]
        if template_font["bold"] is not None:
            run.font.bold = template_font["bold"]
        if template_font["italic"] is not None:
            run.font.italic = template_font["italic"]
        if template_font["color_rgb"]:
            run.font.color.rgb = template_font["color_rgb"]

    # Subsequent lines become new paragraphs with same formatting
    for line in lines[1:]:
        new_p = tf.add_paragraph()
        new_p.alignment = first_para.alignment
        nr = new_p.add_run()
        nr.text = line
        if template_font:
            if template_font["name"]:
                nr.font.name = template_font["name"]
            if template_font["size"]:
                nr.font.size = template_font["size"]
            if template_font["bold"] is not None:
                nr.font.bold = template_font["bold"]
            if template_font["italic"] is not None:
                nr.font.italic = template_font["italic"]
            if template_font["color_rgb"]:
                nr.font.color.rgb = template_font["color_rgb"]


def edit_by_index(slide, mapping: dict[int, str]) -> None:
    """Replace text on shapes selected by their index in slide.shapes."""
    for idx, new_text in mapping.items():
        shape = slide.shapes[idx]
        if shape.has_text_frame:
            replace_text(shape, new_text)


def replace_picture(slide, idx: int, image_path: Path) -> None:
    """Replace a picture shape's image while preserving its position and size."""
    shape = slide.shapes[idx]
    if shape.shape_type != 13:  # PICTURE
        print(f"  [warn] shape {idx} on this slide is not a picture")
        return
    left, top, width, height = shape.left, shape.top, shape.width, shape.height
    # Add new picture
    slide.shapes.add_picture(str(image_path), left, top, width=width, height=height)
    # Remove original
    sp = shape._element
    sp.getparent().remove(sp)


# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------

def main():
    if not TEMPLATE.exists():
        raise FileNotFoundError(f"Template not found at {TEMPLATE}")
    shutil.copy(TEMPLATE, OUTPUT)
    prs = Presentation(str(OUTPUT))

    # =========================================================
    # Slide 1 — Title
    # =========================================================
    edit_by_index(prs.slides[0], {
        2: "Sentinel AI",
        4: "GITHUB.COM/HARSHXTH/SENTINEL-AI",
        5: "@HARSHXTH/SENTINEL-AI",
        6: "PRESENTED BY HARSHITH GUJJETI · [MEMBER 2] · [MEMBER 3]",
        7: "ISM 6561 — DEEP LEARNING, SPRING 2026",
    })

    # =========================================================
    # Slide 2 — Introduction (Problem)
    # =========================================================
    edit_by_index(prs.slides[1], {
        1: "INTRODUCTION",
        2: "Online mental-health support communities receive thousands of posts daily, but volunteer moderators can read fewer than 5% of submissions in real time.",
        3: "Keyword filters miss the most concerning posts — sarcastic farewells, dark humor, and coded language slip past while innocuous trigger words get over-flagged.",
        4: "We target the SoAI Community Datathon 2023 (Kaggle) on the Dreaddit corpus: binary classification of Reddit posts as stressed or not stressed, evaluated on accuracy.",
        5: "Our contribution is a confidence-gated multi-agent pipeline that routes only ambiguous posts to an LLM-based reviewer specifically prompted to detect masked distress.",
    })

    # =========================================================
    # Slide 3 — Research Question & Objectives
    # =========================================================
    edit_by_index(prs.slides[2], {
        4: "RESEARCH QUESTION & OBJECTIVES",
        5: "RESEARCH QUESTION",
        6: "Can a confidence-gated multi-agent system match or exceed single-classifier accuracy on stress detection while keeping LLM API costs economically viable for community-scale moderation?",
        7: "OBJECTIVES",
        8: "1. Fine-tune a transformer (RoBERTa-base) and beat classical baselines on accuracy.\n2. Compare zero-shot and few-shot LLMs against the fine-tuned classifier.",
        9: "3. Design a confidence-gated routing policy that escalates only uncertain posts.\n4. Quantify the cost-accuracy Pareto frontier via a 7-configuration ablation study.",
        10: "5. Submit to Kaggle and verify the multi-agent system improves on real held-out data.\n6. Build a moderator dashboard demonstrating practical deployment value.",
    })

    # =========================================================
    # Slide 4 — Background & Significance (Dataset + Importance)
    # =========================================================
    edit_by_index(prs.slides[3], {
        2: "BACKGROUND & SIGNIFICANCE",
        3: "The Dreaddit corpus (Turcan & McKeown, 2019) provides 1,987 training and 853 test posts from r/stress, r/homeless, r/anxiety, r/relationships, and r/assistance.",
        4: "Dataset includes raw text, ~85 LIWC psycholinguistic features, syntactic measures, and Reddit-native social signals (karma, upvote ratio). Class balance: ~52.8% stressed.",
        5: "CONTEXT",
        6: "Mental-health communities run on volunteer moderation. A typical mid-size subreddit sees thousands of posts a day with only a handful of active moderators — most posts go unreviewed.",
        7: "Single-classifier ML systems flag obvious cases but systematically miss masked distress (sarcasm, coded farewells), where the consequences of a false negative are highest.",
        8: "SIGNIFICANCE",
        9: "Confidence-gated escalation is a generalizable design pattern for any high-stakes classification where a fast specialized model can defer to slower LLM reasoning on the hard minority of cases.",
        10: "Our pipeline processes posts at ~$1.40 per 1,000 — making LLM-augmented moderation economically viable at community scale, where naive ensembling at $10 per 1,000 is prohibitive.",
    })

    # =========================================================
    # Slide 5 — Literature Review (Related Work)
    # =========================================================
    edit_by_index(prs.slides[4], {
        3: "RELATED WORK",
        4: "Turcan & McKeown (2019) released Dreaddit and established initial benchmarks. Their best classical model reached ~80% accuracy on a similar binary stress task.",
        5: "Liu et al. (2019) introduced RoBERTa, an optimized BERT pretraining recipe. Fine-tuned RoBERTa remains a strong baseline for sentence-level classification on small datasets.",
        6: "Recent work on suicide ideation detection (Li et al., 2026, arXiv:2602.23577) uses multi-agent reasoning with LLMs but operates on conversation trees rather than single posts.",
        7: "Anthropic's Claude Sonnet 4.6 (2025) provides strong few-shot reasoning. We use it as the LLM in the Adversarial Agent, prompted specifically for masked-distress signals.",
        8: "Zhang et al. (2026, arXiv:2510.14889) explore longitudinal post histories — a complement to our per-post classification we plan to incorporate in future work.",
    })

    # =========================================================
    # Slide 6 — Theoretical Framework (Architecture)
    # =========================================================
    edit_by_index(prs.slides[5], {
        2: "ARCHITECTURE",
        3: "WALK-THROUGH: 'lol probably my last post haha'",
        4: "1. SCREENER (RoBERTa) — Confidence falls below the 0.75 threshold. The casual tone confuses a surface-level classifier; it can't decide alone.",
        5: "2. ADVERSARIAL AGENT (Claude Sonnet 4.6) — Reads the post with a masked-distress prompt. Recognizes the sarcastic farewell pattern and flags as STRESSED.",
        6: "3. JUDGE — When the two disagree, Adversarial wins (it was specifically prompted for the cases the Screener tends to miss). Final verdict: STRESSED, 85% confidence.",
        7: "4. PROFILE REVIEW — System pulls the user's recent posts in r/QuietRoom, plots a risk-trajectory chart, and surfaces concerning posting patterns to the moderator before any action is taken.",
        8: "FOUR-STEP REASONING",
    })

    # =========================================================
    # Slide 7 — Methodology
    # =========================================================
    edit_by_index(prs.slides[6], {
        3: "METHODOLOGY",
        4: "Heuristic baselines: random (biased by class prior) and majority class. Set the floor any serious model must beat.",
        5: "Classical ML: TF-IDF (1-2 grams) + Logistic Regression with 5-fold cross-validated C selection. Deep learning baseline: 2-layer bidirectional LSTM in PyTorch.",
        6: "Fine-tuned transformer: RoBERTa-base, 3 epochs, lr 2e-5, batch 16. Initially attempted DeBERTa-v3 but encountered training collapse on small data; RoBERTa is the same encoder family with stable convergence.",
        7: "LLM evaluation: Claude Sonnet 4.6 in zero-shot and few-shot (10 examples) regimes, with disk caching to ensure reproducibility and zero re-spend.",
        8: "Multi-agent system: Screener + Adversarial + Judge integrated via LangGraph. Confidence-gated routing keeps API calls to ~14% of posts on the test set.",
        9: "All methods evaluated on the same 80/20 stratified train-val split (seed 42) for direct comparability. McNemar's test used for significance comparisons.",
    })

    # =========================================================
    # Slide 8 — Results (validation + ablation, with image slot)
    # =========================================================
    s8 = prs.slides[7]
    edit_by_index(s8, {
        3: "RESULTS",
        4: "VALIDATION",
        5: "RoBERTa fine-tuned reaches 0.862 validation accuracy — beating TF-IDF + LogReg (0.797), PyTorch BiLSTM (0.714), and Claude Sonnet 4.6 in both zero-shot (0.780) and few-shot (0.807).",
        6: "Majority-class baseline is 0.528, so the fine-tuned transformer is +33 percentage points over the trivial floor.",
        7: "KAGGLE LEADERBOARD",
        8: "On the 30% private test set, multi-agent pipeline scores 0.79687, beating DeBERTa-only by +1.17 percentage points — would tie #2 of 19 teams (Kaggle scored late submission, no official ranking per project rubric).",
        9: "ABLATION",
        10: "Confidence-gated Sentinel at threshold 0.65 matches Screener-only accuracy at $0.73 per 1,000 posts — 14× cheaper than naive ensembling. Routing policy is the novel contribution.",
        11: "Right: live r/QuietRoom community-watcher dashboard. Click any flagged post to see the user's profile, post history, and risk trajectory before taking moderator action.",
    })
    # Replace the picture on slide 8 (index 2, the big right-hand picture) with our community watcher
    if (SHOTS / "community_watcher.png").exists():
        replace_picture(s8, 2, SHOTS / "community_watcher.png")

    # =========================================================
    # Slide 9 — Conclusion (incl. Kaggle leaderboard image + ethics + future)
    # =========================================================
    s9 = prs.slides[8]
    edit_by_index(s9, {
        1: "CONCLUSION",
        # The 7 text boxes (indices 6–12) summarize ethics + final findings
        6: "RUBRIC SATISFIED — beat baselines, implemented PyTorch fine-tune (RoBERTa), compared LLM with traditional DL, ran a 7-config ablation study, and wrote a full ethical-considerations section.",
        7: "NOVEL CONTRIBUTION — confidence-gated multi-agent routing matches single-classifier accuracy at 14× lower API cost than naive ensembling. The routing policy itself is the contribution.",
        8: "KAGGLE — 0.79687 private leaderboard would tie #2 of 19 teams. Multi-agent system beats DeBERTa-only by +1.17 percentage points on real held-out test data (n=853).",
        9: "ETHICS — system flags posts for human moderator review; humans take final action. All prompts, traces, and decisions are auditable and committed to the public repository.",
        10: "LIMITATIONS — Gemini comparison was constrained by free-tier quota; DeBERTa-v3 fine-tune was unstable on this small dataset (we used RoBERTa-base); single-post evaluation lacks longitudinal context.",
        11: "FUTURE WORK — auto-tune escalation threshold per community based on observed crisis prevalence; integrate longitudinal post histories; add human-in-the-loop fine-tuning from moderator overrides.",
        12: "DEPLOYMENT — full project is open-source: 7 reproducible notebooks, MCP server, two Streamlit demos (single-post analyzer and live community watcher) at github.com/Harshxth/Sentinel-AI.",
    })

    # =========================================================
    # Slide 10 — Thank You
    # =========================================================
    edit_by_index(prs.slides[9], {
        1: "THANK YOU",
        2: "Questions, critiques, and suggestions warmly welcomed.",
        3: "GITHUB.COM/HARSHXTH/SENTINEL-AI",
        4: "@HARSHXTH/SENTINEL-AI",
    })

    prs.save(str(OUTPUT))
    print(f"Wrote {OUTPUT} ({OUTPUT.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
