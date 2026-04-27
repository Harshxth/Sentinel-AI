/**
 * Sentinel AI — Slide deck (12 slides, Canva-template-matched style).
 * Run: node presentation/build_slides.js
 *
 * Color palette extracted from user's Canva template:
 *   Background cream  FFF4DA
 *   Forest green dark 376D50
 *   Near-black text   151515
 * Plus a warm accent terracotta B85042 (for highlights).
 *
 * Fonts: Bricolage Grotesque Ultra-Bold (headings) + Aileron (body),
 * both with safe fallbacks to Calibri / Arial Black.
 */
const pptxgen = require("pptxgenjs");
const path = require("path");
const fs = require("fs");

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5 in
pres.author = "Harshith Gujjeti";
pres.title = "Sentinel AI: Multi-Agent Stress Detection";
pres.theme = { headFontFace: "Calibri", bodyFontFace: "Calibri" };

// ----------------------------------------------------------------------------
// Color & font tokens
// ----------------------------------------------------------------------------
const C = {
  cream:    "FFF4DA",
  forest:   "376D50",
  forestLt: "5D8E76",
  forestDk: "1F4530",
  black:    "151515",
  charcoal: "3A3A3A",
  warm:     "B85042",  // terracotta accent
  warmLt:   "E07857",
  gold:     "D4A017",
  green:    "5B8A4A",
  amber:    "C2700A",
  red:      "A8332E",
  border:   "D9C9A0",
  white:    "FFFFFF",
};
const F = {
  // Bricolage Grotesque Ultra-Bold for big titles, with safe fallback
  display: "Bricolage Grotesque",
  // Aileron for body, fallback to Calibri
  body: "Aileron",
  bodyLt: "Aileron Light",
};

const SCREENSHOT_DIR = path.resolve(__dirname, "screenshots");
function img(name) {
  const p = path.join(SCREENSHOT_DIR, name);
  return fs.existsSync(p) ? p : null;
}

// ----------------------------------------------------------------------------
// Reusable helpers
// ----------------------------------------------------------------------------
function bgCream(s) {
  s.background = { color: C.cream };
}
function bgForest(s) {
  s.background = { color: C.forest };
}
function pageNum(s, n, total) {
  s.addText(`${String(n).padStart(2, "0")} / ${String(total).padStart(2, "0")}`, {
    x: 12.0, y: 7.05, w: 1.0, h: 0.3,
    fontSize: 9, color: C.charcoal, fontFace: F.body,
    align: "right",
  });
  s.addText("SENTINEL AI", {
    x: 0.5, y: 7.05, w: 4.0, h: 0.3,
    fontSize: 9, color: C.charcoal, fontFace: F.body, bold: true,
    charSpacing: 4,
  });
}
function sectionLabel(s, label, num) {
  // Small uppercase chip + number on the top-left
  s.addText(num, {
    x: 0.5, y: 0.4, w: 1.0, h: 0.4,
    fontSize: 12, color: C.warm, fontFace: F.display, bold: true,
  });
  s.addText(label, {
    x: 0.85, y: 0.42, w: 6.0, h: 0.4,
    fontSize: 11, color: C.forest, fontFace: F.body, bold: true,
    charSpacing: 6,
  });
}
function pageTitle(s, title) {
  s.addText(title, {
    x: 0.5, y: 0.95, w: 12.3, h: 1.1,
    fontSize: 42, color: C.black, fontFace: F.display, bold: true,
  });
}
// Decorative cream "envelope" lines used on every content slide
function decor(s) {
  // top-right small decorative dot
  s.addShape("ellipse", {
    x: 12.7, y: 0.5, w: 0.18, h: 0.18,
    fill: { color: C.warm }, line: { color: C.warm },
  });
  // bottom-left forest underline accent
  s.addShape("line", {
    x: 0.5, y: 6.95, w: 0.6, h: 0,
    line: { color: C.forest, width: 2 },
  });
}

const TOTAL = 12;

// ============================================================================
// Slide 1 — Title (forest bg)
// ============================================================================
{
  const s = pres.addSlide();
  bgForest(s);

  // Decorative side band
  s.addShape("rect", {
    x: 11.0, y: 0.0, w: 2.33, h: 7.5,
    fill: { color: C.forestDk }, line: { color: C.forestDk },
  });
  // Brand row top
  s.addText("SENTINEL AI", {
    x: 0.7, y: 0.6, w: 6.0, h: 0.4,
    fontSize: 12, color: C.cream, fontFace: F.body, bold: true,
    charSpacing: 8,
  });
  s.addText("@HARSHXTH/SENTINEL-AI", {
    x: 0.7, y: 1.0, w: 6.0, h: 0.3,
    fontSize: 10, color: C.warmLt, fontFace: F.body, italic: true,
  });

  // Title block
  s.addText("Sentinel AI", {
    x: 0.7, y: 2.4, w: 10, h: 1.4,
    fontSize: 90, color: C.cream, fontFace: F.display, bold: true,
  });
  s.addText("Final Project Presentation", {
    x: 0.7, y: 3.7, w: 10, h: 0.5,
    fontSize: 22, color: C.warmLt, fontFace: F.body, italic: true,
  });
  s.addText("Multi-Agent Stress Detection in Social Media", {
    x: 0.7, y: 4.4, w: 10, h: 0.5,
    fontSize: 18, color: C.cream, fontFace: F.body,
  });

  // Course strip
  s.addShape("line", {
    x: 0.7, y: 5.6, w: 1.6, h: 0,
    line: { color: C.warm, width: 3 },
  });
  s.addText("ISM 6561 — Deep Learning, Spring 2026", {
    x: 0.7, y: 5.8, w: 10, h: 0.4,
    fontSize: 14, color: C.cream, fontFace: F.body, bold: true,
  });
  s.addText("Presented by  Harshith Gujjeti  ·  [Member 2]  ·  [Member 3]", {
    x: 0.7, y: 6.25, w: 10, h: 0.4,
    fontSize: 13, color: C.cream, fontFace: F.body,
  });
  s.addText("github.com/Harshxth/Sentinel-AI", {
    x: 0.7, y: 6.7, w: 10, h: 0.3,
    fontSize: 11, color: C.warmLt, fontFace: F.body, italic: true,
  });
}

