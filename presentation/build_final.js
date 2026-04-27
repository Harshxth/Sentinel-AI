/**
 * Sentinel AI — Final clean deck (12 slides, custom design, no template).
 * Run: node presentation/build_final.js
 *
 * Design language:
 *   - Cream backgrounds, forest-green accents, warm terracotta highlights
 *   - Generous whitespace, big readable type, one idea per slide
 *   - No stock photos, no decorative graphic noise
 *   - 4 real project screenshots embedded full-bleed where appropriate
 */
const pptxgen = require("pptxgenjs");
const path = require("path");
const fs = require("fs");

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5 in
pres.author = "Harshith Gujjeti";
pres.title = "Sentinel AI: Multi-Agent Stress Detection";

// ----------------------------------------------------------------------------
// Tokens
// ----------------------------------------------------------------------------
const C = {
  cream:    "FFF4DA",
  creamDk:  "F5E6C0",
  forest:   "376D50",
  forestLt: "5D8E76",
  forestDk: "1F4530",
  black:    "151515",
  charcoal: "3A3A3A",
  textMute: "6B6B6B",
  warm:     "B85042",  // terracotta
  warmLt:   "E07857",
  gold:     "D4A017",
  green:    "5B8A4A",
  red:      "A8332E",
  border:   "D9C9A0",
  white:    "FFFFFF",
};
const F = {
  display: "Calibri",  // headings (will use bold)
  body:    "Calibri",
  bodyLt:  "Calibri Light",
};

const SHOTS = path.resolve(__dirname, "screenshots");
const img = name => {
  const p = path.join(SHOTS, name);
  return fs.existsSync(p) ? p : null;
};

const TOTAL = 12;
function footer(s, n) {
  // Bottom-left: brand, bottom-right: page no
  s.addShape("line", { x: 0.5, y: 7.0, w: 1.2, h: 0, line: { color: C.warm, width: 2 } });
  s.addText("SENTINEL AI · ISM 6561", {
    x: 0.5, y: 7.05, w: 5, h: 0.3,
    fontSize: 9, color: C.textMute, fontFace: F.body, bold: true, charSpacing: 4,
  });
  s.addText(`${String(n).padStart(2, "0")} / ${String(TOTAL).padStart(2, "0")}`, {
    x: 11.8, y: 7.05, w: 1.0, h: 0.3,
    fontSize: 9, color: C.textMute, fontFace: F.body, align: "right",
  });
}

function eyebrow(s, label) {
  // Top-left small section label
  s.addShape("rect", {
    x: 0.5, y: 0.5, w: 0.18, h: 0.18,
    fill: { color: C.warm }, line: { color: C.warm },
  });
  s.addText(label, {
    x: 0.78, y: 0.43, w: 8.0, h: 0.32,
    fontSize: 11, color: C.forest, fontFace: F.body, bold: true, charSpacing: 6,
  });
}

function slideTitle(s, title, sub) {
  s.addText(title, {
    x: 0.5, y: 0.95, w: 12.3, h: 1.0,
    fontSize: 36, color: C.black, fontFace: F.display, bold: true,
  });
  if (sub) {
    s.addText(sub, {
      x: 0.5, y: 1.85, w: 12.3, h: 0.4,
      fontSize: 14, color: C.charcoal, fontFace: F.bodyLt, italic: true,
    });
  }
}

// ============================================================================
// Slide 1 — Title (forest bg, minimal)
// ============================================================================
{
  const s = pres.addSlide();
  s.background = { color: C.forest };

  // Brand strip top
  s.addText("SENTINEL AI", {
    x: 0.7, y: 0.7, w: 8, h: 0.4,
    fontSize: 12, color: C.cream, fontFace: F.body, bold: true, charSpacing: 8,
  });

  // Title
  s.addText("Sentinel AI", {
    x: 0.7, y: 2.6, w: 12, h: 1.6,
    fontSize: 96, color: C.cream, fontFace: F.display, bold: true,
  });
  s.addText("Multi-Agent Stress Detection in Social Media", {
    x: 0.7, y: 4.0, w: 12, h: 0.6,
    fontSize: 22, color: C.warmLt, fontFace: F.body, italic: true,
  });

  // Accent rule
  s.addShape("line", {
    x: 0.7, y: 5.2, w: 1.5, h: 0,
    line: { color: C.warm, width: 3 },
  });

  // Course + team
  s.addText("ISM 6561 — Deep Learning · Spring 2026", {
    x: 0.7, y: 5.4, w: 12, h: 0.4,
    fontSize: 14, color: C.cream, fontFace: F.body, bold: true,
  });
  s.addText("Harshith Gujjeti  ·  [Member 2]  ·  [Member 3]", {
    x: 0.7, y: 5.85, w: 12, h: 0.4,
    fontSize: 13, color: C.cream, fontFace: F.body,
  });
  s.addText("github.com/Harshxth/Sentinel-AI", {
    x: 0.7, y: 6.3, w: 12, h: 0.4,
    fontSize: 11, color: C.warmLt, fontFace: F.body, italic: true,
  });
}

