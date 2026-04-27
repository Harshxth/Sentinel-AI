/**
 * Sentinel AI — Slide deck generator (12 slides, light theme).
 * Run: node presentation/build_slides.js
 */
const pptxgen = require("pptxgenjs");
const path = require("path");

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5 inches
pres.author = "Harshith Gujjeti";
pres.title = "Sentinel AI: Multi-Agent Stress Detection";

// ----------------------------------------------------------------------------
// Color palette — Slate Trust (calm, professional, mental-health appropriate)
// ----------------------------------------------------------------------------
const C = {
  navy:      "1E2761",
  slate:     "2C5282",
  teal:      "4A90A4",
  sage:      "84B59F",
  warm:      "F4A261",
  red:       "DC2626",
  green:     "16A34A",
  amber:     "F59E0B",
  bg:        "FFFFFF",
  bgLight:   "F8FAFC",
  bgCard:    "F1F5F9",
  border:    "E2E8F0",
  text:      "1E293B",
  textMuted: "64748B",
  white:     "FFFFFF",
};

const FONT_HEAD = "Calibri";
const FONT_BODY = "Calibri";

// Reusable slide title
function addTitle(slide, title, subtitle) {
  slide.addText(title, {
    x: 0.5, y: 0.35, w: 12.3, h: 0.7,
    fontSize: 32, bold: true, color: C.navy, fontFace: FONT_HEAD,
  });
  if (subtitle) {
    slide.addText(subtitle, {
      x: 0.5, y: 1.0, w: 12.3, h: 0.4,
      fontSize: 14, italic: true, color: C.textMuted, fontFace: FONT_BODY,
    });
  }
  // Subtle horizontal divider (not under-title accent line)
  slide.addShape("line", {
    x: 0.5, y: subtitle ? 1.45 : 1.15, w: 1.2, h: 0,
    line: { color: C.warm, width: 3 },
  });
}

function addFooter(slide, slideNum) {
  slide.addText("Sentinel AI · ISM 6561 Spring 2026", {
    x: 0.5, y: 7.05, w: 8, h: 0.3,
    fontSize: 9, color: C.textMuted, fontFace: FONT_BODY,
  });
  slide.addText(String(slideNum), {
    x: 12.5, y: 7.05, w: 0.4, h: 0.3,
    fontSize: 9, color: C.textMuted, fontFace: FONT_BODY,
    align: "right",
  });
}

// ============================================================================
// Slide 1 — Title (dark)
// ============================================================================
{
  const s = pres.addSlide();
  s.background = { color: C.navy };

  // Big shield icon (geometric)
  s.addShape("rect", {
    x: 0.0, y: 0.0, w: 13.33, h: 7.5,
    fill: { color: C.navy }, line: { color: C.navy },
  });

  // Decorative side block
  s.addShape("rect", {
    x: 11.0, y: 0.0, w: 2.33, h: 7.5,
    fill: { color: C.slate }, line: { color: C.slate },
  });

  // Logo mark
  s.addText("🛡️", {
    x: 0.7, y: 0.6, w: 1.2, h: 1.2,
    fontSize: 60, color: C.warm, align: "left",
  });

  // Title
  s.addText("Sentinel AI", {
    x: 0.7, y: 2.0, w: 10, h: 1.2,
    fontSize: 60, bold: true, color: C.white, fontFace: FONT_HEAD,
  });
  s.addText("Multi-Agent Stress Detection in Social Media", {
    x: 0.7, y: 3.2, w: 10, h: 0.6,
    fontSize: 24, color: C.warm, italic: true, fontFace: FONT_BODY,
  });

  // Subtitle
  s.addText("Confidence-Gated LLM Escalation for Cost-Aware Mental Health Classification", {
    x: 0.7, y: 4.0, w: 10, h: 0.5,
    fontSize: 16, color: C.bgLight, fontFace: FONT_BODY,
  });

  // Course + team
  s.addText("ISM 6561 — Deep Learning, Spring 2026", {
    x: 0.7, y: 5.3, w: 10, h: 0.4,
    fontSize: 14, color: C.bgLight, bold: true, fontFace: FONT_BODY,
  });
  s.addText("Team: Harshith Gujjeti · [Member 2] · [Member 3]", {
    x: 0.7, y: 5.7, w: 10, h: 0.4,
    fontSize: 13, color: C.bgLight, fontFace: FONT_BODY,
  });
  s.addText("github.com/Harshxth/Sentinel-AI", {
    x: 0.7, y: 6.1, w: 10, h: 0.4,
    fontSize: 12, color: C.warm, italic: true, fontFace: FONT_BODY,
  });
}

