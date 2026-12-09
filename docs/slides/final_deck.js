// Final defence deck, Team 5 (The Paradox of Authorial Identity).
// Same visual system as the Week 8 and Update 2 decks (docs/slides/style.js).
// Build:  node docs/slides/final_deck.js docs/final_defense.pptx
const pptxgen = require("pptxgenjs");
const { COL, FONT, header, footer, card, stat, bullets, table } = require("./style.js");

const REPO = require("path").resolve(__dirname, "../..");
const FIG = (p) => `${REPO}/figures/${p}`;
const OUT = process.argv[2] || "final_defense.pptx";

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";                 // 13.33" x 7.5"
pres.title = "The Paradox of Authorial Identity: Final Defence";
pres.author = "Team 5";

const TEAM = "Preethi Gajawada  •  Tanmayee Durga Bulusu  •  Madhu Babu Cherukuri  •  Teja Papadasu";
const FOOT = "Team 5  •  The Paradox of Authorial Identity  •  Ship of Theseus corpus (Tripto et al., ACL 2024)";
let n = 0;

const content = (title, subtitle) => {
  const s = pres.addSlide();
  s.background = { color: COL.white };
  header(s, ++n, title, subtitle);
  footer(s, FOOT);
  return s;
};
const ALT = require("./alt_text.js");
const img = (s, path, x, y, w, aspect) =>
  s.addImage({ path, x, y, w, h: w / aspect, altText: ALT[require("path").basename(path)] || "Figure" });
const banner = (s, text, y = 6.18, h = 0.62, color = COL.tint, ink = COL.navy) => {
  s.addShape("roundRect", { x: 0.56, y, w: 12.21, h, rectRadius: 0.06, fill: { color }, line: { color, width: 0 } });
  s.addText(text, { x: 0.82, y, w: 11.7, h, fontFace: FONT, fontSize: 14.5, bold: true, color: ink,
    margin: 0, valign: "middle", isTextBox: true });
};
const note = (s, t) => s.addNotes(t);

// ── 1. Title ─────────────────────────────────────────────────────
{
  const s = pres.addSlide(); n++;
  s.background = { color: COL.navy };
  s.addText("FINAL DEFENCE  ·  COMPUTATIONAL FORENSICS  ·  WEEKS 1–14",
    { x: 0.8, y: 0.72, w: 8.4, h: 0.3, fontFace: FONT, fontSize: 11.5, bold: true, color: COL.gold, margin: 0, isTextBox: true });
  s.addText("The Paradox of\nAuthorial Identity", { x: 0.78, y: 1.18, w: 7.6, h: 1.9, fontFace: FONT,
    fontSize: 42, bold: true, color: COL.white, margin: 0, valign: "top", isTextBox: true });
  s.addText("Three LLM paraphrases keep what a text says and replace who wrote it. We measure which planks go first — and show the author is not erased but overwritten.",
    { x: 0.82, y: 3.28, w: 7.2, h: 1.2, fontFace: FONT, fontSize: 15.5, color: COL.rule, margin: 0, valign: "top", isTextBox: true });

  const tiles = [
    ["86%", "of the meaning survives\nthree ChatGPT rounds", COL.green],
    ["78%", "of the authorship signal\nis gone after ONE round", COL.red],
    ["57%", "accuracy naming the\nparaphraser from style", COL.gold],
  ];
  tiles.forEach(([v, c, col], i) => {
    const x = 8.62, y = 1.26 + i * 1.62;
    s.addShape("roundRect", { x, y, w: 3.95, h: 1.42, rectRadius: 0.1, fill: { color: "1B3254" }, line: { color: col, width: 1 } });
    s.addText(v, { x: x + 0.26, y: y + 0.16, w: 1.5, h: 0.62, fontFace: FONT, fontSize: 28, bold: true, color: col, margin: 0, valign: "middle", isTextBox: true });
    s.addText(c, { x: x + 1.78, y: y + 0.18, w: 2.0, h: 1.08, fontFace: FONT, fontSize: 10.5, color: COL.white, margin: 0, valign: "middle", isTextBox: true });
  });

  const rqs = [["RQ1", "Which planks go first?"], ["RQ2", "When is identity lost?"], ["RQ3", "Who did the replacing?"]];
  rqs.forEach(([k, q], j) => {
    const yy = 4.40 + j * 0.47;
    s.addText(k, { x: 0.84, y: yy, w: 0.62, h: 0.32, fontFace: FONT, fontSize: 12, bold: true, color: COL.gold, margin: 0, valign: "middle", isTextBox: true });
    s.addText(q, { x: 1.5, y: yy, w: 6.4, h: 0.32, fontFace: FONT, fontSize: 13.5, color: COL.white, margin: 0, valign: "middle", isTextBox: true });
  });
  s.addText("TEAM 5  ·  NORTHEASTERN UNIVERSITY", { x: 0.82, y: 5.9, w: 6, h: 0.3, fontFace: FONT, fontSize: 10, bold: true, color: COL.gold, margin: 0, isTextBox: true });
  s.addText(TEAM, { x: 0.82, y: 6.24, w: 11.8, h: 0.3, fontFace: FONT, fontSize: 13, color: COL.white, margin: 0, isTextBox: true });
  s.addText("Ship of Theseus corpus · 7 domains · 7 sources · 7 paraphraser settings · 16,386 chains",
    { x: 0.82, y: 6.63, w: 11.8, h: 0.3, fontFace: FONT, fontSize: 10.5, color: COL.steel, margin: 0, isTextBox: true });
  note(s, "12 minutes, then 3 for questions. Opening line: a paraphrase keeps what a text says and rewrites how it says it. Do that three times and you have a Ship of Theseus problem for authorship. Our headline: the meaning survives, the author does not, and the author is replaced rather than erased.");
}

