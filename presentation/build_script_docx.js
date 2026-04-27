/**
 * Sentinel AI — Speaker script as a Word document.
 * Run from project root: node presentation/build_script_docx.js
 *
 * Output: presentation/Sentinel_AI_Script.docx
 *
 * Format: Times New Roman 12pt, 1" margins, US Letter.
 * Punchy, to-the-point spoken lines.
 */
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun,
  Table, TableRow, TableCell, AlignmentType, HeadingLevel,
  BorderStyle, WidthType, ShadingType, LevelFormat,
  PageNumber, Footer,
} = require("docx");

const FONT = "Times New Roman";

function p(text, opts = {}) {
  const { bold = false, italic = false, alignment = AlignmentType.LEFT, indent = 0, after = 120 } = opts;
  return new Paragraph({
    alignment,
    spacing: { after, line: 276 },
    indent: indent ? { left: indent } : undefined,
    children: [new TextRun({ text, font: FONT, size: 24, bold, italic })],
  });
}

function spoken(text) {
  return new Paragraph({
    alignment: AlignmentType.LEFT,
    spacing: { after: 100, line: 300 },
    indent: { left: 720 },
    children: [new TextRun({ text: `"${text}"`, font: FONT, size: 24, bold: true })],
  });
}

function direction(text) {
  return new Paragraph({
    alignment: AlignmentType.LEFT,
    spacing: { after: 80, line: 276 },
    indent: { left: 720 },
    children: [new TextRun({ text, font: FONT, size: 22, italic: true, color: "666666" })],
  });
}

function h1(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_1,
    spacing: { before: 320, after: 160 },
    children: [new TextRun({ text, font: FONT, size: 32, bold: true })],
  });
}

function h2(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_2,
    spacing: { before: 240, after: 100 },
    children: [new TextRun({ text, font: FONT, size: 28, bold: true })],
  });
}

function h3(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_3,
    spacing: { before: 180, after: 80 },
    children: [new TextRun({ text, font: FONT, size: 26, bold: true, italic: true })],
  });
}

const cellBorder = { style: BorderStyle.SINGLE, size: 4, color: "888888" };
const cellBorders = { top: cellBorder, bottom: cellBorder, left: cellBorder, right: cellBorder };

function tableCell(text, opts = {}) {
  const { width = 1872, header = false, bold = false } = opts;
  return new TableCell({
    borders: cellBorders,
    width: { size: width, type: WidthType.DXA },
    shading: header ? { fill: "D5E8F0", type: ShadingType.CLEAR } : undefined,
    margins: { top: 80, bottom: 80, left: 120, right: 120 },
    children: [new Paragraph({
      spacing: { after: 0, line: 240 },
      children: [new TextRun({ text, font: FONT, size: 22, bold: bold || header })],
    })],
  });
}

function buildTable(headers, rows, widths) {
  const total = widths.reduce((a, b) => a + b, 0);
  return new Table({
    width: { size: total, type: WidthType.DXA },
    columnWidths: widths,
    rows: [
      new TableRow({
        tableHeader: true,
        children: headers.map((h, i) => tableCell(h, { width: widths[i], header: true })),
      }),
      ...rows.map(row => new TableRow({
        children: row.map((cell, i) => tableCell(cell, { width: widths[i] })),
      })),
    ],
  });
}

// ---------------------------------------------------------------------------
// Build content
// ---------------------------------------------------------------------------

const children = [];

// Title block
children.push(new Paragraph({
  alignment: AlignmentType.CENTER,
  spacing: { after: 80 },
  children: [new TextRun({
    text: "Sentinel AI — Presentation Script",
    font: FONT, size: 36, bold: true,
  })],
}));
children.push(new Paragraph({
  alignment: AlignmentType.CENTER,
  spacing: { after: 80 },
  children: [new TextRun({
    text: "ISM 6561 — Deep Learning, Spring 2026",
    font: FONT, size: 24, italic: true,
  })],
}));
children.push(new Paragraph({
  alignment: AlignmentType.CENTER,
  spacing: { after: 240 },
  children: [new TextRun({
    text: "10–12 minutes  ·  12 slides  ·  3 presenters",
    font: FONT, size: 22, italic: true,
  })],
}));