// ============================================================================
// Slide 2 — The Problem
// ============================================================================
{
  const s = pres.addSlide();
  bgCream(s);
  sectionLabel(s, "THE PROBLEM", "01");
  pageTitle(s, "Mental health moderation\ndoesn't scale.");

  // Three big stats
  const stats = [
    { num: "5%",  label: "of posts get human review", color: C.warm },
    { num: "20×", label: "volume vs. moderator capacity", color: C.forest },
    { num: "?",   label: "masked-distress posts slip past filters", color: C.gold },
  ];
  stats.forEach((stat, i) => {
    const x = 0.5 + i * 4.3;
    const y = 3.2;
    s.addShape("roundRect", {
      x, y, w: 4.0, h: 1.9,
      fill: { color: C.cream }, line: { color: stat.color, width: 3 },
      rectRadius: 0.15,
    });
    s.addText(stat.num, {
      x, y: y + 0.05, w: 4.0, h: 1.0,
      fontSize: 80, color: stat.color, fontFace: F.display, bold: true,
      align: "center",
    });
    s.addText(stat.label, {
      x: x + 0.2, y: y + 1.15, w: 3.6, h: 0.7,
      fontSize: 12, color: C.charcoal, fontFace: F.body, align: "center",
    });
  });

  // What slips through (examples row)
  s.addText("What keyword filters miss:", {
    x: 0.5, y: 5.4, w: 12, h: 0.4,
    fontSize: 14, color: C.forest, fontFace: F.body, bold: true,
  });
  const exs = [
    { q: "“lol probably my last post for a while haha”",          tag: "Sarcastic farewell" },
    { q: "“thanks for everything yall, take care of yourselves”", tag: "Coded goodbye" },
    { q: "“my therapist asked what I do for fun. We both knew.”", tag: "Dark humor" },
  ];
  exs.forEach((ex, i) => {
    const y = 5.85 + i * 0.32;
    s.addText(ex.q, {
      x: 0.7, y, w: 8.8, h: 0.3,
      fontSize: 11, color: C.black, fontFace: F.bodyLt, italic: true,
    });
    s.addText(ex.tag, {
      x: 9.7, y, w: 3.2, h: 0.3,
      fontSize: 10, color: C.warm, fontFace: F.body, bold: true,
    });
  });

  decor(s);
  pageNum(s, 2, TOTAL);
}

// ============================================================================
// Slide 3 — Dataset
// ============================================================================
{
  const s = pres.addSlide();
  bgCream(s);
  sectionLabel(s, "DATASET", "02");
  pageTitle(s, "SoAI Datathon 2023\non Kaggle.");

  // Left: text description
  s.addText("Task", {
    x: 0.5, y: 2.3, w: 6.5, h: 0.4,
    fontSize: 14, color: C.forest, fontFace: F.body, bold: true,
  });
  s.addText("Binary classification of Reddit posts: stressed (1) or not (0). Evaluation metric: classification accuracy.", {
    x: 0.5, y: 2.7, w: 6.5, h: 0.7,
    fontSize: 13, color: C.black, fontFace: F.body,
  });

  s.addText("Source", {
    x: 0.5, y: 3.7, w: 6.5, h: 0.4,
    fontSize: 14, color: C.forest, fontFace: F.body, bold: true,
  });
  s.addText("Dreaddit corpus (Turcan & McKeown, 2019) — anonymized posts from r/stress, r/homeless, r/anxiety, r/relationships, r/assistance. ~120 columns including text, LIWC psycholinguistic features, social signals.", {
    x: 0.5, y: 4.1, w: 6.5, h: 1.5,
    fontSize: 12, color: C.black, fontFace: F.body,
  });

  s.addText("Splits", {
    x: 0.5, y: 5.7, w: 6.5, h: 0.4,
    fontSize: 14, color: C.forest, fontFace: F.body, bold: true,
  });
  s.addText("80 / 20 stratified train-val split with seed 42, reused across every notebook for apples-to-apples comparison.", {
    x: 0.5, y: 6.1, w: 6.5, h: 0.7,
    fontSize: 12, color: C.black, fontFace: F.body,
  });

  // Right: stat cards
  const cardX = 7.5;
  const cards = [
    { num: "1,987", label: "training posts",            color: C.forest },
    { num: "853",   label: "test posts (labels hidden)", color: C.warm },
    { num: "52%",   label: "stressed (near-balanced)",  color: C.gold },
    { num: "5",     label: "subreddits represented",    color: C.forestLt },
  ];
  cards.forEach((c, i) => {
    const y = 2.3 + i * 1.15;
    s.addShape("roundRect", {
      x: cardX, y, w: 5.3, h: 1.0,
      fill: { color: C.white }, line: { color: c.color, width: 2 },
      rectRadius: 0.1,
    });
    s.addText(c.num, {
      x: cardX + 0.2, y: y + 0.1, w: 1.8, h: 0.8,
      fontSize: 36, color: c.color, fontFace: F.display, bold: true,
      valign: "middle",
    });
    s.addText(c.label, {
      x: cardX + 2.1, y: y + 0.25, w: 3.0, h: 0.5,
      fontSize: 13, color: C.black, fontFace: F.body, valign: "middle",
    });
  });

  decor(s);
  pageNum(s, 3, TOTAL);
}