// ============================================================================
// Slide 2 — The Problem
// ============================================================================
{
  const s = pres.addSlide();
  s.background = { color: C.cream };
  eyebrow(s, "01  ·  THE PROBLEM");
  slideTitle(s, "Mental-health moderation\ndoesn't scale.", null);

  // Three big stat cards
  const stats = [
    { num: "5%",   label: "of posts get human review",                  c: C.warm },
    { num: "20×",  label: "volume vs. moderator capacity",              c: C.forest },
    { num: "?",    label: "masked-distress posts slip past keyword filters", c: C.gold },
  ];
  const cardY = 3.2, cardH = 1.7;
  stats.forEach((stat, i) => {
    const x = 0.5 + i * 4.3;
    s.addShape("roundRect", {
      x, y: cardY, w: 4.0, h: cardH,
      fill: { color: C.white }, line: { color: stat.c, width: 3 },
      rectRadius: 0.12,
    });
    s.addText(stat.num, {
      x, y: cardY + 0.05, w: 4.0, h: 0.95,
      fontSize: 72, color: stat.c, fontFace: F.display, bold: true,
      align: "center",
    });
    s.addText(stat.label, {
      x: x + 0.2, y: cardY + 1.05, w: 3.6, h: 0.55,
      fontSize: 12, color: C.charcoal, fontFace: F.body, align: "center",
    });
  });

  // Three example posts
  s.addText("What keyword filters miss:", {
    x: 0.5, y: 5.4, w: 12, h: 0.4,
    fontSize: 14, color: C.forest, fontFace: F.body, bold: true,
  });
  const exs = [
    ["“lol probably my last post for a while haha”",        "Sarcastic farewell"],
    ["“thanks for everything yall, take care of yourselves”", "Coded goodbye"],
    ["“my therapist asked what I do for fun. We both knew.”", "Dark humor"],
  ];
  exs.forEach((ex, i) => {
    const y = 5.85 + i * 0.32;
    s.addText(ex[0], {
      x: 0.7, y, w: 8.8, h: 0.3,
      fontSize: 11, color: C.black, fontFace: F.bodyLt, italic: true,
    });
    s.addText(ex[1], {
      x: 9.7, y, w: 3.2, h: 0.3,
      fontSize: 10, color: C.warm, fontFace: F.body, bold: true,
    });
  });

  footer(s, 2);
}

// ============================================================================
// Slide 3 — Dataset
// ============================================================================
{
  const s = pres.addSlide();
  s.background = { color: C.cream };
  eyebrow(s, "02  ·  DATASET & TASK");
  slideTitle(s, "SoAI Datathon 2023 on Kaggle.", "Dreaddit corpus · binary stress classification · accuracy metric");

  // Left: text
  const lx = 0.5;
  s.addText("Source", {
    x: lx, y: 2.6, w: 6.5, h: 0.4,
    fontSize: 14, color: C.forest, fontFace: F.body, bold: true,
  });
  s.addText("Dreaddit (Turcan & McKeown, 2019) — anonymized Reddit posts from r/stress, r/homeless, r/anxiety, r/relationships, r/assistance. ~120 columns: text, LIWC psycholinguistic features, social signals.", {
    x: lx, y: 3.0, w: 6.5, h: 1.3,
    fontSize: 12, color: C.black, fontFace: F.body,
  });

  s.addText("Splits", {
    x: lx, y: 4.45, w: 6.5, h: 0.4,
    fontSize: 14, color: C.forest, fontFace: F.body, bold: true,
  });
  s.addText("80/20 stratified train-val split (seed 42), reused across every notebook for direct comparability between methods.", {
    x: lx, y: 4.85, w: 6.5, h: 0.9,
    fontSize: 12, color: C.black, fontFace: F.body,
  });

  // Right: stat cards
  const cardX = 7.3;
  const cards = [
    { num: "1,987", label: "training posts",            c: C.forest },
    { num: "853",   label: "test posts (labels hidden)", c: C.warm },
    { num: "52%",   label: "stressed (near-balanced)",  c: C.gold },
    { num: "5",     label: "subreddits represented",    c: C.forestLt },
  ];
  cards.forEach((c, i) => {
    const y = 2.6 + i * 1.05;
    s.addShape("roundRect", {
      x: cardX, y, w: 5.5, h: 0.9,
      fill: { color: C.white }, line: { color: c.c, width: 2 },
      rectRadius: 0.08,
    });
    s.addText(c.num, {
      x: cardX + 0.2, y: y + 0.05, w: 1.8, h: 0.8,
      fontSize: 32, color: c.c, fontFace: F.display, bold: true, valign: "middle",
    });
    s.addText(c.label, {
      x: cardX + 2.1, y: y + 0.2, w: 3.2, h: 0.5,
      fontSize: 12, color: C.black, fontFace: F.body, valign: "middle",
    });
  });

  footer(s, 3);
}

