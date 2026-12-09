# Final defence — running order for four speakers

15 minutes total: **12 minutes presenting, 3 minutes Q&A.** Fourteen slides in
`docs/final_defense.pptx`. Every slide has speaker notes already written — open the deck in
Presenter View and they are there.

Blocks are contiguous: each person speaks once, so there are only three handovers.

---

## At a glance

| Speaker | Slides | Time | Owns |
|---|---|---|---|
| **1** | 1–3 | 2:15 | The question and the retention scale |
| **2** | 4–6 | 3:00 | RQ1 — which planks go first |
| **3** | 7–10 | 3:30 | RQ2, RQ3 and the synthesis |
| **4** | 11–14 | 3:15 | Live demo, the paradox, close |

---

## Speaker 1 — Framing and method · slides 1–3 · 2:15

| Slide | Time | The one thing to land |
|---|---|---|
| 1. Title | 0:20 | Team, corpus, the question in one line |
| 2. The question we set out to answer | 0:55 | If every plank is replaced but the meaning stays, who is the author? |
| 3. The method: one scale | 1:00 | **Retention: 1 = unchanged, 0 = a different author, below 0 = overwritten** |

**You carry the whole talk's vocabulary.** Every number the other three say is on your scale. If
the panel does not understand "below zero means it went *past* an unrelated author and out the
other side," slide 8 and the central finding will not land. Say it slowly and say it once more on
the heatmap hand-off.

Do not explain all ten feature families. Name the two groups — lexical skin, syntactic skeleton —
and move.

---

## Speaker 2 — RQ1, which planks go first · slides 4–6 · 3:00

| Slide | Time | The one thing to land |
|---|---|---|
| 4. RQ1 · Style replaced before meaning | 1:10 | Meaning is the most retained family for every LLM paraphraser; style collapses to an unrelated author's level |
| 5. Multi-modal audit: skeleton vs skin | 1:05 | **Rubric item (3 pts).** The honest answer is *no* — skeleton goes as fast or faster in 4 of 7 settings |
| 6. Content planks decay too | 0:45 | Entities go on the *same* schedule as style (87% at T1) but nowhere near as far (0.61 vs ≤0.34) |

Slide 5 is a graded rubric item and the answer is a negative result. Present it as a finding, not
an apology: the intuition that grammar is durable is testable, we tested it, it is wrong — and the
two exceptions (DIPPER, WordNet) are explained by mechanism, which is exactly what makes RQ3
possible.

On slide 6, do not say entities decay "gradually" or "linearly." They are front-loaded like
everything else. The contrast is **level, not timing.**

If you are running long, slide 6 is the one to compress to two sentences.

---

## Speaker 3 — The forensic core · slides 7–10 · 3:30

| Slide | Time | The one thing to land |
|---|---|---|
| 7. RQ2 · The point of no return | 1:00 | It is the **first** paraphrase — 75–90% of the loss at T1 |
| 8. Erased or overwritten? | 1:05 | Four independent tests say overwritten; the self-paraphrase control is decisive |
| 9. RQ3 · The replacement wood has a grain | 0:50 | 57.5% naming the paraphraser vs 17% chance, and it gets *stronger* each round |
| 10. The whole audit on one axis | 0:35 | **Rubric item (3 pts).** Panel A falls, panel B rises |

You have the heaviest block and the most important slide in the deck. On slide 8, lead with the
control, not the list: **OpenAI-written text becomes *easier* to attribute after ChatGPT
paraphrases it (0.86 → 0.94) while every other author collapses.** An erasure process cannot do
that. Everything else on the slide is corroboration.

Slide 10 is a rubric item but only needs 35 seconds — it is a picture of what the panel has
already heard. Point at the two panels, say "everything we can measure of the author falls,
everything we can measure of the machine rises," and hand over.

---

## Speaker 4 — Demo and conclusions · slides 11–14 · 3:15

