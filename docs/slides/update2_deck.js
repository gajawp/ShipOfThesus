// Update 2 deck, Team 5 (The Paradox of Authorial Identity). Style: docs/progress_week8.pptx.
const pptxgen = require("pptxgenjs");
const { COL, FONT, header, footer, card, stat, bullets, table } = require("./style.js");

const REPO = require("path").resolve(__dirname, "../..");
const FIG = (p) => `${REPO}/figures/${p}`;
const OUT = process.argv[2] || "progress_update2.pptx";

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";            // 13.33" x 7.5", same as the Week 8 deck
pres.title = "The Paradox of Authorial Identity: Update 2";
pres.author = "Team 5";

const TEAM = "Preethi Gajawada  •  Tanmayee Durga Bulusu  •  Madhu Babu Cherukuri  •  Teja Papadasu";
let n = 0;
const content = (title, subtitle) => { const s = pres.addSlide(); s.background = { color: COL.white }; header(s, ++n, title, subtitle); return s; };
const ALT = require("./alt_text.js");
const img = (s, path, x, y, w, aspect) =>
  s.addImage({ path, x, y, w, h: w / aspect, altText: ALT[require("path").basename(path)] || "Figure" });
const banner = (s, text, y = 6.2, h = 0.62) => {
  s.addShape("roundRect", { x: 0.6, y, w: 12.15, h, rectRadius: 0.06, fill: { color: COL.tint }, line: { color: COL.tint, width: 0 } });
  s.addText(text, { x: 0.85, y, w: 11.7, h, fontFace: FONT, fontSize: 15, bold: true, color: COL.navy, margin: 0, valign: "middle", isTextBox: true });
};

// ── 1. Title ────────────────────────────────────────────────────
{
  const s = pres.addSlide(); n++;
  s.background = { color: COL.white };
  s.addShape("rect", { x: 0, y: 0, w: 0.19, h: 7.5, fill: { color: COL.blue }, line: { color: COL.blue, width: 0 } });
  s.addText("COMPUTATIONAL FORENSICS  ·  PROGRESS UPDATE 2, WEEKS 9–10", { x: 0.77, y: 0.57, w: 6.6, h: 0.3, fontFace: FONT, fontSize: 11, bold: true, color: COL.blue, margin: 0, isTextBox: true });
  s.addText("The Paradox of\nAuthorial Identity", { x: 0.75, y: 0.99, w: 6.6, h: 1.6, fontFace: FONT, fontSize: 36, bold: true, color: COL.navy, margin: 0, valign: "top", isTextBox: true });
  s.addText("One AI paraphrase keeps a text's meaning but removes its author: attribution collapses after the first pass, and the paraphraser's own signature takes its place.",
    { x: 0.79, y: 2.75, w: 6.3, h: 1.3, fontFace: FONT, fontSize: 16, color: COL.muted, margin: 0, valign: "top", isTextBox: true });
  const chips = [["T0", "Human original", COL.navy], ["T1", "First paraphrase", COL.blue], ["T2", "Second paraphrase", COL.blue], ["T3", "Third paraphrase", COL.blue]];
  chips.forEach(([t, cap, c], i) => {
    const x = 7.73 + i * 1.23, y = 1.21 + i * 0.23;
    s.addShape("roundRect", { x, y, w: 0.9, h: 0.9, rectRadius: 0.1, fill: { color: c }, line: { color: c, width: 0 } });
    s.addText(t, { x, y: y + 0.12, w: 0.9, h: 0.4, fontFace: FONT, fontSize: 17, bold: true, color: COL.white, align: "center", margin: 0, isTextBox: true });
    s.addText(cap, { x: x - 0.2, y: y + 0.98, w: 1.3, h: 0.3, fontFace: FONT, fontSize: 9, color: COL.muted, align: "center", margin: 0, isTextBox: true });
    if (i < 3) s.addText("›", { x: x + 0.87, y: y + 0.25, w: 0.3, h: 0.4, fontFace: FONT, fontSize: 22, bold: true, color: COL.gold, align: "center", margin: 0, isTextBox: true });
  });
  const bar = (y, label, value, frac, color) => {
    s.addText(label, { x: 7.92, y, w: 3.7, h: 0.3, fontFace: FONT, fontSize: 14, bold: true, color, margin: 0, isTextBox: true });
    s.addText(value, { x: 11.5, y, w: 1.0, h: 0.3, fontFace: FONT, fontSize: 14, bold: true, color, align: "right", margin: 0, isTextBox: true });
    s.addShape("roundRect", { x: 7.92, y: y + 0.42, w: 4.6, h: 0.16, rectRadius: 0.08, fill: { color: COL.track }, line: { color: COL.track, width: 0 } });
    s.addShape("roundRect", { x: 7.92, y: y + 0.42, w: 4.6 * frac, h: 0.16, rectRadius: 0.08, fill: { color }, line: { color, width: 0 } });
  };
  s.addText("ChatGPT chains, Ship of Theseus corpus", { x: 7.92, y: 3.75, w: 4.8, h: 0.3, fontFace: FONT, fontSize: 10, color: COL.muted, margin: 0, isTextBox: true });
  bar(4.15, "Meaning kept after 3 rounds", "89%", 0.889, COL.green);
  bar(5.0, "Attribution kept after 1 round", "22%", 0.22, COL.red);
  s.addText("TEAM 5", { x: 0.79, y: 5.9, w: 3, h: 0.3, fontFace: FONT, fontSize: 10, bold: true, color: COL.blue, margin: 0, isTextBox: true });
  s.addText(TEAM, { x: 0.79, y: 6.21, w: 12, h: 0.3, fontFace: FONT, fontSize: 13, color: COL.navy, margin: 0, isTextBox: true });
  footer(s, "NLP Project  |  Northeastern University  |  Ship of Theseus paraphrased corpus (Tripto et al., ACL 2024)  |  github.com/gajawp/ShipOfThesus");
  s.addNotes("This is our second update. Headline: after three rounds of ChatGPT about 89% of a text's meaning survives, but after a single round an attribution model has lost almost 80% of its ability to tell who wrote the text. And the texts don't just become anonymous: they start to look like ChatGPT's own writing. Today: a fix to our meaning metric, an entity audit, and our new attribution experiment for RQ2.");
}