// ============================================================================
// Slide 4 — Methods compared
// ============================================================================
{
  const s = pres.addSlide();
  s.background = { color: C.cream };
  eyebrow(s, "03  ·  METHODS");
  slideTitle(s, "Seven approaches we compared.",
    "Per rubric: multiple methods · ≥1 PyTorch DL method · LLM vs. traditional comparison");

  const headers = ["Category", "Method", "Notebook", "Type"];
  const rows = [
    ["Heuristic",     "Random / Majority class",                    "02", "Baseline"],
    ["Classical ML",  "TF-IDF + Logistic Regression",               "02", "Baseline"],
    ["Deep learning", "PyTorch Bidirectional LSTM",                 "02", "Baseline"],
    ["Transformer",   "RoBERTa-base fine-tuned",                    "03", "★ Required DL method"],
    ["LLM zero-shot", "Claude Sonnet 4.6",                          "04", "LLM"],
    ["LLM few-shot",  "Claude Sonnet 4.6 (10 examples)",            "04", "LLM"],
    ["Multi-agent",   "Sentinel pipeline (Screener+Adv+Judge)",     "05", "★ Novel contribution"],
  ];
  const colW = [2.4, 5.5, 1.4, 3.0];
  const tblX = 0.5, tblY = 2.7, rowH = 0.42;

  let xc = tblX;
  headers.forEach((h, i) => {
    s.addShape("rect", {
      x: xc, y: tblY, w: colW[i], h: rowH,
      fill: { color: C.forest }, line: { color: C.forest },
    });
    s.addText(h, {
      x: xc + 0.15, y: tblY, w: colW[i] - 0.3, h: rowH,
      fontSize: 12, color: C.cream, fontFace: F.body, bold: true, valign: "middle",
    });
    xc += colW[i];
  });

  rows.forEach((row, rIdx) => {
    const y = tblY + (rIdx + 1) * rowH;
    const star = row[3].includes("★");
    xc = tblX;
    row.forEach((cell, cIdx) => {
      s.addShape("rect", {
        x: xc, y, w: colW[cIdx], h: rowH,
        fill: { color: star ? "FFE9CB" : (rIdx % 2 ? C.white : C.creamDk) },
        line: { color: C.border, width: 1 },
      });
      s.addText(cell, {
        x: xc + 0.15, y, w: colW[cIdx] - 0.3, h: rowH,
        fontSize: 11, color: star ? C.warm : C.black, fontFace: F.body,
        bold: star, valign: "middle",
      });
      xc += colW[cIdx];
    });
  });

  footer(s, 4);
}

// ============================================================================
// Slide 5 — Architecture (4-step reasoning trace)
// ============================================================================
{
  const s = pres.addSlide();
  s.background = { color: C.cream };
  eyebrow(s, "04  ·  ARCHITECTURE");
  slideTitle(s, "Four-step reasoning pipeline.",
    "Walk-through: post = “lol probably my last post haha”");

  // Four step cards in a 2x2 grid
  const steps = [
    { n: "1", t: "SCREENER",         a: "RoBERTa fine-tuned",         b: "Hesitates — confidence falls below the 0.75 threshold. Casual surface tone confuses a one-shot classifier; it can't decide alone.",                  c: C.forest },
    { n: "2", t: "ADVERSARIAL AGENT", a: "Claude Sonnet 4.6",          b: "Reads the post with a masked-distress prompt. Recognizes the sarcastic-farewell pattern and flags as STRESSED.",                                       c: C.warm },
    { n: "3", t: "JUDGE",            a: "Deterministic combiner",     b: "Adversarial overrides Screener on disagreement (it was prompted for the cases the Screener tends to miss). Final verdict: STRESSED, 85% confidence.", c: C.forestDk },
    { n: "4", t: "PROFILE REVIEW",   a: "Community context",          b: "System pulls the user's recent posts in r/QuietRoom, plots a risk-trajectory chart, surfaces concerning patterns BEFORE moderator action.",            c: C.gold },
  ];

  const gridX = 0.5, gridY = 2.6, cellW = 6.15, cellH = 2.05, gap = 0.2;
  steps.forEach((step, i) => {
    const col = i % 2, row = Math.floor(i / 2);
    const x = gridX + col * (cellW + gap);
    const y = gridY + row * (cellH + gap);

    s.addShape("roundRect", {
      x, y, w: cellW, h: cellH,
      fill: { color: C.white }, line: { color: step.c, width: 2 },
      rectRadius: 0.1,
    });
    // Big number
    s.addShape("ellipse", {
      x: x + 0.25, y: y + 0.3, w: 0.6, h: 0.6,
      fill: { color: step.c }, line: { color: step.c },
    });
    s.addText(step.n, {
      x: x + 0.25, y: y + 0.3, w: 0.6, h: 0.6,
      fontSize: 22, color: C.cream, fontFace: F.display, bold: true,
      align: "center", valign: "middle",
    });
    // Title
    s.addText(step.t, {
      x: x + 1.05, y: y + 0.25, w: cellW - 1.2, h: 0.4,
      fontSize: 16, color: step.c, fontFace: F.display, bold: true, charSpacing: 2,
    });
    s.addText(step.a, {
      x: x + 1.05, y: y + 0.62, w: cellW - 1.2, h: 0.3,
      fontSize: 11, color: C.charcoal, fontFace: F.bodyLt, italic: true,
    });
    // Body
    s.addText(step.b, {
      x: x + 0.3, y: y + 1.05, w: cellW - 0.5, h: 0.95,
      fontSize: 11, color: C.black, fontFace: F.body,
    });
  });

  footer(s, 5);
}