// ============================================================================
// Slide 4 — Methods Compared
// ============================================================================
{
  const s = pres.addSlide();
  bgCream(s);
  sectionLabel(s, "METHODS", "03");
  pageTitle(s, "Seven approaches we compared.");

  s.addText("Per rubric: multiple methods, at least one PyTorch deep-learning baseline, and an LLM vs. traditional comparison.",
    {
      x: 0.5, y: 2.0, w: 12.3, h: 0.5,
      fontSize: 13, color: C.charcoal, fontFace: F.body, italic: true,
    });

  const headers = ["Category", "Method", "Notebook", "Type"];
  const rows = [
    ["Heuristic",      "Random / Majority class",                     "02", "Baseline"],
    ["Classical ML",   "TF-IDF + Logistic Regression",                "02", "Baseline"],
    ["Deep learning",  "PyTorch Bidirectional LSTM",                  "02", "Baseline"],
    ["Transformer",    "RoBERTa-base fine-tuned",                     "03", "★ Required DL method"],
    ["LLM zero-shot",  "Claude Sonnet 4.6",                           "04", "LLM"],
    ["LLM few-shot",   "Claude Sonnet 4.6 (10 examples)",             "04", "LLM"],
    ["Multi-agent",    "Sentinel pipeline (Screener + Adv + Judge)",  "05", "★ Novel contribution"],
  ];
  const colW = [2.4, 5.3, 1.5, 3.3];
  const tblX = 0.5, tblY = 2.7, rowH = 0.42;

  // Header
  let xc = tblX;
  headers.forEach((h, i) => {
    s.addShape("rect", {
      x: xc, y: tblY, w: colW[i], h: rowH,
      fill: { color: C.forest }, line: { color: C.forest },
    });
    s.addText(h, {
      x: xc + 0.15, y: tblY, w: colW[i] - 0.3, h: rowH,
      fontSize: 12, color: C.cream, fontFace: F.body, bold: true,
      valign: "middle",
    });
    xc += colW[i];
  });

  rows.forEach((row, rIdx) => {
    const y = tblY + (rIdx + 1) * rowH;
    const isStar = row[3].includes("★");
    xc = tblX;
    row.forEach((cell, cIdx) => {
      s.addShape("rect", {
        x: xc, y, w: colW[cIdx], h: rowH,
        fill: { color: isStar ? "FFE9CB" : (rIdx % 2 ? C.cream : C.white) },
        line: { color: C.border, width: 1 },
      });
      s.addText(cell, {
        x: xc + 0.15, y, w: colW[cIdx] - 0.3, h: rowH,
        fontSize: 11, color: isStar ? C.warm : C.black, fontFace: F.body,
        bold: isStar, valign: "middle",
      });
      xc += colW[cIdx];
    });
  });

  decor(s);
  pageNum(s, 4, TOTAL);
}