// ── 2. Where we are ─────────────────────────────────────────────
{
  const s = content("Where we are", "Weeks 1–10 complete: RQ1 answered and refreshed, RQ2 answered today");
  const cols = [
    ["WEEKS 1–4", "Data and baselines", ["Corpus: 7 datasets, 14 files", "Cleaning, chain alignment, key-level splits", "BLEU, ROUGE-L, BERTScore, SBERT"], COL.blue, "Done"],
    ["WEEKS 5–8", "Feature profiling · RQ1", ["Lexical + syntactic feature families", "Per-document retention on one scale", "Answer to RQ1"], COL.steel, "Done"],
    ["WEEKS 9–10", "Attribution · RQ2", ["SBERT reads full documents", "Entity audit (dropped vs. invented)", "Attribution decay T0 → T3"], COL.green, "Done today"],
    ["WEEKS 11–14", "Fingerprints · RQ3", ["Paraphraser classifier", "RoBERTa attribution", "Final paper and repository"], COL.gold, "Next"],
  ];
  cols.forEach(([wk, title, items, c, status], i) => {
    const x = 0.6 + i * 3.05;
    card(s, { x, y: 1.55, w: 2.85, h: 4.25, color: c, label: wk, title, titleSize: 17 });
    s.addText(bullets(items, 13), { x: x + 0.2, y: 3.0, w: 2.5, h: 1.9, fontFace: FONT, color: COL.muted, valign: "top", margin: 0, isTextBox: true });
    const filled = status !== "Next";
    s.addShape("roundRect", { x: x + 0.2, y: 5.2, w: 1.35, h: 0.36, rectRadius: 0.18, fill: { color: filled ? c : COL.white }, line: { color: c, width: 1 } });
    s.addText(status, { x: x + 0.2, y: 5.2, w: 1.35, h: 0.36, fontFace: FONT, fontSize: 11, bold: true, color: filled ? COL.white : c, align: "center", valign: "middle", margin: 0, isTextBox: true });
  });
  banner(s, "Code, results and figures: github.com/gajawp/ShipOfThesus  ·  this update: notebooks/07_update2_attribution.ipynb", 6.1, 0.55);
  s.addNotes("Where we are. Weeks one to eight built the pipeline and answered RQ1. In weeks nine and ten we fixed our meaning metric so it reads whole documents, added an entity audit, and ran the attribution experiment that answers RQ2. Next is RQ3, the paraphraser fingerprint.");
}