// ============================================================================
// Slide 2 — The Problem
// ============================================================================
{
  const s = pres.addSlide();
  s.background = { color: C.bg };
  addTitle(s, "Why mental-health detection is hard online",
    "The volume problem, the subtlety problem, and the over-confidence problem");

  // Three big stats
  const statY = 2.0;
  const stats = [
    { num: "5%", label: "Of posts are seen by\nhuman moderators", color: C.slate },
    { num: "20×", label: "Volume per moderator\nvs. attention budget", color: C.teal },
    { num: "?",   label: "Posts with masked\ndistress slip past filters", color: C.red },
  ];
  stats.forEach((stat, i) => {
    const x = 0.5 + i * 4.3;
    s.addShape("roundRect", {
      x, y: statY, w: 4.0, h: 2.0,
      fill: { color: C.bgCard }, line: { color: C.border, width: 1 },
      rectRadius: 0.15,
    });
    s.addText(stat.num, {
      x, y: statY + 0.15, w: 4.0, h: 0.9,
      fontSize: 64, bold: true, color: stat.color, fontFace: FONT_HEAD, align: "center",
    });
    s.addText(stat.label, {
      x: x + 0.2, y: statY + 1.15, w: 3.6, h: 0.7,
      fontSize: 12, color: C.textMuted, fontFace: FONT_BODY, align: "center",
    });
  });

  // What slips past
  s.addText("Examples that defeat keyword filters:", {
    x: 0.5, y: 4.5, w: 12, h: 0.4,
    fontSize: 16, bold: true, color: C.text, fontFace: FONT_BODY,
  });
  const examples = [
    ["lol probably my last post for a while haha", "Sarcastic farewell"],
    ["thanks for everything yall, take care", "Coded goodbye language"],
    ["my therapist asked what I do for fun. We both knew the answer.", "Dark humor"],
  ];
  examples.forEach((ex, i) => {
    const y = 5.0 + i * 0.5;
    s.addText(`"${ex[0]}"`, {
      x: 0.7, y, w: 8.5, h: 0.4,
      fontSize: 13, color: C.text, italic: true, fontFace: FONT_BODY,
    });
    s.addText(ex[1], {
      x: 9.3, y, w: 3.5, h: 0.4,
      fontSize: 11, color: C.warm, bold: true, fontFace: FONT_BODY,
    });
  });

  addFooter(s, 2);
}

// ============================================================================
// Slide 3 — Dataset
// ============================================================================
{
  const s = pres.addSlide();
  s.background = { color: C.bg };
  addTitle(s, "Dataset & Task",
    "SoAI Community Datathon 2023 (Kaggle) · Dreaddit corpus");

  // Left: task summary
  s.addText("Task", {
    x: 0.5, y: 1.7, w: 6, h: 0.4,
    fontSize: 14, bold: true, color: C.slate, fontFace: FONT_BODY,
  });
  s.addText([
    { text: "Binary classification ", options: { bold: true } },
    { text: "of Reddit posts: stressed (1) or not stressed (0). " },
    { text: "Metric: ", options: { bold: true } },
    { text: "accuracy." },
  ], {
    x: 0.5, y: 2.1, w: 6, h: 0.7,
    fontSize: 13, color: C.text, fontFace: FONT_BODY,
  });

  s.addText("Source", {
    x: 0.5, y: 3.0, w: 6, h: 0.4,
    fontSize: 14, bold: true, color: C.slate, fontFace: FONT_BODY,
  });
  s.addText("Dreaddit corpus (Turcan & McKeown, 2019) — anonymized posts from r/stress, r/homeless, r/anxiety, r/relationships, r/assistance, etc. ~120 columns including text, LIWC psycholinguistic features, social signals.", {
    x: 0.5, y: 3.4, w: 6, h: 1.5,
    fontSize: 12, color: C.text, fontFace: FONT_BODY,
  });

  // Right: stats
  const cardX = 7.2;
  const cards = [
    { num: "1,987", label: "training posts", color: C.slate },
    { num: "853",   label: "test posts (labels hidden)", color: C.teal },
    { num: "52%",   label: "stressed (near-balanced)", color: C.warm },
    { num: "5",     label: "subreddits represented",   color: C.sage },
  ];
  cards.forEach((c, i) => {
    const y = 1.7 + i * 1.3;
    s.addShape("roundRect", {
      x: cardX, y, w: 5.6, h: 1.1,
      fill: { color: C.bgCard }, line: { color: C.border, width: 1 },
      rectRadius: 0.1,
    });
    s.addText(c.num, {
      x: cardX + 0.3, y: y + 0.1, w: 1.8, h: 0.9,
      fontSize: 36, bold: true, color: c.color, fontFace: FONT_HEAD,
    });
    s.addText(c.label, {
      x: cardX + 2.2, y: y + 0.3, w: 3.2, h: 0.5,
      fontSize: 13, color: C.text, fontFace: FONT_BODY,
    });
  });

  addFooter(s, 3);
}