// ============================================================================
// Slide 6 — Validation results
// ============================================================================
{
  const s = pres.addSlide();
  s.background = { color: C.cream };
  eyebrow(s, "05  ·  RESULTS / 1");
  slideTitle(s, "RoBERTa beats every baseline.", "Validation accuracy on stratified 20% hold-out (seed 42)");

  const data = [
    { name: "Random (biased)",        val: 0.49, c: C.charcoal },
    { name: "Majority class",         val: 0.53, c: C.charcoal },
    { name: "PyTorch BiLSTM",         val: 0.71, c: C.forestLt },
    { name: "Claude zero-shot",       val: 0.78, c: C.warmLt },
    { name: "TF-IDF + LogReg",        val: 0.80, c: C.forestLt },
    { name: "Claude few-shot",        val: 0.81, c: C.warmLt },
    { name: "RoBERTa fine-tuned ★",   val: 0.86, c: C.forest },
  ];
  const baseX = 0.5, baseY = 2.7;
  const labelW = 3.4, barMaxW = 7.6;

  data.forEach((d, i) => {
    const y = baseY + i * 0.45;
    s.addText(d.name, {
      x: baseX, y, w: labelW, h: 0.4,
      fontSize: 12, color: C.black, fontFace: F.body,
      bold: d.name.includes("★"), valign: "middle",
    });
    s.addShape("rect", {
      x: baseX + labelW, y: y + 0.1, w: barMaxW, h: 0.22,
      fill: { color: C.white }, line: { color: C.border, width: 1 },
    });
    s.addShape("rect", {
      x: baseX + labelW, y: y + 0.1, w: barMaxW * d.val, h: 0.22,
      fill: { color: d.c }, line: { color: d.c },
    });
    s.addText(d.val.toFixed(3), {
      x: baseX + labelW + barMaxW + 0.1, y, w: 0.9, h: 0.4,
      fontSize: 12, color: d.c, fontFace: F.body, bold: true, valign: "middle",
    });
  });

  // Insight box
  s.addShape("roundRect", {
    x: 0.5, y: 6.0, w: 12.3, h: 0.8,
    fill: { color: C.white }, line: { color: C.warm, width: 2 },
    rectRadius: 0.08,
  });
  s.addText([
    { text: "Insight: ", options: { bold: true, color: C.warm } },
    { text: "1,500 task-specific examples + a pre-trained transformer beats zero-shot reasoning by a frontier LLM on this narrow task. LLMs don't replace specialized classifiers — they augment them on the hard minority of cases." },
  ], {
    x: 0.7, y: 6.05, w: 12.0, h: 0.7,
    fontSize: 12, color: C.black, fontFace: F.body, valign: "middle",
  });

  footer(s, 6);
}