// ── 3. Research questions ───────────────────────────────────────
{
  const s = content("Research questions", "One corpus, three questions about identity under iterative paraphrasing");
  const rq = [
    ["RQ1", "Style vs. content decay", "Which features are replaced first: style (POS, punctuation, vocabulary, syntax) or meaning?", "Answered · refreshed today", COL.blue],
    ["RQ2", "The point of no return", "At which paraphrase does authorship attribution become unreliable? Sharply at T1 or gradually?", "Answered today", COL.gold],
    ["RQ3", "Paraphraser fingerprints", "Does the paraphraser leave its own signature, so identity is replaced rather than erased?", "Early evidence today", COL.green],
  ];
  rq.forEach(([id, title, body, status, c], i) => {
    const x = 0.6 + i * 4.1;
    card(s, { x, y: 1.55, w: 3.9, h: 3.55, color: c });
    s.addText(id, { x: x + 0.25, y: 1.8, w: 3.4, h: 0.6, fontFace: FONT, fontSize: 28, bold: true, color: c, margin: 0, isTextBox: true });
    s.addText(title, { x: x + 0.25, y: 2.45, w: 3.4, h: 0.45, fontFace: FONT, fontSize: 17, bold: true, color: COL.navy, margin: 0, isTextBox: true });
    s.addText(body, { x: x + 0.25, y: 3.0, w: 3.4, h: 1.4, fontFace: FONT, fontSize: 14, color: COL.muted, margin: 0, valign: "top", isTextBox: true });
    s.addText(status, { x: x + 0.25, y: 4.55, w: 3.4, h: 0.35, fontFace: FONT, fontSize: 12, bold: true, color: c, margin: 0, isTextBox: true });
  });
  banner(s, "Contribution: a decay curve that separates human-author signal loss from model-fingerprint gain", 5.55, 0.7);
  s.addNotes("Our three questions. RQ1, which features go first, was answered in Update 1 and is refreshed today. RQ2, the point of no return, is answered today. And the RQ2 error analysis gives early evidence for RQ3: the paraphraser leaves its own signature.");
}

// ── 4. Data ─────────────────────────────────────────────────────
{
  const s = content("Data: the Ship of Theseus corpus", "Tripto et al., ACL 2024 · every T1–T3 text is linked to its original by a key");
  const tiles = [["7", "datasets: news, reviews, opinion, Q&A, science, summaries, stories", COL.blue],
    ["7", "sources wrote T0: Human + 6 LLMs (OpenAI, LLaMA, PaLM, Tsinghua, BigScience, Eleuther-AI)", COL.steel],
    ["7", "paraphraser settings: ChatGPT, PaLM2, DIPPER ×3, Pegasus ×2, each applied 3×", COL.green]];
  tiles.forEach(([v, c, col], i) => stat(s, { x: 0.6 + i * 4.1, y: 1.55, w: 3.9, h: 2.1, color: col, value: v, caption: c, valueSize: 32 }));
  const nums = [["16,386", "aligned T0→T3 chains: the test set for RQ2"], ["19,200", "un-paraphrased training texts (16,287 train / 2,913 val, split by key)"],
    ["≈360k", "texts scored per model: T0 + 21 paraphrases per chain"], ["700", "Human documents (100 per domain) for meaning and RQ1"]];
  nums.forEach(([v, c], i) => {
    const x = 0.6 + i * 3.08;
    s.addText(v, { x, y: 4.05, w: 2.9, h: 0.65, fontFace: FONT, fontSize: 28, bold: true, color: COL.navy, margin: 0, isTextBox: true });
    s.addText(c, { x, y: 4.72, w: 2.8, h: 0.9, fontFace: FONT, fontSize: 12.5, color: COL.muted, margin: 0, valign: "top", isTextBox: true });
  });
  banner(s, "Train and test files share no document key (verified), so every RQ2 test text is unseen.", 6.05, 0.6);
  s.addNotes("A quick data recap. Seven domains, seven sources that wrote the original, including humans and six LLMs, and seven paraphraser settings, each applied three times. For RQ2 we train on the corpus's separate training files and test on all 16,386 aligned chains, about 360 thousand texts per model. Training and test files share no document, so the test is on unseen texts.");
}

