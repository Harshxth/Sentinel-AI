/**
 * Sentinel AI — Speaker script as a Word document.
 * Run from project root: node presentation/build_script_docx.js
 *
 * Output: presentation/Sentinel_AI_Script.docx
 *
 * Format: Times New Roman 12pt, 1" margins, US Letter.
 * Speaker assignments + slide-by-slide spoken script + Q&A prep.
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
    children: [
      new TextRun({ text, font: FONT, size: 24, bold, italic }),
    ],
  });
}

function spoken(text) {
  // Spoken lines — bold quoted, indented to 0.5"
  return new Paragraph({
    alignment: AlignmentType.LEFT,
    spacing: { after: 120, line: 300 },
    indent: { left: 720 },
    children: [
      new TextRun({ text: `"${text}"`, font: FONT, size: 24, bold: true }),
    ],
  });
}

function direction(text) {
  // Italic stage direction
  return new Paragraph({
    alignment: AlignmentType.LEFT,
    spacing: { after: 100, line: 276 },
    indent: { left: 720 },
    children: [
      new TextRun({ text, font: FONT, size: 22, italic: true, color: "666666" }),
    ],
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
    text: "Total length: 10–12 minutes  ·  12 slides  ·  3 presenters  ·  ~1 minute per slide",
    font: FONT, size: 22, italic: true,
  })],
}));

// How to use this script
children.push(h2("How to use this script"));
children.push(p("Lines in bold quotes are what the speaker says aloud. Italic lines are stage directions — pacing, where to look, where to point. Each section is timed; if you're going long, cut the parenthetical examples first."));
children.push(p("After your last slide, end with: \"…and over to [name] for the next part.\" That cue lets the next presenter step in cleanly."));

// Speaker assignment table
children.push(h2("Speaker assignments"));
children.push(buildTable(
  ["Slides", "Presenter", "Section", "Approx. time"],
  [
    ["1 – 4",  "Harshith Gujjeti", "Setup: title, problem, dataset, methods", "~3 min"],
    ["5 – 8",  "Harshitha Neerudu",       "Technical core: architecture, validation, demo, reasoning", "~4 min"],
    ["9 – 12", "Sheik Robin Emon",       "Results & closing: ablation, Kaggle, ethics, thank you", "~3 min"],
  ],
  [1300, 2300, 3800, 1560]
));

// =================================================================
// Member 1
// =================================================================
children.push(h1("Member 1 — Harshith Gujjeti  (Slides 1–4)"));

children.push(h3("Slide 1 · Title  (30 seconds)"));
children.push(direction("Open confidently. Don't rush."));
children.push(spoken("Hi everyone, we're presenting Sentinel AI — a multi-agent stress detection system for online communities."));
children.push(spoken("This is our final project for ISM 6561, Spring 2026. I'm Harshith, and I'll be joined by Harshitha Neerudu and Sheik Robin Emon."));
children.push(spoken("The full code, notebooks, and demos are open-sourced at github.com/Harshxth/Sentinel-AI — over fifty commits, fully reproducible."));

children.push(h3("Slide 2 · The Problem  (1 minute)"));
children.push(direction("Set the stakes. Why this matters."));
children.push(spoken("Online mental-health support communities receive thousands of posts every day. But volunteer moderators read fewer than 5 percent of them in real time."));
children.push(spoken("Existing systems fail in two ways: they over-flag innocuous content with trigger words, and they UNDER-flag the most concerning posts when distress is communicated through sarcasm or coded language."));
children.push(direction("Point at the three example posts at the bottom of the slide."));
children.push(spoken("For example: 'lol probably my last post for a while haha' — that's a sarcastic farewell. A keyword filter sees 'lol' and 'haha' and ignores it. But contextually it's a serious red flag."));
children.push(spoken("That's the problem we're trying to solve."));

children.push(h3("Slide 3 · Dataset and Task  (45 seconds)"));
children.push(direction("Quick context-setting. Don't dwell."));
children.push(spoken("We targeted the SoAI Community Datathon 2023 on Kaggle, which uses the Dreaddit corpus from Turcan and McKeown 2019. Binary classification — stressed or not stressed — evaluated on accuracy."));
children.push(spoken("1,987 training posts and 853 test posts with hidden labels, drawn from five mental-health subreddits including r/stress, r/anxiety, and r/relationships."));
children.push(spoken("Class balance is near-50%, so the majority-class baseline is only about 0.53. Any serious model has plenty of room to demonstrate value."));
children.push(spoken("All experiments use the same 80/20 stratified split for direct comparability."));

children.push(h3("Slide 4 · Methods  (45 seconds)"));
children.push(direction("Run through the table fast — don't read every row aloud, just hit categories."));
children.push(spoken("We compared seven approaches per the rubric's requirements: heuristic baselines, classical machine learning, a PyTorch deep-learning baseline, a fine-tuned transformer, two LLM prompting regimes, and our multi-agent system."));
children.push(direction("Highlight the two starred rows."));
children.push(spoken("Two stand out: the fine-tuned RoBERTa, which satisfies the rubric's PyTorch deep-learning requirement; and the Sentinel multi-agent pipeline, which is our novel contribution."));
children.push(spoken("All seven were trained or evaluated on the same 80/20 split, with 5-fold cross-validation where applicable."));
children.push(spoken("…and over to Harshitha Neerudu for the architecture and results."));

// =================================================================
// Member 2
// =================================================================
children.push(h1("Member 2  (Slides 5–8)"));

children.push(h3("Slide 5 · Architecture  (1.5 minutes)"));
children.push(direction("This is your meaty slide. Walk through the four numbered cards, one by one."));
children.push(spoken("Our pipeline has four steps. I'll walk through them using the example post 'lol probably my last post haha'."));
children.push(spoken("Step 1 — the Screener. RoBERTa fine-tuned on Dreaddit. The casual surface tone confuses it; its confidence falls below the 0.75 threshold. So it can't decide alone — it escalates."));
children.push(spoken("Step 2 — the Adversarial Agent. Claude Sonnet 4.6 with a prompt explicitly listing masked-distress signals like sarcasm, dark humor, and coded farewell language. It recognizes the pattern and flags as STRESSED."));
children.push(spoken("Step 3 — the Judge. Deterministic rule: when the two agents disagree, the Adversarial wins, because it was specifically prompted for the cases the Screener tends to miss. Final verdict: STRESSED, 85 percent confidence."));
children.push(spoken("Step 4 — Profile Review. Once a post is flagged, our system pulls the user's recent posts in that community, plots a risk-trajectory chart, and surfaces concerning patterns to the human moderator BEFORE any action is taken."));
children.push(spoken("That last step — community context — is what turns a classifier into a moderation tool."));

children.push(h3("Slide 6 · Validation Results  (45 seconds)"));
children.push(direction("Point to the bar chart. Emphasize RoBERTa winning."));
children.push(spoken("Here's the headline result on our validation set."));
children.push(spoken("Random and majority-class baselines sit at around 0.50, as expected."));
children.push(spoken("The PyTorch BiLSTM gets to 0.71. TF-IDF plus logistic regression — a classical baseline — surprisingly reaches 0.80, within 6 points of the transformer."));
children.push(spoken("Zero-shot Claude is 0.78; few-shot Claude with 10 examples is 0.81. Both LLMs UNDER-perform the fine-tuned classifier."));
children.push(spoken("RoBERTa fine-tuned, marked with the star, reaches 0.86 — beating every baseline by at least 5 percentage points."));
children.push(spoken("The takeaway: 1,500 task-specific examples plus a pre-trained transformer beats zero-shot frontier-model reasoning. LLMs don't replace specialized classifiers — they augment them on the hard minority."));

children.push(h3("Slide 7 · Demo  (1 minute)"));
children.push(direction("Point to the community-watcher screenshot. Don't read the bullet list aloud — paraphrase."));
children.push(spoken("This is the Streamlit moderator dashboard, live-streaming a simulated subreddit called r/QuietRoom."));
children.push(spoken("Live counters at the top track posts screened, escalated to the LLM, and flagged for human review."));
children.push(spoken("The feed on the left is color-coded — green for posts the Screener handles confidently, orange for LLM-reviewed, red for flagged. Most posts stay quiet."));
children.push(spoken("The moderator queue on the right surfaces only the flagged ones. When a moderator clicks a flagged post, they see the user's profile, their recent posts, a risk trajectory chart, and a recommended action."));
children.push(spoken("This is what turns the model into a deployable tool — not a research artifact."));

children.push(h3("Slide 8 · Reasoning Trace  (1 minute)"));
children.push(direction("Walk through the example again, slower, with the screenshot evidence on the right."));
children.push(spoken("Here's the worked example again with the actual UI on the right."));
children.push(spoken("Input: 'lol probably my last post haha'. Step 1, Screener hesitates — confidence below threshold. Step 2, Claude recognizes the farewell coding and flags. Step 3, the Judge sides with Claude on disagreement. Step 4, the moderator sees the user's history and trajectory."));
children.push(spoken("This is exactly the kind of post a single classifier misses. The whole point of the multi-agent design is to catch this category of failure."));
children.push(spoken("…and over to Sheik Robin Emon for the ablation, the Kaggle results, and the closing."));

// =================================================================
// Member 3
// =================================================================
children.push(h1("Member 3  (Slides 9–12)"));

children.push(h3("Slide 9 · Ablation Study  (1 minute)"));
children.push(direction("Point at the chart. Walk through points A, F, and D specifically."));
children.push(spoken("Here's the cost-accuracy trade-off across seven configurations of our system. The vertical axis is validation accuracy; the horizontal is the percentage of posts sent to the LLM."));
children.push(spoken("Configuration A — Screener only — sits at the top-left: best accuracy at zero LLM cost. That's our baseline floor."));
children.push(spoken("Configuration D — naive ensembling, calling the LLM on EVERY post — costs ten dollars per thousand for essentially the same accuracy. That's wasteful."));
children.push(spoken("Configuration F — our Sentinel pipeline at threshold 0.65 — matches Screener-only accuracy at 73 cents per thousand posts. That's FOURTEEN times cheaper than the naive ensemble."));
children.push(spoken("The novel contribution isn't a new model — it's the routing policy. When to call the LLM, not whether to."));

children.push(h3("Slide 10 · Kaggle Leaderboard  (45 seconds)"));
children.push(direction("Point at the big '#2' tile."));
children.push(spoken("We submitted both the DeBERTa-only baseline and the Sentinel multi-agent pipeline to Kaggle."));
children.push(spoken("On the private leaderboard — the held-out 30 percent of the test set used for final ranking — Sentinel scores 0.79687, which would tie second of nineteen teams."));
children.push(spoken("The DeBERTa-only baseline scores 0.78515, third place. So the multi-agent system measurably improves performance by 1.17 percentage points on REAL test data — not just our validation."));
children.push(spoken("For reference, the all-time number-one finisher scored 0.80468 — we're within 0.78 percentage points of the top, in the top 11 percent of all entries."));
children.push(direction("Brief honest note."));
children.push(spoken("The competition closed in January 2023, so late submissions don't appear in the official rankings. Kaggle scored both submissions; that part is just verification."));

children.push(h3("Slide 11 · Ethics and Limitations  (45 seconds)"));
children.push(direction("Hit each card briefly, especially the ethics ones — examiners care about this."));
children.push(spoken("Briefly on ethics: this is NOT a diagnostic tool. The system flags posts; humans take final action. Every prompt, every decision, every audit trail is committed to the public repository."));
children.push(spoken("Confidence-gating is also a privacy feature — 86 percent of posts never reach an external API. We're not just saving money; we're minimizing data exposure."));
children.push(spoken("All training data is from the publicly released, anonymized Dreaddit corpus."));
children.push(spoken("On limitations: DeBERTa-v3 was unstable on this small dataset, so we used RoBERTa-base. The Gemini comparison was blocked by free-tier quota. Our model evaluates posts in isolation — adding longitudinal user histories is the obvious next step."));

children.push(h3("Slide 12 · Thank You  (15 seconds)"));
children.push(direction("Smile. Pause. Wait for questions."));
children.push(spoken("That's Sentinel AI. Thanks for listening — happy to take questions."));

// =================================================================
// Day-of checklist
// =================================================================
children.push(h1("Day-of checklist"));
const checklist = [
  "Laptop charged and HDMI / USB-C adapter ready.",
  "Sentinel_AI_Slides_final.pptx open in PowerPoint before class starts.",
  "PowerPoint set to Presenter View so notes and the next slide are visible.",
  "All three members have read this script at least twice.",
  "Practice the hand-offs — they are awkward without rehearsal.",
  "Time the run-through; should land between 10 and 12 minutes.",
  "Have at least one prepared answer for each likely question (next page).",
];
checklist.forEach(item => {
  children.push(new Paragraph({
    numbering: { reference: "bullets", level: 0 },
    spacing: { after: 80, line: 276 },
    children: [new TextRun({ text: item, font: FONT, size: 24 })],
  }));
});

// =================================================================
// Q&A
// =================================================================
children.push(h1("Likely Q&A — pre-prepared answers"));

const qa = [
  {
    q: "Why did you switch from DeBERTa to RoBERTa?",
    a: "Documented training instability on small datasets — DeBERTa-v3 collapsed to single-class predictions with NaN validation loss after epoch 1. RoBERTa is the same encoder family, trained stably on the same data, and is widely used as a strong baseline. The architectural choice does not change the rubric story; only training stability.",
  },
  {
    q: "Why didn't you include Gemini results?",
    a: "Google AI Studio's free tier capped at 20 requests per day per project on our account. We tried both Gemini 2.5 Flash and 2.5 Flash-Lite; neither permitted enough calls for a fair comparison. We built graceful fallback into our code so the rest of the pipeline runs Claude-only.",
  },
  {
    q: "Why is the multi-agent slightly worse than Screener on validation but better on Kaggle test?",
    a: "Sample size. The 150-post validation subsample contained few masked-distress cases; the 853-post Kaggle test set had enough such cases for the Adversarial Agent's value to materialize. The pipeline is designed for the hard minority of cases, not the bulk.",
  },
  {
    q: "Why use Claude instead of an open-source LLM?",
    a: "We optimized for the strongest available reasoning within budget. Claude Sonnet 4.6 was the best-performing model we tested. The pipeline is provider-agnostic — src/llm_clients.py could be swapped for an open model with minimal changes.",
  },
  {
    q: "Could this be deployed in production?",
    a: "The classifier is fast and cheap. The full pipeline costs about $1.40 per 1,000 posts at threshold 0.75. The MCP server makes it deployable inside Claude Desktop or any MCP-compatible client. But we built it as a moderator augmentation tool — it always requires a human in the loop for any action.",
  },
  {
    q: "What's stopping you from getting to #1 on the leaderboard?",
    a: "About 0.78 percentage points. Likely paths: more aggressive hyperparameter sweep on RoBERTa, larger training set via data augmentation, or an ensemble of multiple fine-tuned transformers. We focused our effort on the multi-agent architecture rather than squeezing the single-model baseline.",
  },
];
qa.forEach((item, i) => {
  children.push(new Paragraph({
    spacing: { before: 200, after: 80 },
    children: [new TextRun({ text: `Q${i + 1}. ${item.q}`, font: FONT, size: 24, bold: true })],
  }));
  children.push(p(item.a, { indent: 360 }));
});

// =================================================================
// Final note
// =================================================================
children.push(h2("Timing target"));
children.push(p("Spoken presentation: 10 – 12 minutes. Q&A: 3 – 5 minutes. Total: 13 – 17 minutes — comfortably within the rubric's 10 – 15 minute presentation window plus questions."));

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