// ── 2. The question ──────────────────────────────────────────────
{
  const s = content("The question we set out to answer", "If every linguistic plank is replaced by a machine but the meaning stays, who is the author?");
  card(s, { x: 0.56, y: 1.42, w: 3.9, h: 2.25, color: COL.blue, label: "RQ1  STYLE vs. CONTENT",
    title: "Which planks go first?", titleSize: 15,
    body: "Compare the decay of stylistic features with semantic content across T1–T3." });
  card(s, { x: 4.72, y: 1.42, w: 3.9, h: 2.25, color: COL.red, label: "RQ2  POINT OF NO RETURN",
    title: "When is identity lost?", titleSize: 15,
    body: "Train attribution on un-paraphrased text; test at every generation. Sharp drop, or gradual?" });
  card(s, { x: 8.88, y: 1.42, w: 3.89, h: 2.25, color: COL.gold, label: "RQ3  FINGERPRINTS",
    title: "Who did the replacing?", titleSize: 15,
    body: "Do paraphrasers leave distinct “wood grain” we can identify from the text alone?" });

  s.addText("The corpus: a controlled chain, not a single rewrite", { x: 0.56, y: 3.92, w: 7.4, h: 0.35,
    fontFace: FONT, fontSize: 15, bold: true, color: COL.navy, margin: 0, isTextBox: true });
  const chips = [["T0", "Human original", COL.navy], ["T1", "1 paraphrase", COL.blue], ["T2", "2 paraphrases", COL.steel], ["T3", "3 paraphrases", COL.steel]];
  chips.forEach(([t, cap, c], i) => {
    const x = 0.62 + i * 1.72;
    s.addShape("roundRect", { x, y: 4.42, w: 1.22, h: 0.78, rectRadius: 0.1, fill: { color: c }, line: { color: c, width: 0 } });
    s.addText(t, { x, y: 4.52, w: 1.22, h: 0.4, fontFace: FONT, fontSize: 18, bold: true, color: COL.white, align: "center", margin: 0, isTextBox: true });
    s.addText(cap, { x: x - 0.1, y: 5.26, w: 1.42, h: 0.3, fontFace: FONT, fontSize: 9.5, color: COL.muted, align: "center", margin: 0, isTextBox: true });
    if (i < 3) s.addText("›", { x: x + 1.2, y: 4.6, w: 0.5, h: 0.4, fontFace: FONT, fontSize: 24, bold: true, color: COL.gold, align: "center", margin: 0, isTextBox: true });
  });
  card(s, { x: 7.6, y: 3.86, w: 5.17, h: 1.9, color: COL.steel, label: "WHY THIS CORPUS",
    body: "7 domains (news, reviews, opinion, QA, science, summaries, stories) × 7 sources that wrote T0 (Human + 6 LLMs) × 7 paraphraser settings, each applied three times.\nWe aligned 16,386 complete chains and excluded DIPPER (high), whose outputs are unrelated to their source.",
    bodySize: 11.5 });
  banner(s, "Every Tₖ is compared with its OWN T0 — never with Tₖ₋₁ — so every score is cumulative divergence from the original author.");
  note(s, "Three questions. The corpus is what makes this measurable: the same documents passed through the same paraphraser three times, so we can watch one document decay rather than compare different texts. One data finding worth a sentence: DIPPER-high turned out to be degenerate - its outputs are unrelated text, keeping 4 percent of named entities - so we excluded it and said so.");
}