// ── 5. SBERT fix ────────────────────────────────────────────────
{
  const s = content("Fixed since Update 1: SBERT now reads whole documents", "SBERT stopped at 256 word pieces and truncated 43% of originals; long texts are now embedded in sentence chunks");
  table(s, [["ChatGPT, T3", "Truncated", "Chunked", "Change"],
    ["Stories (WP)", "0.817", "0.861", "+0.043"], ["QA (ELI5)", "0.850", "0.870", "+0.019"], ["News (XSUM)", "0.888", "0.903", "+0.015"],
    ["Opinion (CMV)", "0.848", "0.858", "+0.010"], ["Science (SciGen)", "0.947", "0.948", "+0.002"], ["All 700 docs", "0.875", "0.889", "+0.014"]],
    { x: 0.6, y: 1.55, w: 6.6, colW: [2.4, 1.4, 1.4, 1.4], fontSize: 14, highlightCol: 2, rowH: 0.66 });
  card(s, { x: 7.75, y: 1.55, w: 5.0, h: 1.45, color: COL.blue, label: "ONLY MEANING SCORES MOVE", body: "BLEU, ROUGE-L, BERTScore and every style family are identical; SBERT rises 0.01–0.02 at T3." });
  card(s, { x: 7.75, y: 3.15, w: 5.0, h: 1.45, color: COL.green, label: "LONG TEXTS GAIN MOST", body: "Stories +0.04: Update 1 slightly understated how much meaning survives in long documents." });
  card(s, { x: 7.75, y: 4.75, w: 5.0, h: 1.45, color: COL.steel, label: "CONCLUSIONS UNCHANGED", body: "Meaning is still the most retained family for every LLM paraphraser (61/63 tests)." });
  footer(s, "src/similarity/sbert_similarity.py · experiments/baseline_results/sbert_chunking_effect.csv");
  s.addNotes("First, a fix. Our meaning metric, SBERT, only reads 256 word pieces, so it cut off 43% of our originals. We now split long texts into sentence chunks and average them. Only SBERT changes, by one to two points, and most for long stories. So Update 1 slightly understated how much meaning survives, and our RQ1 conclusions hold.");
}

// ── 6. RQ1 refreshed ────────────────────────────────────────────
{
  const s = content("RQ1 refreshed: style goes, meaning stays", "Retention at T3 per feature family (1 = unchanged · 0 = like an unrelated document · <0 = pushed beyond)");
  img(s, FIG("decay_curves/retention_heatmap.png"), 0.6, 1.4, 7.6, 1.552);
  card(s, { x: 8.55, y: 1.45, w: 4.2, h: 1.6, color: COL.blue, label: "MEANING ALWAYS ON TOP", body: "ChatGPT keeps 0.86 of its meaning at T3, but every style family keeps ≤ 0.34." });
  card(s, { x: 8.55, y: 3.2, w: 4.2, h: 1.6, color: COL.steel, label: "GONE IN THE FIRST PASS", body: "82–92% of each style family's loss happens at T1 (ChatGPT, PaLM2)." });
  card(s, { x: 8.55, y: 4.95, w: 4.2, h: 1.6, color: COL.red, label: "FIRST TO GO DIFFERS", body: "Readability for ChatGPT, lexical richness for DIPPER, tree depth for Pegasus." });
  footer(s, "700 Human documents · 61/63 paired tests: style distance > meaning distance at T1 (Holm p < 0.05) · DIPPER (high) excluded");
  s.addNotes("RQ1 with the refreshed numbers. Meaning, the bottom row, is the most retained family for every paraphraser: 0.86 for ChatGPT, while every style family is at a third or less. Most of that loss happens in the first pass. Which feature goes first depends on the paraphraser: ChatGPT formalises the text, so readability goes first; DIPPER simplifies vocabulary; Pegasus splits sentences, so tree depth goes first.");
}