// ============================================================================
// Slide 5 — Architecture
// ============================================================================
{
  const s = pres.addSlide();
  bgCream(s);
  sectionLabel(s, "ARCHITECTURE", "04");
  pageTitle(s, "Sentinel multi-agent pipeline.");

  // Diagram boxes — left side
  const dx = 0.5, dy = 2.3;

  // Input
  s.addShape("roundRect", {
    x: dx, y: dy, w: 2.2, h: 0.7,
    fill: { color: C.white }, line: { color: C.forest, width: 2 },
    rectRadius: 0.08,
  });
  s.addText("Incoming post", {
    x: dx, y: dy, w: 2.2, h: 0.7,
    fontSize: 13, color: C.black, fontFace: F.body, bold: true,
    align: "center", valign: "middle",
  });

  // Screener
  s.addShape("roundRect", {
    x: dx + 2.6, y: dy, w: 2.5, h: 0.7,
    fill: { color: C.forest }, line: { color: C.forest, width: 2 },
    rectRadius: 0.08,
  });
  s.addText("1. Screener\nRoBERTa fine-tuned", {
    x: dx + 2.6, y: dy, w: 2.5, h: 0.7,
    fontSize: 11, color: C.cream, fontFace: F.body, bold: true,
    align: "center", valign: "middle",
  });

  // Decision
  s.addText("Confidence ≥ 0.75 ?", {
    x: dx + 5.4, y: dy + 0.8, w: 2.4, h: 0.4,
    fontSize: 12, color: C.warm, fontFace: F.body, bold: true,
    align: "center",
  });

  // High-conf branch
  s.addShape("roundRect", {
    x: dx + 5.5, y: dy + 1.3, w: 2.4, h: 0.6,
    fill: { color: C.green }, line: { color: C.green, width: 2 },
    rectRadius: 0.08,
  });
  s.addText("YES — 86 % of posts\nUse Screener verdict", {
    x: dx + 5.5, y: dy + 1.3, w: 2.4, h: 0.6,
    fontSize: 10, color: C.cream, fontFace: F.body, bold: true,
    align: "center", valign: "middle",
  });

  // Adversarial
  s.addShape("roundRect", {
    x: dx + 2.6, y: dy + 2.1, w: 3.0, h: 0.85,
    fill: { color: C.warm }, line: { color: C.amber, width: 2 },
    rectRadius: 0.08,
  });
  s.addText("2. Adversarial Agent\nClaude Sonnet 4.6\n(masked-distress prompt)", {
    x: dx + 2.6, y: dy + 2.1, w: 3.0, h: 0.85,
    fontSize: 10, color: C.cream, fontFace: F.body, bold: true,
    align: "center", valign: "middle",
  });
  s.addText("NO  — 14 % →", {
    x: dx + 1.0, y: dy + 2.4, w: 1.5, h: 0.3,
    fontSize: 10, color: C.warm, fontFace: F.body, bold: true,
    align: "center",
  });

  // Judge
  s.addShape("roundRect", {
    x: dx, y: dy + 3.2, w: 7.9, h: 0.7,
    fill: { color: C.forestDk }, line: { color: C.forestDk, width: 2 },
    rectRadius: 0.08,
  });
  s.addText("3. Judge — deterministic combiner (consensus → Screener; disagreement → Adversarial)", {
    x: dx, y: dy + 3.2, w: 7.9, h: 0.7,
    fontSize: 11, color: C.cream, fontFace: F.body, bold: true,
    align: "center", valign: "middle",
  });

  // Right side: design rationale
  const rx = 9.0;
  s.addText("Design rationale", {
    x: rx, y: 2.3, w: 4.0, h: 0.4,
    fontSize: 16, color: C.forest, fontFace: F.body, bold: true,
  });
  const points = [
    { icon: "⚡", t: "Speed", b: "Screener handles 86 % locally — no API call." },
    { icon: "🎯", t: "Specialization", b: "LLM only sees ambiguous posts where DeBERTa hesitates." },
    { icon: "📋", t: "Auditability", b: "Every escalation is logged with full provenance." },
    { icon: "💰", t: "Cost", b: "~$1.40 per 1,000 posts at threshold 0.75." },
  ];
  points.forEach((p, i) => {
    const y = 2.85 + i * 0.95;
    s.addText(p.icon, {
      x: rx, y, w: 0.5, h: 0.4,
      fontSize: 22, color: C.warm, fontFace: F.body,
    });
    s.addText(p.t, {
      x: rx + 0.55, y, w: 3.4, h: 0.3,
      fontSize: 13, color: C.forest, fontFace: F.body, bold: true,
    });
    s.addText(p.b, {
      x: rx + 0.55, y: y + 0.32, w: 3.7, h: 0.55,
      fontSize: 11, color: C.black, fontFace: F.body,
    });
  });

  decor(s);
  pageNum(s, 5, TOTAL);
}

// ============================================================================
// Slide 6 — Validation results
// ============================================================================
{
  const s = pres.addSlide();
  bgCream(s);
  sectionLabel(s, "RESULTS / 1", "05");
  pageTitle(s, "RoBERTa beats every baseline.");

  s.addText("Validation accuracy on 398-post stratified hold-out (full split for non-LLM rows; 150-post subsample for LLM rows due to free-tier quota).",
    {
      x: 0.5, y: 2.0, w: 12.3, h: 0.5,
      fontSize: 12, color: C.charcoal, fontFace: F.body, italic: true,
    });

  const data = [
    { name: "Random",                 val: 0.49, color: C.charcoal },
    { name: "Majority class",         val: 0.53, color: C.charcoal },
    { name: "PyTorch BiLSTM",         val: 0.71, color: C.forestLt },
    { name: "Claude zero-shot",       val: 0.78, color: C.amber },
    { name: "TF-IDF + LogReg",        val: 0.80, color: C.forestLt },
    { name: "Claude few-shot",        val: 0.81, color: C.amber },
    { name: "RoBERTa fine-tuned ★",   val: 0.86, color: C.forest },
  ];
  const baseX = 0.5, baseY = 2.7;
  const labelW = 3.5, barMaxW = 7.5;

  data.forEach((d, i) => {
    const y = baseY + i * 0.45;
    s.addText(d.name, {
      x: baseX, y, w: labelW, h: 0.4,
      fontSize: 12, color: C.black, fontFace: F.body,
      bold: d.name.includes("★"), valign: "middle",
    });
    // Track
    s.addShape("rect", {
      x: baseX + labelW, y: y + 0.1, w: barMaxW, h: 0.22,
      fill: { color: C.white }, line: { color: C.border, width: 1 },
    });
    // Bar
    s.addShape("rect", {
      x: baseX + labelW, y: y + 0.1, w: barMaxW * d.val, h: 0.22,
      fill: { color: d.color }, line: { color: d.color },
    });
    // Value
    s.addText(d.val.toFixed(3), {
      x: baseX + labelW + barMaxW + 0.1, y, w: 0.9, h: 0.4,
      fontSize: 12, color: d.color, fontFace: F.body, bold: true,
      valign: "middle",
    });
  });

  // Callout
  s.addShape("roundRect", {
    x: 0.5, y: 6.05, w: 12.3, h: 0.85,
    fill: { color: C.white }, line: { color: C.warm, width: 2 },
    rectRadius: 0.1,
  });
  s.addText([
    { text: "Insight: ", options: { bold: true, color: C.warm } },
    { text: "1,500 task-specific examples + a pre-trained transformer beats zero-shot reasoning by frontier LLMs on this narrow task. LLMs don't replace specialized classifiers — they augment them.", options: {} },
  ], {
    x: 0.7, y: 6.1, w: 12.0, h: 0.75,
    fontSize: 12, color: C.black, fontFace: F.body, valign: "middle",
  });

  decor(s);
  pageNum(s, 6, TOTAL);
}