// How to use
children.push(h2("How to use this script"));
children.push(p("Bold quoted lines = what you say. Italic = stage directions. Hand off with: \"…over to [name].\""));

// Speaker assignment table
children.push(h2("Speaker assignments"));
children.push(buildTable(
  ["Slides", "Presenter", "Section", "Time"],
  [
    ["1 – 4",  "Robin",     "Setup: title, problem, dataset, methods",                    "~3 min"],
    ["5 – 8",  "Harshith",  "Technical core: architecture, validation, demo, reasoning",  "~4 min"],
    ["9 – 12", "Harshitha", "Results & closing: ablation, Kaggle, ethics, thank you",     "~3 min"],
  ],
  [1300, 2300, 3800, 1560]
));

// =================================================================
// Robin — Slides 1-4
// =================================================================
children.push(h1("Robin  (Slides 1–4)"));

children.push(h3("Slide 1 · Title  (30 sec)"));
direction("Open clearly.");
children.push(spoken("Hi everyone. We're presenting Sentinel AI — a multi-agent stress detection system."));
children.push(spoken("I'm Robin. With me are Harshith and Harshitha."));
children.push(spoken("Code's open at github.com/Harshxth/Sentinel-AI."));

children.push(h3("Slide 2 · The Problem  (1 min)"));
children.push(direction("Set the stakes."));
children.push(spoken("Mental health communities get thousands of posts daily. Moderators read fewer than 5 percent."));
children.push(spoken("Keyword filters miss the worst posts — sarcasm, dark humor, coded farewells."));
children.push(direction("Point at the example posts."));
children.push(spoken("Take 'lol probably my last post haha.' A filter sees 'lol' and ignores it. Contextually, it's a red flag."));
children.push(spoken("That's what we're solving."));

children.push(h3("Slide 3 · Dataset  (45 sec)"));
children.push(spoken("We used the SoAI 2023 Kaggle competition — the Dreaddit corpus."));
children.push(spoken("1,987 train posts, 853 test posts, five mental-health subreddits. Binary stress classification, accuracy metric."));
children.push(spoken("Class balance is near 50/50, so majority-class baseline is 0.53. Plenty of room to improve."));

children.push(h3("Slide 4 · Methods  (45 sec)"));
children.push(direction("Hit the table fast."));
children.push(spoken("We compared seven approaches: heuristic baselines, classical ML, a PyTorch BiLSTM, a fine-tuned transformer, two LLM regimes, and our multi-agent system."));
children.push(direction("Point at the starred rows."));
children.push(spoken("Two stand out: RoBERTa fine-tuned satisfies the PyTorch deep-learning requirement. The Sentinel pipeline is our novel contribution."));
children.push(spoken("Same 80/20 split across all of them, seed 42."));
children.push(spoken("Over to Harshith."));

// =================================================================
// Harshith — Slides 5-8
// =================================================================
children.push(h1("Harshith  (Slides 5–8)"));

children.push(h3("Slide 5 · Architecture  (1.5 min)"));
children.push(direction("Walk through the four numbered cards."));
children.push(spoken("Four steps. I'll use the post 'lol probably my last post haha.'"));
children.push(spoken("Step 1 — Screener. RoBERTa fine-tuned. Confidence falls below 0.75 threshold. It can't decide alone, so it escalates."));
children.push(spoken("Step 2 — Adversarial Agent. Claude Sonnet 4.6 with a masked-distress prompt. Recognizes the sarcastic farewell and flags STRESSED."));
children.push(spoken("Step 3 — Judge. On disagreement, Adversarial wins. Final verdict: STRESSED, 85 percent."));
children.push(spoken("Step 4 — Profile Review. System pulls the user's recent posts, plots a risk trajectory, surfaces it to the moderator before any action."));
children.push(spoken("That fourth step is what turns a classifier into a moderation tool."));