// ============================================================================
// Slide 7 — Multi-agent demo (full-bleed community watcher)
// ============================================================================
{
  const s = pres.addSlide();
  s.background = { color: C.cream };
  eyebrow(s, "06  ·  DEMO");
  slideTitle(s, "Live moderator dashboard.",
    "Streamlit community watcher · r/QuietRoom (simulated)");

  // Big screenshot
  const cw = img("community_watcher.png");
  if (cw) {
    s.addImage({
      path: cw, x: 0.5, y: 2.5, w: 8.2, h: 4.4,
      sizing: { type: "contain", w: 8.2, h: 4.4 },
    });
  } else {
    s.addShape("roundRect", {
      x: 0.5, y: 2.5, w: 8.2, h: 4.4,
      fill: { color: C.white }, line: { color: C.border, width: 2, dashType: "dash" },
      rectRadius: 0.08,
    });
    s.addText("[community_watcher.png]", {
      x: 0.5, y: 2.5, w: 8.2, h: 4.4,
      fontSize: 12, color: C.charcoal, fontFace: F.body, italic: true,
      align: "center", valign: "middle",
    });
  }

  // Right side: features
  const rx = 9.0;
  s.addText("What the moderator sees", {
    x: rx, y: 2.7, w: 4.0, h: 0.4,
    fontSize: 16, color: C.forest, fontFace: F.body, bold: true,
  });
  const features = [
    "Live counters · screened, escalated, flagged",
    "Color-coded feed: green OK · orange LLM-reviewed · red flagged",
    "Moderator queue surfaces only flagged posts",
    "Click a flagged post → user profile + post history + risk trajectory",
    "Severity-coded recommendations + crisis resources (988, Crisis Text Line)",
  ];
  features.forEach((f, i) => {
    const y = 3.3 + i * 0.7;
    s.addShape("ellipse", {
      x: rx, y: y + 0.1, w: 0.15, h: 0.15,
      fill: { color: C.warm }, line: { color: C.warm },
    });
    s.addText(f, {
      x: rx + 0.3, y, w: 4.0, h: 0.6,
      fontSize: 11, color: C.black, fontFace: F.body,
    });
  });

  footer(s, 7);
}

// ============================================================================
// Slide 8 — Reasoning trace (masked distress demo + 4 steps)
// ============================================================================
{
  const s = pres.addSlide();
  s.background = { color: C.cream };
  eyebrow(s, "07  ·  REASONING");
  slideTitle(s, "Catching what humans miss.",
    "Worked example: how the 4 agents flip a casual-looking post to STRESSED");

  // Left: example + flow
  const lx = 0.5;
  s.addText("Input post (sarcastic farewell):", {
    x: lx, y: 2.5, w: 5.5, h: 0.3,
    fontSize: 11, color: C.charcoal, fontFace: F.body, italic: true,
  });
  s.addShape("roundRect", {
    x: lx, y: 2.85, w: 5.5, h: 0.7,
    fill: { color: C.white }, line: { color: C.warm, width: 2 },
    rectRadius: 0.06,
  });
  s.addText("“lol probably my last post haha”", {
    x: lx + 0.2, y: 2.85, w: 5.3, h: 0.7,
    fontSize: 14, color: C.black, fontFace: F.body, italic: true, valign: "middle",
  });

  // 4 steps as compact rows
  const steps = [
    { n: "1", t: "Screener (RoBERTa)",   b: "Hesitates · confidence < 0.75 → escalate", c: C.forest },
    { n: "2", t: "Adversarial (Claude)", b: "Recognizes farewell coding → STRESSED",   c: C.warm },
    { n: "3", t: "Judge",                 b: "Adversarial wins disagreement · 85% conf", c: C.forestDk },
    { n: "4", t: "Profile review",        b: "Pulls user history + risk-trajectory chart", c: C.gold },
  ];
  steps.forEach((step, i) => {
    const y = 3.85 + i * 0.7;
    s.addShape("ellipse", {
      x: lx, y: y + 0.05, w: 0.5, h: 0.5,
      fill: { color: step.c }, line: { color: step.c },
    });
    s.addText(step.n, {
      x: lx, y: y + 0.05, w: 0.5, h: 0.5,
      fontSize: 18, color: C.cream, fontFace: F.display, bold: true,
      align: "center", valign: "middle",
    });
    s.addText(step.t, {
      x: lx + 0.65, y, w: 5.0, h: 0.3,
      fontSize: 12, color: step.c, fontFace: F.body, bold: true,
    });
    s.addText(step.b, {
      x: lx + 0.65, y: y + 0.3, w: 5.0, h: 0.3,
      fontSize: 11, color: C.black, fontFace: F.bodyLt,
    });
  });

  // Right: screenshot
  const md = img("masked_distress_demo.png");
  if (md) {
    s.addImage({
      path: md, x: 6.5, y: 2.5, w: 6.5, h: 4.4,
      sizing: { type: "contain", w: 6.5, h: 4.4 },
    });
  } else {
    s.addShape("roundRect", {
      x: 6.5, y: 2.5, w: 6.5, h: 4.4,
      fill: { color: C.white }, line: { color: C.border, dashType: "dash" },
      rectRadius: 0.08,
    });
    s.addText("[masked_distress_demo.png]", {
      x: 6.5, y: 2.5, w: 6.5, h: 4.4,
      fontSize: 12, color: C.charcoal, fontFace: F.body, italic: true,
      align: "center", valign: "middle",
    });
  }

  footer(s, 8);
}