// ── 3. Method: one scale ─────────────────────────────────────────
{
  const s = content("The method: putting style and meaning on one scale", "Ten feature families, each normalised by the distance to an unrelated author");
  card(s, { x: 0.56, y: 1.42, w: 6.0, h: 2.05, color: COL.blue, label: "THE PROBLEM",
    body: "A Jensen–Shannon distance between POS profiles and a cosine distance between SBERT embeddings are not comparable. Corpus averages also hide change: a feature can keep its mean while every document moves.",
    bodySize: 12.5 });
  card(s, { x: 6.77, y: 1.42, w: 6.0, h: 2.05, color: COL.green, label: "THE FIX  —  RETENTION",
    body: "Compare each document with its OWN T0, then divide that distance by the distance to five unrelated same-domain documents.\n\nR = 1 unchanged  ·  R = 0 as different as another author  ·  R < 0 pushed beyond one",
    bodySize: 12.5 });

  table(s, [
    ["Family group", "What it captures", "Examples"],
    ["Lexical — the skin", "Word-level choices", "Word choice, 198 function words, punctuation, MATTR"],
    ["Syntactic — the skeleton", "Sentence structure", "POS profile, dependency labels, tree depth, readability"],
    ["Semantic — the hull", "What the text means", "SBERT cosine; plus exact-match named entities"],
  ], { x: 0.56, y: 3.68, w: 12.21, colW: [2.9, 2.9, 6.41], fontSize: 11.5, rowH: 0.5 });

  banner(s, "95% bootstrap CIs over documents · Holm-corrected paired Wilcoxon tests · all code and results in the repo");
  note(s, "This slide is the methodological contribution and is worth dwelling on. Everything downstream - style, entities, attribution - gets reported on this same 0-to-1 retention scale, which is what lets us say style decays faster than meaning rather than just that both decay.");
}

// ── 4. RQ1 ───────────────────────────────────────────────────────
{
  const s = content("RQ1  ·  Style is replaced long before meaning", "Retention at T3 by feature family and paraphraser — blue keeps the original, red overshoots an unrelated author");
  img(s, FIG("decay_curves/retention_heatmap.png"), 0.56, 1.38, 7.55, 1.552);
  card(s, { x: 8.36, y: 1.38, w: 4.41, h: 1.52, color: COL.green, label: "MEANING HOLDS",
    body: "Meaning is the MOST retained family for every LLM paraphraser. ChatGPT: 0.86 at T3 (CI 0.86–0.87).", bodySize: 12 });
  card(s, { x: 8.36, y: 3.04, w: 4.41, h: 1.52, color: COL.red, label: "STYLE COLLAPSES",
    body: "Every ChatGPT style family keeps ≤ 0.34, most ≈ 0.2 — at or past the level of a different author.", bodySize: 12 });
  card(s, { x: 8.36, y: 4.70, w: 4.41, h: 1.34, color: COL.blue, label: "AND IT HAPPENS AT ONCE",
    body: "82–92% of each style family's three-round loss lands at T1.", bodySize: 12 });
  banner(s, "In 61 of 63 tests at T1, the style change is significantly larger than the meaning change (Holm p < 0.05). Both exceptions are the rule-based WordNet baseline.");
  note(s, "Read the heatmap bottom row first - meaning, blue, for every paraphraser. Then everything above it. The two exceptions are informative: WordNet only swaps words, so it leaves function words and sentence boundaries intact. The front-loading matters for RQ2: this is already telling us one pass does the damage.");
}

// ── 5. Multi-modal audit: skeleton vs skin ───────────────────────
{
  const s = content("Multi-modal audit  ·  Is the skeleton more stable than the skin?", "Mean retention at T3: lexical families vs. syntactic families");
  table(s, [
    ["Paraphraser", "Lexical (skin)", "Syntactic (skeleton)", "Which survives better?"],
    ["ChatGPT", "0.147", "0.135", "Skeleton goes slightly faster"],
    ["PaLM2", "0.326", "0.303", "Skeleton goes slightly faster"],
    ["Pegasus (full)", "0.224", "−0.532", "Skeleton destroyed — split"],
    ["Pegasus (slight)", "0.613", "0.373", "Skeleton goes faster"],
    ["DIPPER", "0.082", "0.186", "Skeleton more stable"],
    ["DIPPER (low)", "0.373", "0.472", "Skeleton more stable"],
    ["WordNet (rule-based)", "0.590", "0.627", "More stable, by construction"],
  ], { x: 0.56, y: 1.42, w: 7.9, colW: [2.0, 1.45, 1.8, 2.65], fontSize: 11, rowH: 0.36 });

  card(s, { x: 8.72, y: 1.42, w: 4.05, h: 2.1, color: COL.red, label: "THE ANSWER",
    title: "No — generally not", titleSize: 16,
    body: "For 4 of the 7 settings we analyse, the syntactic skeleton decays as fast as, or faster than, the lexical skin. The intuition that grammar is the durable part does not hold.", bodySize: 11.5 });
  card(s, { x: 8.72, y: 3.68, w: 4.05, h: 2.36, color: COL.gold, label: "THE EXCEPTIONS EXPLAIN IT",
    body: "Both DIPPER settings rewrite vocabulary hard while keeping structure. WordNet swaps words only, so structure is untouched by design.\n\nPegasus-full is the opposite extreme: it splits sentences (18.3 → 12.7 words), so structure overshoots an unrelated document entirely.", bodySize: 11.5 });
  card(s, { x: 0.56, y: 4.52, w: 7.9, h: 1.44, color: COL.blue, label: "AND WHICH PLANK GOES FIRST IS PARAPHRASER-SPECIFIC",
    body: "ChatGPT formalises \u2014 readability goes first (reading grade 9.8 \u2192 12.4, word length 4.68 \u2192 5.21), both pushed past an unrelated document.\nDIPPER simplifies \u2014 it moves the other way, swapping proper nouns (\u221232%) for determiners (+27%).\nPegasus-full restructures \u2014 tree depth goes first as it splits sentences.",
    bodySize: 11.5 });
  banner(s, "Skin and skeleton are not a hierarchy — which one goes first is a property of the paraphraser, and that is exactly what makes RQ3 possible.");
  note(s, "This is the multi-modal audit the rubric asks for, and the honest answer is no. For ChatGPT and PaLM2 the skeleton actually goes marginally faster. The exceptions are not noise - they are mechanism. DIPPER keeps structure while swapping words; Pegasus-full does the reverse by splitting sentences. That per-paraphraser signature is the lead into RQ3.");
}