// ============================================================================
// Slide 4 — Methods compared
// ============================================================================
{
  const s = pres.addSlide();
  s.background = { color: C.bg };
  addTitle(s, "Methods we compared",
    "Per rubric: multiple methods · at least one PyTorch DL · LLM vs. DL comparison");

  // Table
  const tblX = 0.5, tblY = 1.8, rowH = 0.42;
  const headers = ["Category", "Method", "Notebook", "Type"];
  const rows = [
    ["Heuristic", "Random / Majority class", "02", "Baseline"],
    ["Classical ML", "TF-IDF + Logistic Regression", "02", "Baseline"],
    ["Deep learning", "PyTorch BiLSTM", "02", "Baseline"],
    ["Transformer", "RoBERTa-base fine-tuned", "03", "★ Required DL method"],
    ["LLM zero-shot", "Claude Sonnet 4.6", "04", "LLM"],
    ["LLM few-shot", "Claude Sonnet 4.6 (10 examples)", "04", "LLM"],
    ["Multi-agent", "Sentinel pipeline", "05", "★ Novel contribution"],
  ];

  // Header row
  const colWidths = [2.5, 5.0, 1.5, 3.5];
  let xCursor = tblX;
  headers.forEach((h, i) => {
    s.addShape("rect", {
      x: xCursor, y: tblY, w: colWidths[i], h: rowH,
      fill: { color: C.slate }, line: { color: C.slate },
    });
    s.addText(h, {
      x: xCursor + 0.1, y: tblY, w: colWidths[i] - 0.2, h: rowH,
      fontSize: 12, bold: true, color: C.white, fontFace: FONT_BODY,
      valign: "middle",
    });
    xCursor += colWidths[i];
  });

  // Data rows
  rows.forEach((row, rIdx) => {
    const y = tblY + (rIdx + 1) * rowH;
    const isHighlight = row[3].includes("★");
    xCursor = tblX;
    row.forEach((cell, cIdx) => {
      s.addShape("rect", {
        x: xCursor, y, w: colWidths[cIdx], h: rowH,
        fill: { color: isHighlight ? "FEF3C7" : (rIdx % 2 ? C.bgCard : C.bg) },
        line: { color: C.border, width: 1 },
      });
      s.addText(cell, {
        x: xCursor + 0.1, y, w: colWidths[cIdx] - 0.2, h: rowH,
        fontSize: 11, color: C.text, fontFace: FONT_BODY,
        bold: isHighlight, valign: "middle",
      });
      xCursor += colWidths[cIdx];
    });
  });

  // Note
  s.addText("All methods evaluated on the same 80/20 stratified train/val split (seed 42).",
    {
      x: 0.5, y: 6.4, w: 12.3, h: 0.3,
      fontSize: 11, italic: true, color: C.textMuted, fontFace: FONT_BODY,
    });

  addFooter(s, 4);
}

// ============================================================================
// Slide 5 — Architecture (multi-agent diagram)
// ============================================================================
{
  const s = pres.addSlide();
  s.background = { color: C.bg };
  addTitle(s, "Architecture: Sentinel multi-agent pipeline",
    "Confidence-gated routing to keep LLM costs low while catching masked distress");

  // Left side: diagram
  const dx = 0.5, dy = 1.8;

  // Input
  s.addShape("roundRect", {
    x: dx, y: dy, w: 2.4, h: 0.8,
    fill: { color: C.bgCard }, line: { color: C.slate, width: 2 },
    rectRadius: 0.1,
  });
  s.addText("📨 Incoming post", {
    x: dx, y: dy, w: 2.4, h: 0.8,
    fontSize: 14, bold: true, color: C.text, fontFace: FONT_BODY,
    align: "center", valign: "middle",
  });

  // Arrow
  s.addShape("rightTriangle", {
    x: dx + 2.5, y: dy + 0.3, w: 0.3, h: 0.2,
    fill: { color: C.slate }, line: { color: C.slate },
    flipH: false, rotate: 0,
  });

  // Screener
  s.addShape("roundRect", {
    x: dx + 3.0, y: dy, w: 2.6, h: 0.8,
    fill: { color: C.slate }, line: { color: C.navy, width: 2 },
    rectRadius: 0.1,
  });
  s.addText("1. Screener Agent\nRoBERTa fine-tuned", {
    x: dx + 3.0, y: dy, w: 2.6, h: 0.8,
    fontSize: 12, bold: true, color: C.white, fontFace: FONT_BODY,
    align: "center", valign: "middle",
  });

  // Decision diamond (text)
  s.addText("Confidence ≥ 0.75?", {
    x: dx + 5.7, y: dy + 1.0, w: 2.4, h: 0.5,
    fontSize: 12, bold: true, color: C.warm, fontFace: FONT_BODY,
    align: "center",
  });

  // Branch: high conf → Judge directly
  s.addShape("roundRect", {
    x: dx + 6.0, y: dy + 1.7, w: 2.4, h: 0.7,
    fill: { color: C.green }, line: { color: C.green, width: 2 },
    rectRadius: 0.1,
  });
  s.addText("YES → 86% of posts\nUse Screener verdict", {
    x: dx + 6.0, y: dy + 1.7, w: 2.4, h: 0.7,
    fontSize: 11, bold: true, color: C.white, fontFace: FONT_BODY,
    align: "center", valign: "middle",
  });

  // Branch: low conf → Adversarial
  s.addShape("roundRect", {
    x: dx + 3.0, y: dy + 2.7, w: 3.2, h: 0.9,
    fill: { color: C.warm }, line: { color: C.amber, width: 2 },
    rectRadius: 0.1,
  });
  s.addText("2. Adversarial Agent\nClaude Sonnet 4.6\n(masked-distress prompt)", {
    x: dx + 3.0, y: dy + 2.7, w: 3.2, h: 0.9,
    fontSize: 11, bold: true, color: C.white, fontFace: FONT_BODY,
    align: "center", valign: "middle",
  });
  s.addText("NO (14%) →", {
    x: dx + 1.6, y: dy + 3.0, w: 1.4, h: 0.4,
    fontSize: 11, bold: true, color: C.warm, fontFace: FONT_BODY,
    align: "center", valign: "middle",
  });

  // Judge
  s.addShape("roundRect", {
    x: dx + 0.0, y: dy + 4.0, w: 8.4, h: 0.8,
    fill: { color: C.navy }, line: { color: C.navy, width: 2 },
    rectRadius: 0.1,
  });
  s.addText("3. Judge — deterministic combiner (consensus → Screener; disagreement → Adversarial)", {
    x: dx + 0.0, y: dy + 4.0, w: 8.4, h: 0.8,
    fontSize: 12, bold: true, color: C.white, fontFace: FONT_BODY,
    align: "center", valign: "middle",
  });

  // Right side: design rationale
  const ry = 1.8, rx = 9.5;
  s.addText("Why this design", {
    x: rx, y: ry, w: 3.5, h: 0.4,
    fontSize: 16, bold: true, color: C.slate, fontFace: FONT_BODY,
  });
  const rationale = [
    "🚀 Screener handles the obvious cases — fast, free, runs locally.",
    "🔍 LLM only sees ambiguous posts where a fine-tuned classifier hesitates.",
    "⚖️ Judge keeps decisions auditable: every escalation is logged with reasoning.",
    "💰 ~14% escalation rate keeps API costs at $1.40 per 1,000 posts.",
  ];
  rationale.forEach((r, i) => {
    s.addText(r, {
      x: rx, y: ry + 0.6 + i * 0.85, w: 3.6, h: 0.8,
      fontSize: 11, color: C.text, fontFace: FONT_BODY,
    });
  });

  addFooter(s, 5);
}