// ============================================================================
// Slide 9 — Ablation study (chart + cards)
// ============================================================================
{
  const s = pres.addSlide();
  s.background = { color: C.cream };
  eyebrow(s, "08  ·  ABLATION");
  slideTitle(s, "Same accuracy, 14× cheaper.",
    "Cost-accuracy trade-off across 7 configurations");

  const ab = img("ablation_chart.png");
  if (ab) {
    s.addImage({
      path: ab, x: 0.5, y: 2.5, w: 7.8, h: 4.4,
      sizing: { type: "contain", w: 7.8, h: 4.4 },
    });
  } else {
    s.addShape("roundRect", {
      x: 0.5, y: 2.5, w: 7.8, h: 4.4,
      fill: { color: C.white }, line: { color: C.border, dashType: "dash" },
      rectRadius: 0.08,
    });
    s.addText("[ablation_chart.png]", {
      x: 0.5, y: 2.5, w: 7.8, h: 4.4,
      fontSize: 12, color: C.charcoal, fontFace: F.body, italic: true,
      align: "center", valign: "middle",
    });
  }

  // Right: takeaway cards
  const rx = 8.6;
  const cards = [
    { hl: "★ F · threshold 0.65", body: "Matches Screener-only at $0.73 / 1k posts.", c: C.forest },
    { hl: "Naive ensemble (D)",   body: "$10 / 1k for the same accuracy — wasteful.", c: C.warm },
    { hl: "LLM-only (B, C)",      body: "Underperforms RoBERTa by 5–9 percentage points.", c: C.warmLt },
    { hl: "Tunable threshold",    body: "Trade cost vs. recall per community base rate.", c: C.forestLt },
  ];
  cards.forEach((c, i) => {
    const y = 2.5 + i * 1.15;
    s.addShape("roundRect", {
      x: rx, y, w: 4.3, h: 1.0,
      fill: { color: C.white }, line: { color: c.c, width: 2 },
      rectRadius: 0.08,
    });
    s.addText(c.hl, {
      x: rx + 0.15, y: y + 0.08, w: 4.0, h: 0.35,
      fontSize: 13, color: c.c, fontFace: F.body, bold: true,
    });
    s.addText(c.body, {
      x: rx + 0.15, y: y + 0.43, w: 4.0, h: 0.55,
      fontSize: 10, color: C.black, fontFace: F.body,
    });
  });

  footer(s, 9);
}

// ============================================================================
// Slide 10 — Kaggle leaderboard
// ============================================================================
{
  const s = pres.addSlide();
  s.background = { color: C.cream };
  eyebrow(s, "09  ·  RESULTS / 2");
  slideTitle(s, "Kaggle private leaderboard.",
    "Multi-agent pipeline beats DeBERTa-only on real held-out test data");

  // Left: big rank tile
  s.addShape("roundRect", {
    x: 0.5, y: 2.5, w: 4.3, h: 4.4,
    fill: { color: C.forest }, line: { color: C.forest },
    rectRadius: 0.12,
  });
  s.addText("#2", {
    x: 0.5, y: 2.6, w: 4.3, h: 1.9,
    fontSize: 150, color: C.warmLt, fontFace: F.display, bold: true,
    align: "center",
  });
  s.addText("of 19 teams", {
    x: 0.5, y: 4.5, w: 4.3, h: 0.5,
    fontSize: 18, color: C.cream, fontFace: F.body, italic: true,
    align: "center",
  });
  s.addShape("line", {
    x: 1.7, y: 5.1, w: 1.9, h: 0,
    line: { color: C.warm, width: 2 },
  });
  s.addText("Sentinel multi-agent\nprivate score 0.79687", {
    x: 0.5, y: 5.3, w: 4.3, h: 0.9,
    fontSize: 15, color: C.cream, fontFace: F.body, bold: true,
    align: "center",
  });
  s.addText("Top 11% all-time", {
    x: 0.5, y: 6.3, w: 4.3, h: 0.4,
    fontSize: 12, color: C.warmLt, fontFace: F.body, italic: true,
    align: "center",
  });

  // Right: comparison + screenshot
  const rx = 5.2;
  // Comparison table
  const colW = [2.7, 1.4, 1.4, 1.0];
  let xc = rx;
  ["Submission", "Public", "Private", "Rank"].forEach((h, i) => {
    s.addShape("rect", {
      x: xc, y: 2.5, w: colW[i], h: 0.4,
      fill: { color: C.forest }, line: { color: C.forest },
    });
    s.addText(h, {
      x: xc + 0.1, y: 2.5, w: colW[i] - 0.2, h: 0.4,
      fontSize: 11, color: C.cream, fontFace: F.body, bold: true, valign: "middle",
    });
    xc += colW[i];
  });
  const rows = [
    ["DeBERTa-only",          "0.81711", "0.78515", "#3"],
    ["Sentinel multi-agent ★", "0.83053", "0.79687", "#2"],
  ];
  rows.forEach((row, rIdx) => {
    const y = 2.5 + (rIdx + 1) * 0.4;
    const win = row[0].includes("★");
    xc = rx;
    row.forEach((cell, cIdx) => {
      s.addShape("rect", {
        x: xc, y, w: colW[cIdx], h: 0.4,
        fill: { color: win ? "FFE9CB" : C.white },
        line: { color: C.border, width: 1 },
      });
      s.addText(cell, {
        x: xc + 0.1, y, w: colW[cIdx] - 0.2, h: 0.4,
        fontSize: 10, color: win ? C.warm : C.black, fontFace: F.body,
        bold: win, valign: "middle",
      });
      xc += colW[cIdx];
    });
  });

  // +1.17pp callout
  s.addShape("roundRect", {
    x: rx, y: 3.5, w: 7.6, h: 1.3,
    fill: { color: "FFE9CB" }, line: { color: C.warm, width: 2 },
    rectRadius: 0.1,
  });
  s.addText("+1.17 pp", {
    x: rx + 0.2, y: 3.55, w: 7.2, h: 0.55,
    fontSize: 28, color: C.warm, fontFace: F.display, bold: true,
  });
  s.addText("Multi-agent pipeline beats DeBERTa-only on held-out 30% private test set. Independent Kaggle-computed numbers.", {
    x: rx + 0.2, y: 4.1, w: 7.2, h: 0.6,
    fontSize: 11, color: C.black, fontFace: F.body,
  });

  // Kaggle screenshot
  const k = img("kaggle_leaderboard.png");
  if (k) {
    s.addImage({
      path: k, x: rx, y: 4.95, w: 7.6, h: 1.85,
      sizing: { type: "contain", w: 7.6, h: 1.85 },
    });
  } else {
    s.addShape("roundRect", {
      x: rx, y: 4.95, w: 7.6, h: 1.85,
      fill: { color: C.white }, line: { color: C.border, dashType: "dash" },
      rectRadius: 0.08,
    });
    s.addText("[kaggle_leaderboard.png]", {
      x: rx, y: 4.95, w: 7.6, h: 1.85,
      fontSize: 11, color: C.charcoal, fontFace: F.body, italic: true,
      align: "center", valign: "middle",
    });
  }

  footer(s, 10);
}