// ── 6. Entities ──────────────────────────────────────────────────
{
  const s = content("Content planks decay too — but nowhere near as far", "Exact-match named entities are a stricter content test than SBERT");
  stat(s, { x: 0.56, y: 1.42, w: 3.0, h: 1.95, color: COL.green, value: "0.66", caption: "of ChatGPT's T0 entities survive one pass (recall)" });
  stat(s, { x: 3.78, y: 1.42, w: 3.0, h: 1.95, color: COL.blue, value: "0.61", caption: "still survive after three rounds — where style keeps ≤ 0.34" });
  stat(s, { x: 7.0, y: 1.42, w: 3.0, h: 1.95, color: COL.red, value: "87%", caption: "of the entity loss is at T1 — same timing as style (82–92%)" });
  stat(s, { x: 10.22, y: 1.42, w: 2.55, h: 1.95, color: COL.gold, value: "0.90", caption: "Pegasus-slight recall — light edits keep specifics" });

  table(s, [
    ["Entity recall vs. T0", "T1", "T2", "T3", "Reading"],
    ["Pegasus (slight)", "0.90", "0.82", "0.76", "Rewrites 25% of sentences — facts largely intact"],
    ["ChatGPT", "0.66", "0.63", "0.61", "Drops a third at once, then holds"],
    ["Pegasus (full)", "0.58", "0.49", "0.44", "Wider rewriting drops far more specifics"],
    ["DIPPER", "0.43", "0.32", "0.26", "Aggressive diversity costs the most content"],
  ], { x: 0.56, y: 3.6, w: 12.21, colW: [2.6, 0.95, 0.95, 0.95, 6.76], fontSize: 11.5, rowH: 0.44 });

  banner(s, "Style and content are overwritten on the same schedule — only style is overwritten almost completely. Wider rewriting costs recall (0.90 → 0.58) far more than precision (0.97 → 0.86): it DROPS specifics rather than inventing them.");
  note(s, "SBERT is soft: swap 1991 for the early nineties and it still scores well. Entities are the strict test. Note the contrast is the level, not the shape - both are front-loaded, so one pass does the damage either way. But style ends near an unrelated author while 61 percent of the specifics are still there. That is why the ship keeps its cargo.");
}

// ── 7. RQ2 ───────────────────────────────────────────────────────
{
  const s = content("RQ2  ·  The point of no return is the FIRST paraphrase", "7-way source attribution trained only on un-paraphrased text, tested on 16,386 chains (≈360k texts)");
  img(s, FIG("attribution_charts/attribution_decay.png"), 0.56, 1.36, 7.5, 2.589);
  table(s, [
    ["Paraphraser", "A(T1)", "A(T3)", "No return"],
    ["ChatGPT", "0.22", "0.12", "T1"],
    ["DIPPER", "0.42", "0.23", "T1"],
    ["PaLM2", "0.54", "0.42", "T2"],
    ["Pegasus (full)", "0.60", "0.44", "T2"],
    ["DIPPER (low)", "0.72", "0.56", "> T3"],
    ["Pegasus (slight)", "0.95", "0.83", "> T3"],
  ], { x: 8.42, y: 1.36, w: 4.35, colW: [1.74, 0.82, 0.82, 0.97], fontSize: 10.5, rowH: 0.36 });

  card(s, { x: 0.56, y: 4.3, w: 3.9, h: 1.72, color: COL.red, label: "ONE PASS DOES IT",
    body: "Macro-F1 0.73 → 0.27 after one ChatGPT pass. 78% of the above-chance signal, gone. 75–90% of the three-round loss is at T1.", bodySize: 11.5 });
  card(s, { x: 4.72, y: 4.3, w: 3.9, h: 1.72, color: COL.blue, label: "IDENTITY ≠ MEANING",
    body: "ChatGPT and PaLM2 preserve the SAME meaning at T3 (SBERT 0.889 vs. 0.888) — but attribution retention at T1 is 0.22 vs. 0.54.", bodySize: 11.5 });
  card(s, { x: 8.88, y: 4.3, w: 3.89, h: 1.72, color: COL.gold, label: "THE HUMAN COST",
    body: "Human texts still labelled Human: 0.63 → 0.41 after one ChatGPT pass. Paraphrasing your own writing is enough to be flagged as a machine.", bodySize: 11.5 });
  banner(s, "Attribution retention A: 1 = as attributable as the original, 0 = chance. Point of no return = first generation with A < 0.5. Bootstrap CIs ≤ ±0.015.", 6.3, 0.52);
  note(s, "The answer to is it sharp or gradual is emphatically sharp. The threshold is a choice, so we checked it: ChatGPT fails at T1 for any cut-off from 0.4 to 0.6. Only paraphrasers that leave most sentences untouched keep the author recognisable to T3. The human-vs-AI number is the one with real-world consequences and it leads into our ethics point.");
}