// ── 7. Entities ─────────────────────────────────────────────────
{
  const s = content("Entities: content planks that do get replaced", "Named-entity audit, all 19,174 article–source pairs at T1 · recall = original entities kept · precision = entities not invented");
  img(s, FIG("pos_ner/pegasus_slight_vs_full.png"), 0.6, 1.45, 7.3, 1.628);
  card(s, { x: 8.3, y: 1.45, w: 4.45, h: 1.6, color: COL.blue, label: "STRICTER THAN SBERT", body: "One ChatGPT pass keeps 63% of the original entities; 77% of its entities come from T0." });
  card(s, { x: 8.3, y: 3.2, w: 4.45, h: 1.6, color: COL.green, label: "COVERAGE DROPS FACTS", body: "Rewriting 100% vs. 25% of sentences: recall 0.89 → 0.56, precision only 0.97 → 0.85." });
  card(s, { x: 8.3, y: 4.95, w: 4.45, h: 1.6, color: COL.red, label: "DIPPER (HIGH)", body: "Keeps 4% of entities: its outputs are unrelated text, so it stays excluded." });
  footer(s, "notebooks/06_pos_ner_audit.ipynb · spaCy en_core_web_sm, lower-cased entity strings · same pattern in all 7 datasets");
  s.addNotes("Meaning survives, but exact facts are more fragile. One ChatGPT pass keeps 63 percent of the named entities. Pegasus gives us a controlled experiment: rewriting all sentences instead of a quarter costs a third of the entities but adds few new ones. So wider rewriting mainly drops specifics rather than inventing them, and that holds in all seven datasets.");
}

// ── 8. RQ2 method ───────────────────────────────────────────────
{
  const s = content("RQ2 method: train on originals, test on every generation", "Who wrote T0? 7-way source attribution (Human + 6 LLMs) and Human vs. AI");
  const steps = [
    ["1  TRAIN", "Train files", "19,200 un-paraphrased texts from 7 sources, split by key; C chosen on the validation keys", COL.blue],
    ["2  MODELS", "Two attributors", "Stylometric SVM: 233 style rates (no length)\nCharacter 2–4-grams + logistic regression", COL.steel],
    ["3  TEST", "Every version", "T0 and all 21 paraphrases of 16,386 chains: ≈360k unseen texts per model", COL.green],
  ];
  steps.forEach(([lab, title, body, c], i) => {
    const x = 0.6 + i * 4.1;
    card(s, { x, y: 1.5, w: 3.75, h: 2.55, color: c, label: lab, title, body, bodySize: 13 });
    if (i < 2) s.addText("›", { x: x + 3.75, y: 2.4, w: 0.35, h: 0.6, fontFace: FONT, fontSize: 30, bold: true, color: COL.gold, align: "center", margin: 0, isTextBox: true });
  });
  s.addShape("roundRect", { x: 0.6, y: 4.35, w: 12.15, h: 1.95, rectRadius: 0.08, fill: { color: COL.bg }, line: { color: COL.blue, width: 1 } });
  s.addText("Attribution on the same scale as RQ1", { x: 0.9, y: 4.5, w: 11.5, h: 0.4, fontFace: FONT, fontSize: 17, bold: true, color: COL.navy, margin: 0, isTextBox: true });
  s.addText("A = (F1 at Tk − chance) / (F1 at T0 − chance)", { x: 0.9, y: 5.0, w: 11.5, h: 0.5, fontFace: FONT, fontSize: 20, bold: true, color: COL.blue, margin: 0, isTextBox: true });
  s.addText("1 = as attributable as the original  ·  0 = chance (macro-F1 0.14 for 7 sources)  ·  point of no return = first generation with A < 0.5",
    { x: 0.9, y: 5.6, w: 11.5, h: 0.5, fontFace: FONT, fontSize: 14, color: COL.muted, margin: 0, valign: "top", isTextBox: true });
  footer(s, "src/attribution/ · src/run_rq2.py · RoBERTa (GPU) moves to the final stage");
  s.addNotes("How we test RQ2. We train two classic attribution models on the corpus's training files: one on 233 stylometric rates such as function words and punctuation, one on character n-grams. Then we score every version of every chain, about 360 thousand unseen texts. To compare with RQ1 we put attribution on the same scale: one means as good as on the originals, zero means chance. The point of no return is the first generation where more than half the signal is gone.");
}