// ============================================================================
// Slide 6 — Validation results
// ============================================================================
{
  const s = pres.addSlide();
  s.background = { color: C.bg };
  addTitle(s, "Validation results",
    "Fine-tuned RoBERTa decisively beats every baseline including zero-shot LLMs");

  const data = [
    { name: "Random", val: 0.49, color: C.textMuted },
    { name: "Majority class", val: 0.53, color: C.textMuted },
    { name: "PyTorch BiLSTM", val: 0.71, color: C.teal },
    { name: "Claude zero-shot", val: 0.78, color: C.amber },
    { name: "TF-IDF + LogReg", val: 0.80, color: C.teal },
    { name: "Claude few-shot", val: 0.81, color: C.amber },
    { name: "RoBERTa fine-tuned ★", val: 0.86, color: C.green },
  ];

  const baseX = 0.5, baseY = 1.8;
  const labelW = 3.5;
  const barMaxW = 7.5;

  data.forEach((d, i) => {
    const y = baseY + i * 0.55;

    // Label
    s.addText(d.name, {
      x: baseX, y, w: labelW, h: 0.5,
      fontSize: 13, color: C.text, fontFace: FONT_BODY,
      bold: d.name.includes("★"), valign: "middle",
    });

    // Bar background
    s.addShape("rect", {
      x: baseX + labelW, y: y + 0.1, w: barMaxW, h: 0.3,
      fill: { color: C.bgCard }, line: { color: C.border, width: 1 },
    });

    // Bar fill
    s.addShape("rect", {
      x: baseX + labelW, y: y + 0.1, w: barMaxW * d.val, h: 0.3,
      fill: { color: d.color }, line: { color: d.color },
    });

    // Value
    s.addText(d.val.toFixed(3), {
      x: baseX + labelW + barMaxW + 0.1, y, w: 0.9, h: 0.5,
      fontSize: 13, bold: true, color: d.color, fontFace: FONT_BODY,
      valign: "middle",
    });
  });

  // Callout
  s.addShape("roundRect", {
    x: 0.5, y: 6.0, w: 12.3, h: 0.8,
    fill: { color: C.bgCard }, line: { color: C.warm, width: 2 },
    rectRadius: 0.1,
  });
  s.addText("Key insight: 1,500 task-specific examples + a pre-trained transformer beats zero-shot reasoning by frontier LLMs on this narrow classification task. LLMs don't replace specialized classifiers — they augment them.", {
    x: 0.7, y: 6.05, w: 12.0, h: 0.7,
    fontSize: 12, color: C.text, fontFace: FONT_BODY, valign: "middle",
  });

  addFooter(s, 6);
}