// ============================================================================
// Slide 11 — Ethics + Limitations
// ============================================================================
{
  const s = pres.addSlide();
  s.background = { color: C.cream };
  eyebrow(s, "10  ·  ETHICS & LIMITATIONS");
  slideTitle(s, "Built for human oversight.", null);

  // Left column: Ethics
  s.addShape("rect", {
    x: 0.5, y: 2.5, w: 6.2, h: 0.5,
    fill: { color: C.forest }, line: { color: C.forest },
  });
  s.addText("Ethical commitments", {
    x: 0.7, y: 2.5, w: 6.0, h: 0.5,
    fontSize: 14, color: C.cream, fontFace: F.body, bold: true, valign: "middle",
  });
  const ethics = [
    { t: "Not a diagnostic tool",   b: "Flags posts for human moderator review; humans take final action." },
    { t: "Bias acknowledged",        b: "All prompts and decisions are committed to the public repo for audit." },
    { t: "Privacy by gating",        b: "86% of posts never reach an external API." },
    { t: "Public anonymized data",   b: "Trained only on the publicly released Dreaddit corpus." },
  ];
  ethics.forEach((e, i) => {
    const y = 3.15 + i * 0.92;
    s.addShape("roundRect", {
      x: 0.5, y, w: 6.2, h: 0.82,
      fill: { color: C.white }, line: { color: C.border, width: 1 },
      rectRadius: 0.05,
    });
    s.addText(e.t, {
      x: 0.7, y: y + 0.08, w: 5.8, h: 0.3,
      fontSize: 12, color: C.warm, fontFace: F.body, bold: true,
    });
    s.addText(e.b, {
      x: 0.7, y: y + 0.36, w: 5.8, h: 0.45,
      fontSize: 10, color: C.black, fontFace: F.body,
    });
  });

  // Right column: Limitations
  s.addShape("rect", {
    x: 7.0, y: 2.5, w: 5.8, h: 0.5,
    fill: { color: C.warm }, line: { color: C.warm },
  });
  s.addText("Limitations · Future work", {
    x: 7.2, y: 2.5, w: 5.6, h: 0.5,
    fontSize: 14, color: C.cream, fontFace: F.body, bold: true, valign: "middle",
  });
  const lims = [
    { t: "DeBERTa-v3 unstable",      b: "Switched to RoBERTa-base for stable training on small data." },
    { t: "Gemini quota limited",     b: "Free tier of 20 calls/day blocked Gemini comparison." },
    { t: "Single-post evaluation",   b: "Future: longitudinal user histories (cf. arXiv:2510.14889)." },
    { t: "Per-community thresholds", b: "Future: auto-tune escalation per subreddit base rate." },
  ];
  lims.forEach((l, i) => {
    const y = 3.15 + i * 0.92;
    s.addShape("roundRect", {
      x: 7.0, y, w: 5.8, h: 0.82,
      fill: { color: C.white }, line: { color: C.border, width: 1 },
      rectRadius: 0.05,
    });
    s.addText(l.t, {
      x: 7.2, y: y + 0.08, w: 5.4, h: 0.3,
      fontSize: 12, color: C.warm, fontFace: F.body, bold: true,
    });
    s.addText(l.b, {
      x: 7.2, y: y + 0.36, w: 5.4, h: 0.45,
      fontSize: 10, color: C.black, fontFace: F.body,
    });
  });

  footer(s, 11);
}