// ── 9. RQ2 decay ────────────────────────────────────────────────
{
  const s = content("RQ2: attribution collapses after one LLM pass", "7-way macro-F1 on 16,386 test chains · chance ≈ 0.14 · DIPPER (high) omitted");
  img(s, FIG("attribution_charts/attribution_decay.png"), 0.95, 1.35, 11.4, 2.589);
  banner(s, "Originals: macro-F1 0.73 (character) and 0.65 (stylometric).  After one ChatGPT pass: 0.27 and 0.28, about three quarters of the above-chance signal gone.", 5.9, 0.85);
  footer(s, "experiments/attribution_results/decay.csv · validation macro-F1 0.74 / 0.67 matches T0, so training transfers to unseen documents");
  s.addNotes("Here is the main result. On original texts both models attribute well, about 0.7 macro-F1 against a chance level of 0.14. After one ChatGPT pass that drops to about 0.27, so roughly three quarters of the signal is gone. DIPPER is almost as destructive. PaLM2 and full Pegasus are slower, and the conservative settings keep the author recognisable.");
}

// ── 10. Point of no return ──────────────────────────────────────
{
  const s = content("The point of no return is the first paraphrase", "Attribution retention A, character model (stylometric SVM in brackets) · no return = first Tk with A < 0.5");
  table(s, [["Paraphraser", "A at T1", "A at T3", "No return"],
    ["ChatGPT", "0.22 (0.27)", "0.12 (0.19)", "T1 (T1)"], ["DIPPER", "0.42 (0.35)", "0.23 (0.21)", "T1 (T1)"],
    ["PaLM2", "0.54 (0.54)", "0.42 (0.44)", "T2 (T2)"], ["Pegasus (full)", "0.60 (0.64)", "0.44 (0.50)", "T2 (T3)"],
    ["DIPPER (low)", "0.72 (0.64)", "0.56 (0.46)", ">T3 (T3)"], ["Pegasus (slight)", "0.95 (0.95)", "0.83 (0.84)", ">T3 (>T3)"]],
    { x: 0.6, y: 1.55, w: 7.1, colW: [2.2, 1.6, 1.6, 1.7], fontSize: 14, highlightCol: 3, rowH: 0.69 });
  card(s, { x: 8.15, y: 1.55, w: 4.6, h: 1.55, color: COL.red, label: "FRONT-LOADED", body: "75–90% of the three-round loss happens at T1 for ChatGPT, PaLM2 and DIPPER." });
  card(s, { x: 8.15, y: 3.25, w: 4.6, h: 1.55, color: COL.blue, label: "MEANING ≠ IDENTITY", body: "ChatGPT keeps the most meaning (SBERT 0.89) yet erases attribution the most." });
  card(s, { x: 8.15, y: 4.95, w: 4.6, h: 1.55, color: COL.green, label: "LIGHT TOUCH SURVIVES", body: "Rewriting a quarter of sentences (Pegasus slight) keeps the author recognisable to T3." });
  footer(s, "experiments/attribution_results/point_of_no_return.csv · both models agree on the ranking");
  s.addNotes("This table answers RQ2. For ChatGPT and DIPPER the point of no return is the very first paraphrase; for PaLM2 it is the second. Both models agree. Most of the loss happens in the first pass. And note the paradox: ChatGPT keeps the most meaning but erases identity the most, so meaning and authorship come apart.");
}