// ============================================================================
// Slide 7 — Ablation study
// ============================================================================
{
  const s = pres.addSlide();
  s.background = { color: C.bg };
  addTitle(s, "Ablation: when does the LLM actually help?",
    "Pareto frontier of accuracy vs. LLM API cost across 7 configurations");

  // Table
  const tblX = 0.5, tblY = 1.7, rowH = 0.4;
  const headers = ["Config", "Accuracy", "LLM calls", "Cost / 1k posts"];
  const rows = [
    ["A: Screener only",          "0.867", "0 / 150",   "$0.00"],
    ["B: Claude zero-shot",       "0.780", "150 / 150", "$10.00"],
    ["C: Claude few-shot",        "0.807", "150 / 150", "$10.00"],
    ["D: Naive ensemble",         "0.860", "150 / 150", "$10.00"],
    ["E: Sentinel (t=0.75)",      "0.860", "21 / 150",  "$1.40"],
    ["F: Sentinel (t=0.65) ★",    "0.867", "11 / 150",  "$0.73"],
    ["G: Sentinel (t=0.85)",      "0.860", "38 / 150",  "$2.53"],
  ];
  const colWidths = [4.5, 1.8, 2.0, 2.5];

  // Header
  let x = tblX;
  headers.forEach((h, i) => {
    s.addShape("rect", {
      x, y: tblY, w: colWidths[i], h: rowH,
      fill: { color: C.slate }, line: { color: C.slate },
    });
    s.addText(h, {
      x: x + 0.1, y: tblY, w: colWidths[i] - 0.2, h: rowH,
      fontSize: 12, bold: true, color: C.white, fontFace: FONT_BODY,
      valign: "middle",
    });
    x += colWidths[i];
  });

  rows.forEach((row, rIdx) => {
    const y = tblY + (rIdx + 1) * rowH;
    const isWinner = row[0].includes("★");
    x = tblX;
    row.forEach((cell, cIdx) => {
      s.addShape("rect", {
        x, y, w: colWidths[cIdx], h: rowH,
        fill: { color: isWinner ? "FEF3C7" : (rIdx % 2 ? C.bgCard : C.bg) },
        line: { color: C.border, width: 1 },
      });
      s.addText(cell, {
        x: x + 0.1, y, w: colWidths[cIdx] - 0.2, h: rowH,
        fontSize: 11, color: C.text, fontFace: FONT_BODY,
        bold: isWinner, valign: "middle",
      });
      x += colWidths[cIdx];
    });
  });

  // Bottom callouts
  const insights = [
    { title: "14× cheaper", body: "Sentinel t=0.65 matches Screener-only accuracy at one-fourteenth the API cost of naive ensembling.", color: C.green },
    { title: "Targeted",    body: "LLMs are most valuable on the small minority of ambiguous cases — not as primary classifiers.", color: C.teal },
    { title: "Tunable",     body: "Threshold trades cost vs. recall on masked distress; deployable per-community.", color: C.warm },
  ];
  insights.forEach((ins, i) => {
    const ix = 0.5 + i * 4.3;
    const iy = 5.7;
    s.addShape("roundRect", {
      x: ix, y: iy, w: 4.0, h: 1.1,
      fill: { color: C.bgCard }, line: { color: ins.color, width: 2 },
      rectRadius: 0.1,
    });
    s.addText(ins.title, {
      x: ix + 0.2, y: iy + 0.05, w: 3.6, h: 0.4,
      fontSize: 14, bold: true, color: ins.color, fontFace: FONT_BODY,
    });
    s.addText(ins.body, {
      x: ix + 0.2, y: iy + 0.45, w: 3.6, h: 0.6,
      fontSize: 10, color: C.text, fontFace: FONT_BODY,
    });
  });

  addFooter(s, 7);
}

// ============================================================================
// Slide 8 — Kaggle leaderboard
// ============================================================================
{
  const s = pres.addSlide();
  s.background = { color: C.bg };
  addTitle(s, "Kaggle private leaderboard",
    "Multi-agent pipeline beats single-classifier baseline on real held-out test data");

  // Big rank callout
  s.addShape("roundRect", {
    x: 0.5, y: 1.8, w: 4.2, h: 3.5,
    fill: { color: C.navy }, line: { color: C.navy },
    rectRadius: 0.15,
  });
  s.addText("#2", {
    x: 0.5, y: 2.0, w: 4.2, h: 1.6,
    fontSize: 130, bold: true, color: C.warm, fontFace: FONT_HEAD,
    align: "center",
  });
  s.addText("of 19 teams", {
    x: 0.5, y: 3.7, w: 4.2, h: 0.5,
    fontSize: 18, color: C.bgLight, fontFace: FONT_BODY,
    align: "center",
  });
  s.addText("Sentinel multi-agent\nprivate score: 0.79687", {
    x: 0.5, y: 4.3, w: 4.2, h: 0.8,
    fontSize: 14, color: C.bgLight, fontFace: FONT_BODY,
    align: "center", italic: true,
  });

  // Right: comparison
  const tblX = 5.2, tblY = 1.8;
  const headers = ["Submission", "Public", "Private", "Rank"];
  const rows = [
    ["DeBERTa-only",            "0.81711", "0.78515", "#3"],
    ["Sentinel multi-agent ★",  "0.83053", "0.79687", "#2"],
  ];
  const colW = [3.8, 1.4, 1.4, 0.9];

  let x = tblX;
  headers.forEach((h, i) => {
    s.addShape("rect", {
      x, y: tblY, w: colW[i], h: 0.4,
      fill: { color: C.slate }, line: { color: C.slate },
    });
    s.addText(h, {
      x: x + 0.1, y: tblY, w: colW[i] - 0.2, h: 0.4,
      fontSize: 12, bold: true, color: C.white, fontFace: FONT_BODY,
      valign: "middle",
    });
    x += colW[i];
  });

  rows.forEach((row, rIdx) => {
    const y = tblY + (rIdx + 1) * 0.4;
    const isWin = row[0].includes("★");
    x = tblX;
    row.forEach((cell, cIdx) => {
      s.addShape("rect", {
        x, y, w: colW[cIdx], h: 0.4,
        fill: { color: isWin ? "FEF3C7" : C.bgCard },
        line: { color: C.border, width: 1 },
      });
      s.addText(cell, {
        x: x + 0.1, y, w: colW[cIdx] - 0.2, h: 0.4,
        fontSize: 11, color: C.text, fontFace: FONT_BODY,
        bold: isWin, valign: "middle",
      });
      x += colW[cIdx];
    });
  });

  // +1.17pp callout
  s.addShape("roundRect", {
    x: tblX, y: 3.2, w: 7.5, h: 1.3,
    fill: { color: "FEF3C7" }, line: { color: C.warm, width: 2 },
    rectRadius: 0.1,
  });
  s.addText("+1.17 percentage points", {
    x: tblX + 0.2, y: 3.3, w: 7.1, h: 0.5,
    fontSize: 22, bold: true, color: C.warm, fontFace: FONT_HEAD,
  });
  s.addText("Multi-agent system measurably outperforms DeBERTa-only on the held-out 30% private test set — direct evidence that confidence-gated LLM escalation works on real data, not just validation numbers.", {
    x: tblX + 0.2, y: 3.8, w: 7.1, h: 0.7,
    fontSize: 11, color: C.text, fontFace: FONT_BODY,
  });

  // Note
  s.addText("Late submission — competition closed Jan 2023. Score is real (Kaggle-computed) but does not appear in official rankings. Per project rubric, late-submission scores are accepted.",
    {
      x: tblX, y: 4.7, w: 7.5, h: 0.6,
      fontSize: 10, color: C.textMuted, italic: true, fontFace: FONT_BODY,
    });

  addFooter(s, 8);
}