// ── 8. Erasure or replacement ────────────────────────────────────
{
  const s = content("Is the author ERASED — or OVERWRITTEN?", "The question the aggregate curve cannot answer, and the finding we did not expect");
  card(s, { x: 0.56, y: 1.42, w: 3.9, h: 2.5, color: COL.blue, label: "TEST 1  ·  WHERE DO TEXTS GO?",
    title: "They concentrate", titleSize: 15,
    body: "After three ChatGPT rounds, 61% of human texts and 64% of all non-OpenAI texts are attributed to OpenAI — against 3% on the originals.", bodySize: 11.5 });
  card(s, { x: 4.72, y: 1.42, w: 3.9, h: 2.5, color: COL.gold, label: "TEST 2  ·  LET IT SAY “UNKNOWN”",
    title: "It declines the option", titleSize: 15,
    body: "With a reject option, rejection stays at 9–10% — the same as on originals (8.7%) — and the OpenAI share RISES (0.63 → 0.66). Not a forced choice.", bodySize: 11.5 });
  card(s, { x: 8.88, y: 1.42, w: 3.89, h: 2.5, color: COL.green, label: "TEST 3  ·  SELF-PARAPHRASE",
    title: "The decisive control", titleSize: 15,
    body: "Under ChatGPT, OpenAI-written text becomes MORE attributable: recall 0.86 → 0.94. Every other author falls to 0.13.", bodySize: 11.5 });

  img(s, FIG("attribution_charts/retention_by_source.png"), 0.56, 4.12, 7.9, 3.056);
  card(s, { x: 8.72, y: 4.08, w: 4.05, h: 1.94, color: COL.red, label: "TWO FAILURE MODES, NOT ONE",
    body: "ChatGPT: confident misattribution — rejection flat, text acquires a new coherent style.\nDIPPER: genuine erasure — rejection 0.09 → 0.20, text becomes incoherent.\n\nA detector that watches for low confidence catches DIPPER and is silently defeated by ChatGPT.", bodySize: 10.5 });
  note(s, "Spend time here - this is our main contribution. Test 3 is the one to land: an erasure process cannot make one particular author EASIER to recognise. Since OpenAI text gets more attributable under ChatGPT paraphrasing while everyone else collapses, the only consistent explanation is that ChatGPT is writing its own style over whatever was there. Test 2 pre-empts the obvious objection that this is just a closed-set forced choice.");
}

// ── 9. RQ3 ───────────────────────────────────────────────────────
{
  const s = content("RQ3  ·  The replacement wood has a visible grain", "Naming the paraphraser from 280 style features alone — chance is 17%");
  img(s, FIG("attribution_charts/paraphraser_confusion.png"), 0.56, 1.4, 4.6, 1.192);
  stat(s, { x: 5.5, y: 1.42, w: 2.3, h: 1.6, color: COL.blue, value: "57.5%", caption: "accuracy, 6 classes (chance 17%)", valueSize: 24 });
  stat(s, { x: 8.02, y: 1.42, w: 2.3, h: 1.6, color: COL.green, value: "70%", caption: "by model family (baseline 33%)", valueSize: 24 });
  stat(s, { x: 10.47, y: 1.42, w: 2.3, h: 1.6, color: COL.gold, value: "53.1%", caption: "on a domain never seen in training", valueSize: 24 });

  card(s, { x: 5.5, y: 3.22, w: 3.56, h: 1.46, color: COL.steel, label: "WHERE THE SIGNAL LIVES",
    body: "Length alone 20% · lexical diversity 31% · syntax 50% · lexical + function words 53% · all style 57.5%. Distributed, not one statistic.", bodySize: 10.5 });
  card(s, { x: 9.21, y: 3.22, w: 3.56, h: 1.46, color: COL.red, label: "IT GETS STRONGER",
    body: "T1 53% → T2 59% → T3 61%. Every pass deposits more of the paraphraser's own style.", bodySize: 10.5 });
  card(s, { x: 5.5, y: 4.84, w: 7.27, h: 1.2, color: COL.green, label: "NOT A DOMAIN CUE",
    body: "Leave-one-domain-out: logistic regression scores 53.1% on an unseen domain, only 3.5 points below its own within-domain 56.6%, in all seven domains (45–59%). Within-domain accuracy is stable across ten document-level splits (s.d. ≤ 0.8).", bodySize: 11 });
  banner(s, "Splits are by DOCUMENT, so all 18 texts of one document stay on one side — the classifier recognises a paraphraser, never a document.");
  note(s, "ChatGPT is recognised best at 0.83 recall. The confusions are almost entirely between settings of the same model - DIPPER vs DIPPER-low - which is why the family-level number jumps to 70 percent. Cross-domain was the referee question we expected, so we ran it: the fingerprint survives a domain the model has never seen. And it strengthens with each round, which is the mirror image of the author's signal fading.");
}