// ── 11. Human vs AI ─────────────────────────────────────────────
{
  const s = content("Human authors are relabelled as AI", "Human vs. AI task: share of human-written texts still labelled Human");
  img(s, FIG("attribution_charts/human_detection_decay.png"), 0.95, 1.35, 11.4, 2.589);
  banner(s, "Human texts labelled Human: 0.63 → 0.41 after one ChatGPT pass, 0.30 after PaLM2 (character model). AI texts stay labelled AI (0.80–0.93).", 5.9, 0.85);
  footer(s, "Paraphrasing makes a human author look like a machine, the opposite risk to the usual evasion attack");
  s.addNotes("The binary view makes this concrete. Before paraphrasing, the character model recognises 63 percent of human-written texts as human. After a single PaLM2 pass only 30 percent are; after ChatGPT, 41 percent. AI texts stay labelled AI. So paraphrasing doesn't just hide machine text, it makes human writing look machine-written.");
}

// ── 12. Error analysis ──────────────────────────────────────────
{
  const s = content("Error analysis: identity is replaced, not just erased", "Row-normalised confusion matrices, character model: originals vs. three ChatGPT rounds");
  img(s, FIG("attribution_charts/confusion_chatgpt.png"), 0.6, 1.4, 8.2, 2.031);
  card(s, { x: 9.15, y: 1.45, w: 3.6, h: 1.75, color: COL.blue, label: "EVERYTHING FLOWS TO OPENAI", body: "61% of human texts and 64% of all non-OpenAI texts → OpenAI (3% at T0)." });
  card(s, { x: 9.15, y: 3.35, w: 3.6, h: 1.55, color: COL.green, label: "SPECIFIC TO CHATGPT", body: "No other paraphraser sends more than 16% to OpenAI." });
  card(s, { x: 9.15, y: 5.05, w: 3.6, h: 1.55, color: COL.gold, label: "EARLY EVIDENCE FOR RQ3", body: "The paraphraser stamps its own signature on the text." });
  footer(s, "PaLM2 pulls texts to PaLM (6% → 26%), but Pegasus-full (20%) and DIPPER (17%) do too: that label is partly a generic 'paraphrased' class");
  s.addNotes("Where do the misattributed texts go? Not randomly. After three ChatGPT rounds, 61 percent of human texts, and 64 percent of all texts not written by OpenAI, are attributed to OpenAI, against 3 percent on the originals. No other paraphraser does this. So ChatGPT replaces the author's signature with its own, which is exactly what RQ3 will test.");
}

// ── 13. Answers ─────────────────────────────────────────────────
{
  const s = content("What we can answer now", "RQ1 refreshed · RQ2 answered · RQ3 motivated");
  s.addShape("roundRect", { x: 0.6, y: 1.5, w: 12.15, h: 1.55, rectRadius: 0.08, fill: { color: COL.tint }, line: { color: COL.tint, width: 0 } });
  s.addText("A single LLM paraphrase keeps most of the meaning but removes the author: attribution fails at the first pass, and the text takes on the paraphraser's signature.",
    { x: 0.9, y: 1.5, w: 11.6, h: 1.55, fontFace: FONT, fontSize: 20, bold: true, color: COL.navy, margin: 0, valign: "middle", isTextBox: true });
  const tiles = [["0.86", "meaning kept at T3 (ChatGPT, chunked SBERT)", COL.green], ["≤ 0.34", "style kept at T3 by every style family", COL.steel],
    ["T1", "point of no return for ChatGPT and DIPPER (PaLM2: T2)", COL.red], ["61%", "of human texts attributed to OpenAI after 3 ChatGPT rounds", COL.gold]];
  tiles.forEach(([v, c, col], i) => stat(s, { x: 0.6 + i * 3.08, y: 3.4, w: 2.9, h: 2.2, color: col, value: v, caption: c, valueSize: 32 }));
  footer(s, "Paper: sections 4–5 · notebooks/07_update2_attribution.ipynb");
  s.addNotes("To sum up. Meaning survives, 0.86 for ChatGPT. Style doesn't: every style family is at a third or less. Attribution fails at the very first paraphrase for ChatGPT and DIPPER. And 61 percent of human texts end up attributed to OpenAI, so identity is replaced, not just erased.");
}