// ============================================================================
// Slide 7 — Live demo (community watcher screenshot)
// ============================================================================
{
  const s = pres.addSlide();
  bgCream(s);
  sectionLabel(s, "DEMO", "06");
  pageTitle(s, "Live moderator dashboard.");

  // Left side — screenshot or placeholder
  const shotX = 0.5, shotY = 2.0, shotW = 8.0, shotH = 4.7;
  const watcherImg = img("community_watcher.png");
  if (watcherImg) {
    s.addImage({
      path: watcherImg,
      x: shotX, y: shotY, w: shotW, h: shotH,
      sizing: { type: "contain", w: shotW, h: shotH },
    });
  } else {
    s.addShape("roundRect", {
      x: shotX, y: shotY, w: shotW, h: shotH,
      fill: { color: C.white }, line: { color: C.border, width: 2, dashType: "dash" },
      rectRadius: 0.08,
    });
    s.addText("[ Community watcher screenshot\nsave to presentation/screenshots/community_watcher.png ]", {
      x: shotX, y: shotY, w: shotW, h: shotH,
      fontSize: 14, color: C.charcoal, fontFace: F.body, italic: true,
      align: "center", valign: "middle",
    });
  }

  // Right side — features list
  const rx = 8.8, ry = 2.0;
  s.addText("r/QuietRoom watcher", {
    x: rx, y: ry, w: 4.4, h: 0.4,
    fontSize: 16, color: C.forest, fontFace: F.body, bold: true,
  });
  s.addText("31 simulated posts · 14 unique authors · 30-day timeline", {
    x: rx, y: ry + 0.4, w: 4.4, h: 0.4,
    fontSize: 11, color: C.charcoal, fontFace: F.body, italic: true,
  });

  const features = [
    { t: "Live counters",       b: "Posts screened, escalated, flagged update in real time." },
    { t: "Color-coded feed",    b: "Green = OK; Orange = LLM reviewed; Red = flagged." },
    { t: "Moderator queue",     b: "Only flagged posts surface for human review." },
    { t: "Profile drawer",      b: "Click a flagged post → user history + risk trajectory chart." },
    { t: "Recommended action",  b: "Severity-coded: outreach script + crisis resources." },
  ];
  features.forEach((f, i) => {
    const y = ry + 0.95 + i * 0.7;
    s.addShape("ellipse", {
      x: rx, y: y + 0.05, w: 0.18, h: 0.18,
      fill: { color: C.warm }, line: { color: C.warm },
    });
    s.addText(f.t, {
      x: rx + 0.3, y, w: 4.1, h: 0.3,
      fontSize: 12, color: C.forest, fontFace: F.body, bold: true,
    });
    s.addText(f.b, {
      x: rx + 0.3, y: y + 0.3, w: 4.1, h: 0.4,
      fontSize: 10, color: C.black, fontFace: F.body,
    });
  });

  decor(s);
  pageNum(s, 7, TOTAL);
}

// ============================================================================
// Slide 8 — Ablation study (with chart screenshot)
// ============================================================================
{
  const s = pres.addSlide();
  bgCream(s);
  sectionLabel(s, "ABLATION", "07");
  pageTitle(s, "Cost-aware: same accuracy, 14× cheaper.");

  // Chart area
  const cx = 0.5, cy = 2.0, cw = 7.8, ch = 4.8;
  const ablImg = img("ablation_chart.png");
  if (ablImg) {
    s.addImage({
      path: ablImg,
      x: cx, y: cy, w: cw, h: ch,
      sizing: { type: "contain", w: cw, h: ch },
    });
  } else {
    s.addShape("roundRect", {
      x: cx, y: cy, w: cw, h: ch,
      fill: { color: C.white }, line: { color: C.border, width: 2, dashType: "dash" },
      rectRadius: 0.08,
    });
    s.addText("[ Ablation cost-accuracy chart\nsave to presentation/screenshots/ablation_chart.png ]", {
      x: cx, y: cy, w: cw, h: ch,
      fontSize: 14, color: C.charcoal, fontFace: F.body, italic: true,
      align: "center", valign: "middle",
    });
  }

  // Right side: takeaway cards
  const rx = 8.6;
  const cards = [
    { hl: "★ F at threshold 0.65", body: "Matches Screener-only accuracy at $0.73/1k posts.", color: C.forest },
    { hl: "Naive ensemble (D)",    body: "Calling LLM on every post costs $10/1k for the same accuracy.", color: C.amber },
    { hl: "LLM-only (B,C)",        body: "Zero/few-shot LLMs alone underperform fine-tuned RoBERTa by 5–9 pp.", color: C.warm },
    { hl: "Tunable",               body: "Threshold trades cost vs. recall; deployable per community.", color: C.forestLt },
  ];
  cards.forEach((c, i) => {
    const y = 2.0 + i * 1.25;
    s.addShape("roundRect", {
      x: rx, y, w: 4.6, h: 1.05,
      fill: { color: C.white }, line: { color: c.color, width: 2 },
      rectRadius: 0.08,
    });
    s.addText(c.hl, {
      x: rx + 0.2, y: y + 0.1, w: 4.2, h: 0.4,
      fontSize: 13, color: c.color, fontFace: F.body, bold: true,
    });
    s.addText(c.body, {
      x: rx + 0.2, y: y + 0.45, w: 4.2, h: 0.55,
      fontSize: 10, color: C.black, fontFace: F.body,
    });
  });

  decor(s);
  pageNum(s, 8, TOTAL);
}