// ── 10. Synthesis ────────────────────────────────────────────────
{
  const s = content("The whole audit on one axis", "Everything in panel A falls; everything in panel B rises");
  img(s, FIG("decay_curves/synthesis.png"), 0.95, 1.42, 11.4, 2.530);
  card(s, { x: 0.56, y: 6.08, w: 6.0, h: 0.86, color: COL.red, label: "A  ·  WHAT THE SHIP LOSES",
    body: "Meaning 0.86 · entities 0.61 · style 0.14 · authorship 0.12 at T3.", bodySize: 11 });
  card(s, { x: 6.77, y: 6.08, w: 6.0, h: 0.86, color: COL.green, label: "B  ·  WHAT TAKES ITS PLACE",
    body: "Paraphraser identifiable 0 → 0.53 · texts attributed to its own model 0.03 → 0.64.", bodySize: 11 });
  note(s, "This single figure answers RQ1 and RQ2 together and sets up the conclusion. The two panels are the whole story: as the original author's signal falls, the paraphraser's rises in near mirror image. Note that meaning and entities sit well above style and authorship throughout - the cargo survives the voyage, the planks do not.");
}

// ── 11. Dashboard ────────────────────────────────────────────────
{
  const s = content("The decay dashboard  \u00B7  live demonstration", "streamlit run streamlit_app/app.py  \u2014  the audience picks the document, the app measures it on the spot");
  const SHOT = (f) => `${__dirname}/screenshots/${f}`;

  // the controls, then the two things the demo shows
  img(s, SHOT("dash_sidebar.png"), 0.56, 1.44, 1.12, 0.273);
  img(s, SHOT("dash_diff.png"), 1.92, 1.44, 6.5, 2.272);
  s.addText("T0 vs. T3 for xsum-3981: red = words the original lost, green = words ChatGPT introduced. 31% of word types survive.",
    { x: 1.92, y: 4.34, w: 6.5, h: 0.5, fontFace: FONT, fontSize: 9.5, color: COL.muted, margin: 0, valign: "top", isTextBox: true });

  img(s, SHOT("dash_families.png"), 8.72, 1.44, 4.05, 1.368);
  s.addText("The same document on the RQ1 retention scale: meaning 0.91, every style family 0.44 or below, three past an unrelated document (readability \u22121.6).",
    { x: 8.72, y: 4.46, w: 4.05, h: 0.6, fontFace: FONT, fontSize: 9.5, color: COL.muted, margin: 0, valign: "top", isTextBox: true });

  const steps = [
    ["1", "Pick a document", "or roll one at random"],
    ["2", "Read the diff", "most of the wording is new"],
    ["3", "Watch the split", "wording falls, meaning holds"],
    ["4", "Measure the families", "the paper's result, one document"],
  ];
  steps.forEach(([num, t, cap], i) => {
    const x = 0.56 + i * 3.08;
    s.addShape("roundRect", { x, y: 5.14, w: 2.86, h: 1.0, rectRadius: 0.1, fill: { color: COL.bg }, line: { color: COL.steel, width: 1 } });
    s.addShape("ellipse", { x: x + 0.18, y: 5.3, w: 0.36, h: 0.36, fill: { color: COL.blue }, line: { color: COL.blue, width: 0 } });
    s.addText(num, { x: x + 0.18, y: 5.3, w: 0.36, h: 0.36, fontFace: FONT, fontSize: 12, bold: true, color: COL.white, align: "center", valign: "middle", margin: 0, isTextBox: true });
    s.addText(t, { x: x + 0.64, y: 5.3, w: 2.1, h: 0.3, fontFace: FONT, fontSize: 12, bold: true, color: COL.navy, margin: 0, valign: "middle", isTextBox: true });
    s.addText(cap, { x: x + 0.2, y: 5.72, w: 2.5, h: 0.34, fontFace: FONT, fontSize: 9.5, color: COL.muted, margin: 0, valign: "top", isTextBox: true });
  });
  banner(s, "Tabs 2\u20135 reproduce every headline number in this deck from the committed tables in experiments/ \u2014 RQ1, RQ2, RQ3 and the synthesis.", 6.3, 0.52);
  note(s, "Switch to the browser here. Have the app already running with a news document loaded so nothing waits on SBERT. Offer to let the panel choose the document, or hit Roll a random document - the point is that we are not cherry-picking. Show the diff first, it is the most visceral moment, then press Measure the feature families: meaning stays near 0.9 while every style family sits far below it, often with a few past zero - further than an unrelated document. That is the paper's headline reproduced live on a document chosen in the room.");
}