children.push(h3("Slide 6 · Validation Results  (45 sec)"));
children.push(direction("Point at the bar chart."));
children.push(spoken("Random and majority sit at 0.50. BiLSTM hits 0.71. TF-IDF plus logistic regression — 0.80."));
children.push(spoken("Claude zero-shot is 0.78. Few-shot is 0.81. Both LLMs UNDER-perform the fine-tuned classifier."));
children.push(spoken("RoBERTa fine-tuned reaches 0.86 — beats every baseline by 5+ points."));
children.push(spoken("Takeaway: 1,500 task examples plus a pre-trained transformer beats zero-shot frontier reasoning. LLMs augment, not replace."));

children.push(h3("Slide 7 · Demo  (1 min)"));
children.push(direction("Point at the dashboard screenshot."));
children.push(spoken("This is the Streamlit moderator dashboard, streaming a simulated subreddit r/QuietRoom."));
children.push(spoken("Top: live counters — screened, escalated, flagged."));
children.push(spoken("Left: feed color-coded green for OK, orange for LLM-reviewed, red for flagged."));
children.push(spoken("Right: moderator queue. Click any flagged post — full user profile, post history, risk trajectory, recommended action."));
children.push(spoken("Turns the model into a deployable tool."));

children.push(h3("Slide 8 · Reasoning Trace  (1 min)"));
children.push(direction("Walk through the example again with the screenshot evidence."));
children.push(spoken("Same example, with the actual UI showing the trace."));
children.push(spoken("Screener hesitates. Claude flags. Judge sides with Claude. Moderator gets full context."));
children.push(spoken("This is exactly the kind of post a single classifier misses."));
children.push(spoken("Over to Harshitha."));

// =================================================================
// Harshitha — Slides 9-12
// =================================================================
children.push(h1("Harshitha  (Slides 9–12)"));

children.push(h3("Slide 9 · Ablation  (1 min)"));
children.push(direction("Point at the chart."));
children.push(spoken("Cost-accuracy trade-off across seven configurations."));
children.push(spoken("Configuration A — Screener only — top-left corner. Zero LLM cost."));
children.push(spoken("Configuration D — naive ensemble, LLM on every post — costs $10 per thousand for the same accuracy. Wasteful."));
children.push(spoken("Configuration F — our pipeline at threshold 0.65 — matches Screener accuracy at 73 cents per thousand. Fourteen times cheaper than naive."));
children.push(spoken("The novel contribution is the routing policy. When to call the LLM, not whether to."));

children.push(h3("Slide 10 · Kaggle Leaderboard  (45 sec)"));
children.push(direction("Point at the big '#2' tile."));
children.push(spoken("We submitted both the DeBERTa-only baseline and the multi-agent pipeline."));
children.push(spoken("Sentinel scores 0.79687 on the private leaderboard — would tie #2 of 19 teams."));
children.push(spoken("DeBERTa-only scores 0.78515. Multi-agent beats it by +1.17 percentage points on real test data."));
children.push(spoken("All-time #1 finisher is 0.80468. We're within 0.78 points — top 11 percent."));
children.push(spoken("Note: late submission, so it's not in official rankings. Kaggle just scored it for us."));

children.push(h3("Slide 11 · Ethics & Limitations  (45 sec)"));
children.push(spoken("Ethics: not diagnostic. System flags, humans act. All prompts and decisions in the public repo."));
children.push(spoken("Confidence-gating is privacy too — 86 percent of posts never leave our infrastructure."));
children.push(spoken("All training data is public and anonymized."));
children.push(spoken("Limitations: DeBERTa-v3 was unstable, so we used RoBERTa. Gemini was quota-limited. Single-post evaluation — longitudinal histories are next."));

children.push(h3("Slide 12 · Thank You  (15 sec)"));
children.push(direction("Smile. Wait."));
children.push(spoken("That's Sentinel AI. Thanks — happy to take questions."));