| Slide | Time | The one thing to land |
|---|---|---|
| 11. The decay dashboard — live | 1:45 | **Rubric item (3 pts).** The audience picks the document; the app measures it on the spot |
| 12. The paradox | 0:55 | **Rubric item (5 pts — the largest).** Identity is transferred, not dissolved |
| 13. What we are not claiming | 0:20 | Exact-match entities are a lower bound; attribution is feature-based, not neural |
| 14. Deliverables | 0:15 | Paper, code, trajectory data, dashboard — all in the repo |

### Running the demo

**Launch it with the file watcher off.** Without this flag Streamlit prints about 2,400 lines of
caught tracebacks while loading `transformers`. They are harmless and the app is unaffected, but
they look like a crash if your terminal is on screen.

```
streamlit run streamlit_app/app.py --server.fileWatcherType none
```

**Timings, measured on this machine:** 6.2s from launching the page to the first SBERT number,
then 2.9s for a feature-family measurement — about 1s once the process is warm. Fast enough to
do live. Still open the app before the session rather than during it: the very first run on a
machine with no Hugging Face cache has to download the SBERT weights.

**The demo in three moves, 1:45:**
1. Invite someone to pick a domain and a paraphraser, then press **🎲 Roll a random document** —
   say out loud that rolling means you did not choose a document that flatters the result.
2. Show the red/green word diff: most of the wording replaced, meaning barely moved. (On the
   slide-11 document only 31% of word types survive — not "almost every word".)
3. Press **Measure the feature families** and read the chart: meaning near 0.9, every style family
   far below it, often a few past zero (further than an unrelated document). On the slide-11
   document, xsum-3981: meaning 0.91, style families 0.44 or below, readability −1.6. Do not promise
   that every family goes below zero — corpus-wide, most ChatGPT style families sit near 0.2
   (slide 4).

**If anything misbehaves, stop immediately and use the screenshots already on slide 11.** They show
exactly these three moves. Do not debug in front of the panel — you lose the 5-point conclusion to
save a 3-point demo. The screenshots are there precisely so the demo cannot cost you the ending.

Slide 12 is worth more than any other slide. Do not rush it because the demo ran long — if you
need the time, compress the demo's first move (pick the document yourself rather than inviting
one) and keep the measurement, which is the part being graded.

---

## Q&A — who takes what

Agree this beforehand so nobody hesitates.

| Question is about | Goes to |
|---|---|
| The retention scale, normalisation, why a value can be negative | **1** |
| Feature choice, skeleton vs skin, entities, exact-match matching | **2** |
| Attribution setup, train/test leakage, point of no return, erasure vs replacement, the fingerprint, cross-domain transfer | **3** |
| The dashboard, reproducibility, ethics, what we would do next | **4** |
| "So who *is* the author?" | **4**, with **1** ready to restate the scale |

Three answers worth rehearsing, because they are the likely challenges:

- **"Did you train and test on the same texts?"** No. The attribution models are trained only on
  the un-paraphrased train files, which share no document keys with the paraphrased files. RQ3
  splits by document, and the cross-domain result holds out a whole domain.
- **"Isn't this just the classifier getting confused?"** No — given an explicit reject option it
  declines to abstain. Rejection stays at 10%, the same as on un-paraphrased text, and the OpenAI
  share *rises*. That is positive evidence for a new author, not absence of evidence for the old.
- **"Why not a neural attribution model?"** Ours are stylometric and character-level; a fine-tuned
  RoBERTa is listed as future work. Our claims are about feature-based attribution and we say so in
  the Limitations section.

---

## Timing discipline

Total is 12:00 with no slack. If you are behind at the hand-off to speaker 4, the cuts in order
are: slide 6 to two sentences, then slide 9 to the headline number, then slide 4 to the bottom row
of the heatmap.

**Never cut slides 5, 10, 11, 12 or 14.** Those five carry every one of the 15 rubric points —
multi-modal audit 3, synthesis 3, dashboard 3, forensic conclusions 5, deliverables 1. Everything
else in the deck is the argument that earns them, so trim there instead.