// ── 12. The paradox ──────────────────────────────────────────────
{
  const s = pres.addSlide(); n++;
  s.background = { color: COL.navy };
  s.addText(String(n).padStart(2, "0"), { x: 0.56, y: 0.35, w: 0.6, h: 0.35, fontFace: FONT, fontSize: 11.25, bold: true, color: COL.gold, margin: 0, isTextBox: true });
  s.addText("Forensic conclusion: so who is the author?", { x: 1.17, y: 0.27, w: 11.4, h: 0.6, fontFace: FONT, fontSize: 24, bold: true, color: COL.white, margin: 0, valign: "middle", isTextBox: true });

  s.addText("Authorship, measured as a recoverable stylistic signal, does not dissolve. It TRANSFERS.",
    { x: 0.56, y: 1.22, w: 12.2, h: 0.5, fontFace: FONT, fontSize: 20, bold: true, color: COL.gold, margin: 0, isTextBox: true });

  const pts = [
    ["The human keeps the cargo", "Meaning (0.86) and entities (0.61) survive — and no stylometric method we used can attribute them. Content is authorless by these measures.", COL.green],
    ["The machine supplies the form", "After one pass, 78% of the evidence for the original author is gone and the strongest remaining stylistic signal identifies the PARAPHRASER.", COL.gold],
    ["The ship changed owner", "It did not become no one's ship. The new owner signed the work — and signs it more legibly with every round.", COL.red],
  ];
  pts.forEach(([t, b, c], i) => {
    const x = 0.56 + i * 4.11;
    s.addShape("roundRect", { x, y: 1.95, w: 3.88, h: 2.35, rectRadius: 0.1, fill: { color: "1B3254" }, line: { color: c, width: 1 } });
    s.addShape("roundRect", { x: x + 0.22, y: 2.17, w: 0.5, h: 0.09, rectRadius: 0.04, fill: { color: c }, line: { color: c, width: 0 } });
    s.addText(t, { x: x + 0.22, y: 2.42, w: 3.44, h: 0.6, fontFace: FONT, fontSize: 15, bold: true, color: COL.white, margin: 0, valign: "top", isTextBox: true });
    s.addText(b, { x: x + 0.22, y: 3.05, w: 3.44, h: 1.1, fontFace: FONT, fontSize: 11.5, color: COL.rule, margin: 0, valign: "top", isTextBox: true });
  });

  s.addShape("roundRect", { x: 0.56, y: 4.52, w: 12.21, h: 1.0, rectRadius: 0.08, fill: { color: COL.gold }, line: { color: COL.gold, width: 0 } });
  s.addText("A paraphrased document is not an unsigned document — it is one signed by someone else.",
    { x: 0.85, y: 4.52, w: 11.6, h: 1.0, fontFace: FONT, fontSize: 19, bold: true, color: COL.navy, margin: 0, valign: "middle", isTextBox: true });

  s.addText("WHAT THIS MEANS IN PRACTICE", { x: 0.56, y: 5.72, w: 6, h: 0.3, fontFace: FONT, fontSize: 10.5, bold: true, color: COL.gold, margin: 0, isTextBox: true });
  const impl = [
    ["One pass is the threat model", "Defences assuming damage accumulates over rounds are mis-specified."],
    ["False accusation is the likelier harm", "Humans who paraphrase their own work get attributed to an LLM."],
    ["Fingerprinting is a usable defence", "No API logs, no cooperative generator — and easier the more they paraphrase."],
  ];
  impl.forEach(([t, b], i) => {
    const x = 0.56 + i * 4.11;
    s.addText(t, { x, y: 6.06, w: 3.88, h: 0.3, fontFace: FONT, fontSize: 12.5, bold: true, color: COL.white, margin: 0, isTextBox: true });
    s.addText(b, { x, y: 6.38, w: 3.88, h: 0.66, fontFace: FONT, fontSize: 10.5, color: COL.rule, margin: 0, valign: "top", isTextBox: true });
  });
  note(s, "This is the five-point question, so state the answer as a claim rather than a musing. The philosophical paradox has an empirical resolution: identity transfers. The human contributes semantics, which our methods cannot attribute to anyone; the machine contributes essentially all of the recoverable form. End on the gold line, then move to limitations before questions.");
}