// ── 14. Plan ────────────────────────────────────────────────────
{
  const s = content("Limitations and final stage plan", "Weeks 11–14");
  card(s, { x: 0.6, y: 1.5, w: 5.9, h: 5.05, color: COL.red, label: "LIMITATIONS OF THE NEW RESULTS" });
  s.addText(bullets(["Closed-set attribution: a model must pick one of 7 sources, so part of the pull to OpenAI may be a forced choice",
    "Same family: the OpenAI source and the ChatGPT paraphraser are both OpenAI models",
    "The cut-off matters: ChatGPT fails at T1 for any cut-off from 0.4 to 0.6, but PaLM2 moves from T1 to beyond T3",
    "Classic models only; no fine-tuned transformer yet",
    "Exact-match entities: '24 july 1991' vs. 'july 24, 1991' counts as dropped, so entity loss is an upper bound"], 13.5),
    { x: 0.85, y: 2.0, w: 5.4, h: 3.9, fontFace: FONT, color: COL.ink, valign: "top", margin: 0, isTextBox: true });
  s.addText("Resolved since Update 1: SBERT truncation (slide 5)", { x: 0.85, y: 6.0, w: 5.4, h: 0.35, fontFace: FONT, fontSize: 11, italic: true, color: COL.muted, margin: 0, isTextBox: true });
  card(s, { x: 6.85, y: 1.5, w: 5.9, h: 5.05, color: COL.green, label: "NEXT" });
  const next = [["Weeks 11–12 · RQ3", "Classifier that names the paraphraser from T1–T3 text: separates ChatGPT's fingerprint from OpenAI-family similarity"],
    ["Weeks 11–12 · RQ2", "Open-set attribution (reject low-confidence texts), fine-tuned RoBERTa on Colab, point of no return across cut-offs"],
    ["Weeks 13–14 · Synthesis", "Fuzzy entity matching; one decay figure for style, meaning, entities, attribution and fingerprint; final paper"]];
  next.forEach(([t, b], i) => {
    s.addText(t, { x: 7.1, y: 2.05 + i * 1.45, w: 5.4, h: 0.35, fontFace: FONT, fontSize: 15, bold: true, color: COL.navy, margin: 0, isTextBox: true });
    s.addText(b, { x: 7.1, y: 2.42 + i * 1.45, w: 5.4, h: 0.85, fontFace: FONT, fontSize: 13, color: COL.muted, margin: 0, valign: "top", isTextBox: true });
  });
  footer(s, "Code, data pipeline and results: github.com/gajawp/ShipOfThesus");
  s.addNotes("These are the limits of today's new results. Our attribution is closed-set: the model must pick one of seven sources, so some of the pull towards OpenAI may be a forced choice, and the OpenAI source and the ChatGPT paraphraser come from the same company. The point of no return depends on our 0.5 cut-off: ChatGPT fails at T1 whatever cut-off we choose, but PaLM2's point moves. And exact string matching overstates entity loss. Next we test these directly: an RQ3 classifier that names the paraphraser, open-set attribution, a fine-tuned RoBERTa, and fuzzy entity matching. Thank you.");
}

pres.writeFile({ fileName: OUT }).then((f) => console.log("wrote", f));