// ============================================================================
// Slide 12 — Conclusion + Thank you (forest bg)
// ============================================================================
{
  const s = pres.addSlide();
  s.background = { color: C.forest };

  // Top label
  s.addText("11  ·  CONCLUSION", {
    x: 0.7, y: 0.6, w: 6.0, h: 0.3,
    fontSize: 11, color: C.warmLt, fontFace: F.body, bold: true, charSpacing: 6,
  });

  // Main thank you
  s.addText("Thank you.", {
    x: 0.7, y: 1.2, w: 12, h: 1.4,
    fontSize: 92, color: C.cream, fontFace: F.display, bold: true,
  });
  s.addText("Three rubric requirements + one novel contribution.", {
    x: 0.7, y: 2.6, w: 12, h: 0.5,
    fontSize: 18, color: C.warmLt, fontFace: F.body, italic: true,
  });

  // Two-column summary
  // Left: rubric satisfied
  s.addShape("rect", {
    x: 0.7, y: 3.4, w: 5.7, h: 0.4,
    fill: { color: C.warmLt }, line: { color: C.warmLt },
  });
  s.addText("✓  Rubric satisfied", {
    x: 0.85, y: 3.4, w: 5.5, h: 0.4,
    fontSize: 13, color: C.forestDk, fontFace: F.body, bold: true, valign: "middle",
  });
  const reqs = [
    "Beat baselines · RoBERTa +33pp over majority",
    "PyTorch DL method · RoBERTa fine-tune",
    "LLM vs DL comparison + McNemar test",
    "Ablation across 7 configurations",
    "Ethical considerations + audit trail",
  ];
  reqs.forEach((r, i) => {
    s.addText("•  " + r, {
      x: 0.9, y: 3.95 + i * 0.4, w: 5.5, h: 0.35,
      fontSize: 12, color: C.cream, fontFace: F.body,
    });
  });

  // Right: novel contribution
  s.addShape("rect", {
    x: 6.9, y: 3.4, w: 5.9, h: 0.4,
    fill: { color: C.warm }, line: { color: C.warm },
  });
  s.addText("★  Novel contribution", {
    x: 7.05, y: 3.4, w: 5.7, h: 0.4,
    fontSize: 13, color: C.cream, fontFace: F.body, bold: true, valign: "middle",
  });
  s.addText("Confidence-gated multi-agent routing", {
    x: 7.05, y: 3.95, w: 5.7, h: 0.4,
    fontSize: 14, color: C.cream, fontFace: F.body, bold: true,
  });
  const novel = [
    "$0.73 / 1k posts · 14× cheaper than naive ensemble",
    "+1.17 pp over DeBERTa-only on Kaggle test set",
    "Tied #2 of 19 teams — top 11% all-time",
    "55+ commits · 7 reproducible notebooks",
    "MCP server + 2 Streamlit demos open-sourced",
  ];
  novel.forEach((n, i) => {
    const isMetric = n.startsWith("$") || n.includes("+1.17") || n.includes("#2");
    s.addText("•  " + n, {
      x: 7.05, y: 4.45 + i * 0.4, w: 5.7, h: 0.35,
      fontSize: 12, color: isMetric ? C.warmLt : C.cream,
      fontFace: F.body, bold: isMetric,
    });
  });

  // Bottom strip
  s.addShape("line", {
    x: 0.7, y: 6.6, w: 12, h: 0,
    line: { color: C.warmLt, width: 1 },
  });
  s.addText("github.com/Harshxth/Sentinel-AI", {
    x: 0.7, y: 6.75, w: 8, h: 0.3,
    fontSize: 11, color: C.warmLt, fontFace: F.body, italic: true,
  });
  s.addText("Questions?", {
    x: 9.0, y: 6.75, w: 4, h: 0.3,
    fontSize: 14, color: C.cream, fontFace: F.body, bold: true, align: "right",
  });
}

// ----------------------------------------------------------------------------
// Save
// ----------------------------------------------------------------------------
const outPath = path.resolve(__dirname, "Sentinel_AI_Slides_final.pptx");
pres.writeFile({ fileName: outPath }).then(name => {
  console.log("Wrote " + name);
}).catch(err => {
  console.error("Error:", err);
  process.exit(1);
});