// ── 13. Limitations ──────────────────────────────────────────────
{
  const s = content("What we are not claiming", "Limitations we document in the paper, and what we would do next");
  card(s, { x: 0.56, y: 1.42, w: 3.9, h: 2.1, color: COL.steel, label: "CLOSED-SET ATTRIBUTION",
    body: "Models choose among seven sources. The open-set test rules out forced choice, but uses one threshold on one model family. OpenAI and ChatGPT share a provider — PaLM2 is an independent second instance.", bodySize: 11 });
  card(s, { x: 4.72, y: 1.42, w: 3.9, h: 2.1, color: COL.steel, label: "FEATURE-BASED, NOT NEURAL",
    body: "Stylometric and character n-gram models. A fine-tuned transformer might resist paraphrasing better; our point-of-no-return claims hold for the setting where the MECHANISM is interpretable.", bodySize: 11 });
  card(s, { x: 8.88, y: 1.42, w: 3.89, h: 2.1, color: COL.steel, label: "ENTITY MATCHING IS EXACT",
    body: "“24 july 1991” vs. “july 24, 1991” counts as lost, so entity recall is a LOWER bound on content survival. Fuzzy matching would raise the level, not the shape.", bodySize: 11 });

  card(s, { x: 0.56, y: 3.72, w: 6.0, h: 1.9, color: COL.red, label: "AND AN ETHICAL ONE WE TAKE SERIOUSLY",
    body: "Paraphrasing is legitimate — for non-native speakers, for editing, for accessibility. Our data show such a writer is not merely missed by a detector but ACTIVELY attributed to an LLM. These systems should not be used as evidence of misconduct against individuals.", bodySize: 11.5 });
  card(s, { x: 6.77, y: 3.72, w: 6.0, h: 1.9, color: COL.blue, label: "NEXT",
    body: "•  Fine-tuned RoBERTa attribution as a neural comparison\n•  Fuzzy / embedding-based entity matching\n•  A full open-world evaluation with held-out generators\n•  Scope: English only, 7 domains, 2023–24 paraphrasers", bodySize: 11.5 });
  banner(s, "Scope is English, seven domains and four paraphraser models; DIPPER (high) was excluded as degenerate — a property of the released corpus, not of our method.", 5.78, 0.56);
  note(s, "Showing we know where the edges are buys credibility in questions. The ethics point is not decoration - it follows directly from the human-vs-AI number on the RQ2 slide, and it is the finding we would most want a practitioner to take away.");
}

// ── 14. Deliverables ─────────────────────────────────────────────
{
  const s = content("Deliverables", "Everything is in the repository and reproducible end to end");
  const items = [
    [COL.blue, "RESEARCH PAPER", "9 pages in the ACM proceedings template, as the course requires. Background reviews 22 conference papers; four takeaways, future directions, limitations and ethics included.", "paper/report_acm.tex  ·  docs/project_report_final.pdf"],
    [COL.green, "CODE REPOSITORY", "One logged pipeline from raw CSVs to every figure. No placeholder modules. README runs it end to end.", "github.com/gajawp/ShipOfThesus"],
    [COL.gold, "IDENTITY TRAJECTORY", "t-SNE and PCA projections with the quantitative metrics computed in the full style space — centroid distances, dispersion, machine share, silhouette.", "figures/tsne_plots/identity_trajectory_metrics.csv"],
    [COL.red, "DECAY DASHBOARD", "Five-tab Streamlit app with the live style-drift comparison demonstrated today.", "streamlit_app/app.py"],
  ];
  items.forEach(([c, t, b, path], i) => {
    const x = 0.56 + (i % 2) * 6.21, y = 1.42 + Math.floor(i / 2) * 2.16;
    card(s, { x, y, w: 6.0, h: 1.96, color: c, label: t, body: b, bodySize: 11.5 });
    s.addText(path, { x: x + 0.2, y: y + 1.58, w: 5.6, h: 0.3, fontFace: FONT, fontSize: 10, bold: true, color: c, margin: 0, isTextBox: true });
  });
  s.addShape("roundRect", { x: 0.56, y: 5.84, w: 12.21, h: 0.92, rectRadius: 0.08, fill: { color: COL.navy }, line: { color: COL.navy, width: 0 } });
  s.addText("Thank you — questions?", { x: 0.85, y: 5.84, w: 5.5, h: 0.92, fontFace: FONT, fontSize: 20, bold: true, color: COL.white, margin: 0, valign: "middle", isTextBox: true });
  s.addText(TEAM, { x: 6.2, y: 5.84, w: 6.4, h: 0.92, fontFace: FONT, fontSize: 11, color: COL.rule, margin: 0, valign: "middle", align: "right", isTextBox: true });
  note(s, "Confirm the three required deliverables plus the dashboard, then open for questions. Likely questions: why not a neural attribution model (interpretability, and it is in future work); is the OpenAI pull just a same-provider artefact (open-set test plus the independent PaLM2 instance); is t-SNE trustworthy (we never claim from the projection - every number is computed in the full space).");
}

pres.writeFile({ fileName: OUT }).then(() => console.log(`wrote ${OUT} (${n} slides)`));