// =================================================================
// Day-of checklist
// =================================================================
children.push(h1("Day-of checklist"));
[
  "Laptop charged · HDMI / USB-C adapter ready.",
  "Slides open in Presenter View before class.",
  "All 3 members read this script twice.",
  "Practice the hand-offs.",
  "Time the run-through — target 10–12 minutes.",
].forEach(item => {
  children.push(new Paragraph({
    numbering: { reference: "bullets", level: 0 },
    spacing: { after: 80, line: 276 },
    children: [new TextRun({ text: item, font: FONT, size: 24 })],
  }));
});

// =================================================================
// Q&A
// =================================================================
children.push(h1("Likely Q&A"));

const qa = [
  ["Why DeBERTa → RoBERTa?",
   "DeBERTa-v3 collapsed on small data with NaN val loss. RoBERTa is the same family, trained stably."],
  ["Why no Gemini results?",
   "Free tier capped at 20 calls/day. Built graceful fallback. Pipeline runs Claude-only."],
  ["Why pipeline beats Screener on Kaggle but not on val subset?",
   "Sample size. The 150-post subset had few masked-distress cases. The 853-post test set had enough for the LLM to add value."],
  ["Why Claude over open-source?",
   "Best reasoning we tested. Pipeline is provider-agnostic — src/llm_clients.py can be swapped."],
  ["Production-ready?",
   "Classifier is fast. Pipeline is $1.40/1k posts at threshold 0.75. MCP server makes it deployable. Always with a human in the loop."],
  ["What's stopping #1 on the leaderboard?",
   "0.78 percentage points. Hyperparameter sweep, data augmentation, or transformer ensemble would close it."],
];
qa.forEach(([q, a]) => {
  children.push(new Paragraph({
    spacing: { before: 180, after: 60 },
    children: [new TextRun({ text: `Q · ${q}`, font: FONT, size: 24, bold: true })],
  }));
  children.push(new Paragraph({
    spacing: { after: 100, line: 276 },
    indent: { left: 360 },
    children: [new TextRun({ text: a, font: FONT, size: 24 })],
  }));
});

// ---------------------------------------------------------------------------
// Document
// ---------------------------------------------------------------------------

const doc = new Document({
  styles: {
    default: { document: { run: { font: FONT, size: 24 } } },
    paragraphStyles: [
      {
        id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal",
        quickFormat: true,
        run: { size: 32, bold: true, font: FONT },
        paragraph: { spacing: { before: 320, after: 160 }, outlineLevel: 0 },
      },
      {
        id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal",
        quickFormat: true,
        run: { size: 28, bold: true, font: FONT },
        paragraph: { spacing: { before: 240, after: 100 }, outlineLevel: 1 },
      },
      {
        id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal",
        quickFormat: true,
        run: { size: 26, bold: true, italic: true, font: FONT },
        paragraph: { spacing: { before: 180, after: 80 }, outlineLevel: 2 },
      },
    ],
  },
  numbering: {
    config: [{
      reference: "bullets",
      levels: [{
        level: 0, format: LevelFormat.BULLET, text: "•",
        alignment: AlignmentType.LEFT,
        style: { paragraph: { indent: { left: 720, hanging: 360 } } },
      }],
    }],
  },
  sections: [{
    properties: {
      page: {
        size: { width: 12240, height: 15840 },
        margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 },
      },
    },
    footers: {
      default: new Footer({
        children: [new Paragraph({
          alignment: AlignmentType.CENTER,
          children: [
            new TextRun({ text: "Sentinel AI · Speaker script · Page ", font: FONT, size: 20 }),
            new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 20 }),
            new TextRun({ text: " of ", font: FONT, size: 20 }),
            new TextRun({ children: [PageNumber.TOTAL_PAGES], font: FONT, size: 20 }),
          ],
        })],
      }),
    },
    children,
  }],
});

const outPath = path.resolve(__dirname, "Sentinel_AI_Script.docx");
Packer.toBuffer(doc).then(buf => {
  fs.writeFileSync(outPath, buf);
  console.log(`Wrote ${outPath} (${buf.length.toLocaleString()} bytes)`);
}).catch(err => {
  console.error("Error:", err);
  process.exit(1);
});