// ============================================================================
// Slide 9 — Demo (community watcher)
// ============================================================================
{
  const s = pres.addSlide();
  s.background = { color: C.bg };
  addTitle(s, "How the system behaves on a community feed",
    "Streamlit moderator dashboard — r/QuietRoom (simulated mental-health support sub)");

  // Mock dashboard
  const dx = 0.5, dy = 1.8, dw = 7.5, dh = 4.4;
  s.addShape("roundRect", {
    x: dx, y: dy, w: dw, h: dh,
    fill: { color: C.bgLight }, line: { color: C.border, width: 1 },
    rectRadius: 0.1,
  });

  // Mock header
  s.addText("🛡️  r/QuietRoom — Live Moderator Watch", {
    x: dx + 0.2, y: dy + 0.1, w: dw - 0.4, h: 0.4,
    fontSize: 14, bold: true, color: C.navy, fontFace: FONT_BODY,
  });

  // Stat row
  const statY = dy + 0.6;
  const statLabels = ["31", "5", "9", "16%"];
  const statTitles = ["Screened", "Escalated", "Flagged", "Esc. rate"];
  statLabels.forEach((v, i) => {
    const sx = dx + 0.2 + i * 1.85;
    s.addShape("roundRect", {
      x: sx, y: statY, w: 1.7, h: 0.85,
      fill: { color: C.bg }, line: { color: C.border, width: 1 },
      rectRadius: 0.08,
    });
    s.addText(v, {
      x: sx, y: statY + 0.05, w: 1.7, h: 0.5,
      fontSize: 22, bold: true, color: C.slate, fontFace: FONT_HEAD,
      align: "center",
    });
    s.addText(statTitles[i], {
      x: sx, y: statY + 0.55, w: 1.7, h: 0.3,
      fontSize: 9, color: C.textMuted, fontFace: FONT_BODY,
      align: "center",
    });
  });

  // Mock posts (3 examples showing different verdicts)
  const postY = dy + 1.7;
  const mockPosts = [
    { author: "phoenix_rising", text: "Honestly best week of the year. New job offer came through, parents visiting...", verdict: "OK", color: C.green },
    { author: "throwaway_blueforest", text: "Three deadlines this week, panic attack in the bathroom, hands still shaking...", verdict: "FLAGGED", color: C.red },
    { author: "quiet_october", text: "lol another perfect Monday. Probably not posting much for a while haha.", verdict: "FLAGGED (LLM)", color: C.red },
  ];
  mockPosts.forEach((p, i) => {
    const py = postY + i * 0.85;
    s.addShape("rect", {
      x: dx + 0.2, y: py, w: dw - 0.4, h: 0.78,
      fill: { color: C.bg }, line: { color: C.border, width: 1 },
    });
    // Left border accent
    s.addShape("rect", {
      x: dx + 0.2, y: py, w: 0.08, h: 0.78,
      fill: { color: p.color }, line: { color: p.color },
    });
    // Author
    s.addText(`u/${p.author}`, {
      x: dx + 0.4, y: py + 0.05, w: 4, h: 0.3,
      fontSize: 11, bold: true, color: C.slate, fontFace: FONT_BODY,
    });
    // Verdict
    s.addText(p.verdict, {
      x: dx + 5.0, y: py + 0.05, w: 2.0, h: 0.3,
      fontSize: 11, bold: true, color: p.color, fontFace: FONT_BODY,
      align: "right",
    });
    // Text
    s.addText(p.text, {
      x: dx + 0.4, y: py + 0.32, w: dw - 0.8, h: 0.4,
      fontSize: 10, color: C.text, fontFace: FONT_BODY, italic: true,
    });
  });

  // Right side: explanation
  const rx = 8.3;
  s.addText("What the moderator sees", {
    x: rx, y: 1.8, w: 4.5, h: 0.4,
    fontSize: 16, bold: true, color: C.slate, fontFace: FONT_BODY,
  });
  const features = [
    "📊 Live counters update post-by-post.",
    "🟢 Posts the Screener handles confidently never reach the LLM.",
    "🔴 Flagged posts pop into a queue with full user profile.",
    "📈 Click a flagged post → see that user's posting history and risk trajectory.",
    "🆘 Recommended action by severity: outreach script + crisis resources (988, Crisis Text Line).",
  ];
  features.forEach((f, i) => {
    s.addText(f, {
      x: rx, y: 2.3 + i * 0.85, w: 4.6, h: 0.8,
      fontSize: 11, color: C.text, fontFace: FONT_BODY,
    });
  });

  addFooter(s, 9);
}