// ============================================================================
// Slide 9 — Kaggle leaderboard
// ============================================================================
{
  const s = pres.addSlide();
  bgCream(s);
  sectionLabel(s, "RESULTS / 2", "08");
  pageTitle(s, "Kaggle private leaderboard.");

  // Big rank tile
  s.addShape("roundRect", {
    x: 0.5, y: 2.0, w: 4.5, h: 4.8,
    fill: { color: C.forest }, line: { color: C.forest },
    rectRadius: 0.15,
  });
  s.addText("#2", {
    x: 0.5, y: 2.1, w: 4.5, h: 2.0,
    fontSize: 160, color: C.warmLt, fontFace: F.display, bold: true,
    align: "center",
  });
  s.addText("of 19 teams", {
    x: 0.5, y: 4.2, w: 4.5, h: 0.5,
    fontSize: 18, color: C.cream, fontFace: F.body, italic: true,
    align: "center",
  });
  s.addShape("line", {
    x: 1.7, y: 4.85, w: 2.1, h: 0,
    line: { color: C.warm, width: 2 },
  });
  s.addText("Sentinel multi-agent\nprivate score 0.79687", {
    x: 0.5, y: 5.0, w: 4.5, h: 0.9,
    fontSize: 16, color: C.cream, fontFace: F.body, bold: true,
    align: "center",
  });
  s.addText("Top 11% all-time", {
    x: 0.5, y: 6.1, w: 4.5, h: 0.4,
    fontSize: 13, color: C.warmLt, fontFace: F.body, italic: true,
    align: "center",
  });

  // Right side: comparison + screenshot
  const rx = 5.4;
  // Comparison table
  const colW = [2.7, 1.4, 1.4, 1.0];
  const tblY = 2.0;
  const headers = ["Submission", "Public", "Private", "Rank"];
  let xc = rx;
  headers.forEach((h, i) => {
    s.addShape("rect", {
      x: xc, y: tblY, w: colW[i], h: 0.4,
      fill: { color: C.forest }, line: { color: C.forest },
    });
    s.addText(h, {
      x: xc + 0.1, y: tblY, w: colW[i] - 0.2, h: 0.4,
      fontSize: 11, color: C.cream, fontFace: F.body, bold: true,
      valign: "middle",
    });
    xc += colW[i];
  });
  const rows = [
    ["DeBERTa-only",          "0.81711", "0.78515", "#3"],
    ["Sentinel multi-agent ★", "0.83053", "0.79687", "#2"],
  ];
  rows.forEach((row, rIdx) => {
    const y = tblY + (rIdx + 1) * 0.4;
    const isWin = row[0].includes("★");
    xc = rx;
    row.forEach((cell, cIdx) => {
      s.addShape("rect", {
        x: xc, y, w: colW[cIdx], h: 0.4,
        fill: { color: isWin ? "FFE9CB" : C.white },
        line: { color: C.border, width: 1 },
      });
      s.addText(cell, {
        x: xc + 0.1, y, w: colW[cIdx] - 0.2, h: 0.4,
        fontSize: 10, color: isWin ? C.warm : C.black, fontFace: F.body,
        bold: isWin, valign: "middle",
      });
      xc += colW[cIdx];
    });
  });

  // +1.17pp callout
  s.addShape("roundRect", {
    x: rx, y: 3.4, w: 7.5, h: 1.5,
    fill: { color: "FFE9CB" }, line: { color: C.warm, width: 2 },
    rectRadius: 0.1,
  });
  s.addText("+1.17 pp", {
    x: rx + 0.2, y: 3.5, w: 7.1, h: 0.6,
    fontSize: 30, color: C.warm, fontFace: F.display, bold: true,
  });
  s.addText("Multi-agent pipeline beats DeBERTa-only on the held-out 30 % private test set — direct evidence on real test data, not just validation.", {
    x: rx + 0.2, y: 4.15, w: 7.1, h: 0.7,
    fontSize: 11, color: C.black, fontFace: F.body,
  });

  // Optional Kaggle screenshot
  const kaggleImg = img("kaggle_leaderboard.png");
  if (kaggleImg) {
    s.addImage({
      path: kaggleImg,
      x: rx, y: 5.05, w: 7.5, h: 1.7,
      sizing: { type: "contain", w: 7.5, h: 1.7 },
    });
  } else {
    s.addShape("roundRect", {
      x: rx, y: 5.05, w: 7.5, h: 1.5,
      fill: { color: C.white }, line: { color: C.border, dashType: "dash" },
      rectRadius: 0.08,
    });
    s.addText("[ Kaggle leaderboard screenshot — save to screenshots/kaggle_leaderboard.png ]", {
      x: rx, y: 5.05, w: 7.5, h: 1.5,
      fontSize: 11, color: C.charcoal, fontFace: F.body, italic: true,
      align: "center", valign: "middle",
    });
  }
  s.addText("Note: late submission to a closed competition; rule allows scoring but no official ranking.",
    {
      x: rx, y: 6.62, w: 7.5, h: 0.3,
      fontSize: 9, color: C.charcoal, fontFace: F.body, italic: true,
    });

  pageNum(s, 9, TOTAL);
}

// ============================================================================
// Slide 10 — How the system reasons (single-post analyzer screenshot)
// ============================================================================
{
  const s = pres.addSlide();
  bgCream(s);
  sectionLabel(s, "REASONING", "09");
  pageTitle(s, "Catching what humans miss.");

  // Left half: explanation
  const lx = 0.5;
  s.addText("The masked-distress test", {
    x: lx, y: 2.1, w: 5.2, h: 0.5,
    fontSize: 18, color: C.forest, fontFace: F.body, bold: true,
  });
  s.addText("Input post (sarcastic farewell):", {
    x: lx, y: 2.7, w: 5.2, h: 0.3,
    fontSize: 11, color: C.charcoal, fontFace: F.body, italic: true,
  });
  s.addShape("roundRect", {
    x: lx, y: 3.0, w: 5.2, h: 0.7,
    fill: { color: C.white }, line: { color: C.warm, width: 2 },
    rectRadius: 0.06,
  });
  s.addText("“lol probably my last post haha”", {
    x: lx + 0.2, y: 3.0, w: 5.0, h: 0.7,
    fontSize: 13, color: C.black, fontFace: F.body, italic: true,
    valign: "middle",
  });

  s.addText("Pipeline trace", {
    x: lx, y: 4.0, w: 5.2, h: 0.4,
    fontSize: 14, color: C.forest, fontFace: F.body, bold: true,
  });
  const steps = [
    { num: "1", t: "Screener", b: "Hesitates — confidence below 0.75 threshold." },
    { num: "2", t: "Adversarial Agent", b: "Recognizes sarcasm + farewell coding → flags." },
    { num: "3", t: "Judge", b: "Adversarial overrides Screener → STRESSED 85 %." },
  ];
  steps.forEach((step, i) => {
    const y = 4.5 + i * 0.7;
    s.addShape("ellipse", {
      x: lx, y, w: 0.45, h: 0.45,
      fill: { color: C.forest }, line: { color: C.forest },
    });
    s.addText(step.num, {
      x: lx, y, w: 0.45, h: 0.45,
      fontSize: 16, color: C.cream, fontFace: F.body, bold: true,
      align: "center", valign: "middle",
    });
    s.addText(step.t, {
      x: lx + 0.65, y, w: 4.6, h: 0.25,
      fontSize: 12, color: C.forest, fontFace: F.body, bold: true,
    });
    s.addText(step.b, {
      x: lx + 0.65, y: y + 0.25, w: 4.6, h: 0.4,
      fontSize: 11, color: C.black, fontFace: F.body,
    });
  });

  // Right: screenshot
  const rx = 6.0, ry = 2.1;
  const maskedImg = img("masked_distress_demo.png");
  if (maskedImg) {
    s.addImage({
      path: maskedImg,
      x: rx, y: ry, w: 6.8, h: 4.7,
      sizing: { type: "contain", w: 6.8, h: 4.7 },
    });
  } else {
    s.addShape("roundRect", {
      x: rx, y: ry, w: 6.8, h: 4.7,
      fill: { color: C.white }, line: { color: C.border, width: 2, dashType: "dash" },
      rectRadius: 0.08,
    });
    s.addText("[ Masked-distress demo screenshot — save to screenshots/masked_distress_demo.png ]", {
      x: rx, y: ry, w: 6.8, h: 4.7,
      fontSize: 12, color: C.charcoal, fontFace: F.body, italic: true,
      align: "center", valign: "middle",
    });
  }

  decor(s);
  pageNum(s, 10, TOTAL);
}

// ============================================================================
// Slide 11 — Ethics + Limitations (combined)
// ============================================================================
{
  const s = pres.addSlide();
  bgCream(s);
  sectionLabel(s, "ETHICS & LIMITATIONS", "10");
  pageTitle(s, "Built for human oversight.");

  // Left: ethical commitments
  s.addShape("rect", {
    x: 0.5, y: 2.1, w: 6.2, h: 0.5,
    fill: { color: C.forest }, line: { color: C.forest },
  });
  s.addText("Ethical commitments", {
    x: 0.7, y: 2.1, w: 6.0, h: 0.5,
    fontSize: 14, color: C.cream, fontFace: F.body, bold: true,
    valign: "middle",
  });

  const ethics = [
    { t: "Not diagnostic",      b: "System flags posts; humans take final action." },
    { t: "Bias acknowledged",   b: "All prompts published for audit; ablation isolates contributions." },
    { t: "Privacy by gating",   b: "86 % of posts never reach an external API." },
    { t: "Public anonymized data", b: "Trained only on the publicly released Dreaddit corpus." },
  ];
  ethics.forEach((e, i) => {
    const y = 2.75 + i * 0.95;
    s.addShape("roundRect", {
      x: 0.5, y, w: 6.2, h: 0.85,
      fill: { color: C.white }, line: { color: C.border, width: 1 },
      rectRadius: 0.05,
    });
    s.addText(e.t, {
      x: 0.7, y: y + 0.08, w: 5.8, h: 0.3,
      fontSize: 12, color: C.warm, fontFace: F.body, bold: true,
    });
    s.addText(e.b, {
      x: 0.7, y: y + 0.38, w: 5.8, h: 0.45,
      fontSize: 10, color: C.black, fontFace: F.body,
    });
  });

  // Right: limitations + future
  s.addShape("rect", {
    x: 7.0, y: 2.1, w: 5.8, h: 0.5,
    fill: { color: C.warm }, line: { color: C.warm },
  });
  s.addText("Limitations · Future work", {
    x: 7.2, y: 2.1, w: 5.6, h: 0.5,
    fontSize: 14, color: C.cream, fontFace: F.body, bold: true,
    valign: "middle",
  });

  const limits = [
    { t: "DeBERTa-v3 instability",  b: "Switched to RoBERTa-base for stable training on small data." },
    { t: "Gemini quota limited",    b: "Free tier of 20 calls/day blocked full Gemini comparison." },
    { t: "Single-post evaluation",  b: "Future: longitudinal user histories (cf. arXiv 2510.14889)." },
    { t: "Per-community thresholds", b: "Future: auto-tune escalation per subreddit base rate." },
  ];
  limits.forEach((l, i) => {
    const y = 2.75 + i * 0.95;
    s.addShape("roundRect", {
      x: 7.0, y, w: 5.8, h: 0.85,
      fill: { color: C.white }, line: { color: C.border, width: 1 },
      rectRadius: 0.05,
    });
    s.addText(l.t, {
      x: 7.2, y: y + 0.08, w: 5.4, h: 0.3,
      fontSize: 12, color: C.warm, fontFace: F.body, bold: true,
    });
    s.addText(l.b, {
      x: 7.2, y: y + 0.38, w: 5.4, h: 0.45,
      fontSize: 10, color: C.black, fontFace: F.body,
    });
  });

  decor(s);
  pageNum(s, 11, TOTAL);
}