// ============================================================================
// Slide 10 — Ethical considerations
// ============================================================================
{
  const s = pres.addSlide();
  s.background = { color: C.bg };
  addTitle(s, "Ethical considerations",
    "Built for human oversight — not to replace it");

  const items = [
    { icon: "🩺", title: "Not a diagnostic tool",
      body: "Augments human moderators only. Final action on any flagged post requires a human in the loop. The system reduces moderator workload; it does not make clinical judgments." },
    { icon: "⚖️", title: "LLM bias acknowledgment",
      body: "Foundation models inherit cultural and demographic biases. We document every prompt in the repository and emit full audit trails so stakeholders can review reasoning per decision." },
    { icon: "🔒", title: "Cost-gating is also privacy-preserving",
      body: "The 86% of posts the Screener handles never reach an external API. Confidence-gated escalation reduces unnecessary data exposure to third-party LLM providers." },
    { icon: "📜", title: "Data provenance",
      body: "Trained on the public, anonymized Dreaddit corpus released for research. No live user scraping, no personally identifiable information collected." },
    { icon: "🌍", title: "Carbon footprint",
      body: "RoBERTa fine-tune: ~3 minutes on a single T4 GPU (~0.001 kWh). Per-post inference: <1 second on CPU. Marginal compute cost is negligible at moderation scale." },
  ];

  items.forEach((item, i) => {
    const y = 1.8 + i * 1.05;
    s.addShape("roundRect", {
      x: 0.5, y, w: 0.9, h: 0.9,
      fill: { color: C.bgCard }, line: { color: C.warm, width: 2 },
      rectRadius: 0.45,
    });
    s.addText(item.icon, {
      x: 0.5, y, w: 0.9, h: 0.9,
      fontSize: 28, fontFace: FONT_BODY, align: "center", valign: "middle",
    });
    s.addText(item.title, {
      x: 1.6, y: y + 0.05, w: 11.2, h: 0.4,
      fontSize: 14, bold: true, color: C.slate, fontFace: FONT_BODY,
    });
    s.addText(item.body, {
      x: 1.6, y: y + 0.45, w: 11.2, h: 0.55,
      fontSize: 11, color: C.text, fontFace: FONT_BODY,
    });
  });

  addFooter(s, 10);
}

// ============================================================================
// Slide 11 — Limitations & Future work
// ============================================================================
{
  const s = pres.addSlide();
  s.background = { color: C.bg };
  addTitle(s, "Limitations & future work",
    "Three honest constraints, three concrete next steps");

  const limX = 0.5, futX = 6.9;
  const colW = 6.3;

  // Limitations column
  s.addShape("rect", {
    x: limX, y: 1.7, w: colW, h: 0.5,
    fill: { color: C.red }, line: { color: C.red },
  });
  s.addText("⚠️  Limitations", {
    x: limX + 0.2, y: 1.7, w: colW - 0.4, h: 0.5,
    fontSize: 16, bold: true, color: C.white, fontFace: FONT_BODY,
    valign: "middle",
  });

  const lims = [
    { t: "DeBERTa-v3 instability", b: "Our first-choice model collapsed on this small dataset (~1.6K examples) with NaN validation loss. Switched to RoBERTa-base — same encoder family, equivalent accuracy, stable training." },
    { t: "Gemini comparison was limited", b: "Google AI Studio free tier capped at 20 calls/day. Sufficient Gemini results not collected; final comparison is Claude vs. DeBERTa only." },
    { t: "Single-post evaluation", b: "The Dreaddit dataset has no user histories or timestamps. Our moderator dashboard simulates user trajectories, but the model itself classifies one post in isolation." },
  ];
  lims.forEach((l, i) => {
    const y = 2.3 + i * 1.55;
    s.addShape("roundRect", {
      x: limX, y, w: colW, h: 1.4,
      fill: { color: C.bgCard }, line: { color: C.border, width: 1 },
      rectRadius: 0.08,
    });
    s.addText(l.t, {
      x: limX + 0.2, y: y + 0.1, w: colW - 0.4, h: 0.35,
      fontSize: 13, bold: true, color: C.red, fontFace: FONT_BODY,
    });
    s.addText(l.b, {
      x: limX + 0.2, y: y + 0.45, w: colW - 0.4, h: 0.95,
      fontSize: 11, color: C.text, fontFace: FONT_BODY,
    });
  });

  // Future work column
  s.addShape("rect", {
    x: futX, y: 1.7, w: colW, h: 0.5,
    fill: { color: C.green }, line: { color: C.green },
  });
  s.addText("🚀  Future work", {
    x: futX + 0.2, y: 1.7, w: colW - 0.4, h: 0.5,
    fontSize: 16, bold: true, color: C.white, fontFace: FONT_BODY,
    valign: "middle",
  });

  const futs = [
    { t: "Longitudinal post analysis", b: "Apply the pipeline over user post histories (cf. arXiv:2510.14889). Detect escalation patterns over weeks, not just per-post severity." },
    { t: "Per-community thresholds", b: "Different subreddits have different stress base rates. Auto-tune escalation threshold per community to balance recall and API cost." },
    { t: "Human-in-the-loop fine-tuning", b: "Each moderator override becomes a training signal. Periodic retraining captures community-specific patterns the off-the-shelf model misses." },
  ];
  futs.forEach((f, i) => {
    const y = 2.3 + i * 1.55;
    s.addShape("roundRect", {
      x: futX, y, w: colW, h: 1.4,
      fill: { color: C.bgCard }, line: { color: C.border, width: 1 },
      rectRadius: 0.08,
    });
    s.addText(f.t, {
      x: futX + 0.2, y: y + 0.1, w: colW - 0.4, h: 0.35,
      fontSize: 13, bold: true, color: C.green, fontFace: FONT_BODY,
    });
    s.addText(f.b, {
      x: futX + 0.2, y: y + 0.45, w: colW - 0.4, h: 0.95,
      fontSize: 11, color: C.text, fontFace: FONT_BODY,
    });
  });

  addFooter(s, 11);
}