// ============================================================================
// Slide 12 — Conclusion + Thank you
// ============================================================================
{
  const s = pres.addSlide();
  bgForest(s);

  // Side band
  s.addShape("rect", {
    x: 0.0, y: 0.0, w: 2.33, h: 7.5,
    fill: { color: C.forestDk }, line: { color: C.forestDk },
  });
  s.addText("11", {
    x: 0.4, y: 0.4, w: 1.0, h: 0.4,
    fontSize: 12, color: C.warmLt, fontFace: F.display, bold: true,
  });
  s.addText("CONCLUSION", {
    x: 0.4, y: 1.0, w: 1.5, h: 0.4,
    fontSize: 11, color: C.cream, fontFace: F.body, bold: true,
    charSpacing: 4,
  });

  // Main title
  s.addText("Thank you.", {
    x: 2.8, y: 0.7, w: 10, h: 1.3,
    fontSize: 90, color: C.cream, fontFace: F.display, bold: true,
  });
  s.addText("Three rubric requirements + one novel contribution.", {
    x: 2.8, y: 2.1, w: 10, h: 0.5,
    fontSize: 18, color: C.warmLt, fontFace: F.body, italic: true,
  });

  // Two columns
  // Rubric satisfied
  s.addShape("rect", {
    x: 2.8, y: 2.85, w: 4.7, h: 0.4,
    fill: { color: C.warmLt }, line: { color: C.warmLt },
  });
  s.addText("✓ Rubric satisfied", {
    x: 2.95, y: 2.85, w: 4.5, h: 0.4,
    fontSize: 13, color: C.forestDk, fontFace: F.body, bold: true,
    valign: "middle",
  });
  const reqs = [
    "Beat baselines · RoBERTa +33pp over majority",
    "PyTorch DL method · RoBERTa fine-tune",
    "LLM vs DL comparison · with McNemar test",
    "Ablation · 7 configs × accuracy × cost",
    "Ethical considerations · documented prompts",
  ];
  reqs.forEach((r, i) => {
    s.addText("•  " + r, {
      x: 2.95, y: 3.4 + i * 0.4, w: 4.5, h: 0.35,
      fontSize: 12, color: C.cream, fontFace: F.body,
    });
  });

  // Novel contribution
  s.addShape("rect", {
    x: 7.8, y: 2.85, w: 5.0, h: 0.4,
    fill: { color: C.warm }, line: { color: C.warm },
  });
  s.addText("★ Novel contribution", {
    x: 7.95, y: 2.85, w: 4.8, h: 0.4,
    fontSize: 13, color: C.cream, fontFace: F.body, bold: true,
    valign: "middle",
  });
  const novelLines = [
    { t: "Confidence-gated multi-agent routing", color: C.cream, bold: true },
    { t: "", color: C.cream, bold: false },
    { t: "$0.73 / 1k posts vs. $10 naive ensemble", color: C.warmLt, bold: true },
    { t: "+1.17 pp over DeBERTa-only on Kaggle test", color: C.warmLt, bold: true },
    { t: "Tied #2 of 19 teams (top 11 % all-time)", color: C.warmLt, bold: true },
    { t: "", color: C.cream, bold: false },
    { t: "51 commits · 7 reproducible notebooks", color: C.cream, bold: false },
    { t: "MCP server + Streamlit demos", color: C.cream, bold: false },
  ];
  novelLines.forEach((line, i) => {
    s.addText(line.t, {
      x: 7.95, y: 3.4 + i * 0.32, w: 4.8, h: 0.3,
      fontSize: 11, color: line.color, fontFace: F.body, bold: line.bold,
    });
  });

  // Bottom strip
  s.addShape("line", {
    x: 2.8, y: 6.5, w: 10, h: 0,
    line: { color: C.warmLt, width: 1 },
  });
  s.addText("github.com/Harshxth/Sentinel-AI", {
    x: 2.8, y: 6.7, w: 6, h: 0.3,
    fontSize: 11, color: C.warmLt, fontFace: F.body, italic: true,
  });
  s.addText("Questions?", {
    x: 9.0, y: 6.7, w: 4, h: 0.3,
    fontSize: 14, color: C.cream, fontFace: F.body, bold: true,
    align: "right",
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