// ============================================================================
// Slide 12 — Conclusion + Bonus pitch
// ============================================================================
{
  const s = pres.addSlide();
  s.background = { color: C.navy };

  // Title
  s.addText("Conclusion", {
    x: 0.5, y: 0.5, w: 12.3, h: 0.7,
    fontSize: 36, bold: true, color: C.white, fontFace: FONT_HEAD,
  });
  s.addText("Three rubric requirements + one novel contribution", {
    x: 0.5, y: 1.2, w: 12.3, h: 0.4,
    fontSize: 14, italic: true, color: C.warm, fontFace: FONT_BODY,
  });

  // Two columns
  // Left: rubric satisfied
  s.addShape("roundRect", {
    x: 0.5, y: 1.9, w: 6.0, h: 4.5,
    fill: { color: "0F1842" }, line: { color: C.green, width: 2 },
    rectRadius: 0.15,
  });
  s.addText("✓ Rubric satisfied", {
    x: 0.7, y: 2.0, w: 5.6, h: 0.5,
    fontSize: 18, bold: true, color: C.green, fontFace: FONT_BODY,
  });
  const reqs = [
    ["Beat baselines", "RoBERTa +33pp over majority class"],
    ["PyTorch DL method", "RoBERTa fine-tune via HuggingFace + PyTorch"],
    ["LLM vs. DL comparison", "Claude (zero/few-shot) vs. RoBERTa with McNemar test"],
    ["Ablation study", "7 configurations × accuracy × API cost"],
    ["Ethical considerations", "Documented prompts, audit trails, bias disclosure"],
  ];
  reqs.forEach((r, i) => {
    const y = 2.6 + i * 0.7;
    s.addText("•  " + r[0], {
      x: 0.9, y, w: 5.4, h: 0.3,
      fontSize: 13, bold: true, color: C.bgLight, fontFace: FONT_BODY,
    });
    s.addText(r[1], {
      x: 1.1, y: y + 0.3, w: 5.2, h: 0.35,
      fontSize: 10, color: "B0B8C8", fontFace: FONT_BODY, italic: true,
    });
  });

  // Right: novel contribution
  s.addShape("roundRect", {
    x: 6.8, y: 1.9, w: 6.0, h: 4.5,
    fill: { color: "0F1842" }, line: { color: C.warm, width: 2 },
    rectRadius: 0.15,
  });
  s.addText("★ Novel contribution", {
    x: 7.0, y: 2.0, w: 5.6, h: 0.5,
    fontSize: 18, bold: true, color: C.warm, fontFace: FONT_BODY,
  });
  s.addText("Confidence-gated multi-agent routing", {
    x: 7.0, y: 2.6, w: 5.6, h: 0.4,
    fontSize: 14, bold: true, color: C.bgLight, fontFace: FONT_BODY,
  });

  const novel = [
    "Matches single-classifier accuracy at",
    "$0.73 / 1k posts vs. $10 for naive ensemble.",
    "",
    "+1.17 pp over DeBERTa-only on real",
    "Kaggle held-out test data.",
    "",
    "Tied #2 of 19 teams on the SoAI 2023",
    "private leaderboard — top 11%.",
    "",
    "Open source: 48 commits, 7 reproducible",
    "notebooks, MCP server, Streamlit demo.",
  ];
  novel.forEach((line, i) => {
    s.addText(line, {
      x: 7.0, y: 3.1 + i * 0.3, w: 5.6, h: 0.3,
      fontSize: 12, color: line.startsWith("$") || line.includes("+1.17") || line.includes("#2") ?
        C.warm : C.bgLight,
      fontFace: FONT_BODY,
      bold: line.startsWith("$") || line.includes("+1.17") || line.includes("#2"),
    });
  });

  // Bottom: thanks
  s.addText("Thank you. Questions?", {
    x: 0.5, y: 6.7, w: 12.3, h: 0.5,
    fontSize: 22, bold: true, color: C.warm, fontFace: FONT_HEAD,
    align: "center", italic: true,
  });
}

// ----------------------------------------------------------------------------
// Save
// ----------------------------------------------------------------------------
const outPath = path.resolve(__dirname, "Sentinel_AI_Slides.pptx");
pres.writeFile({ fileName: outPath }).then(name => {
  console.log("Wrote " + name);
}).catch(err => {
  console.error("Error:", err);
  process.exit(1);
});
