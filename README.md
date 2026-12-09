# The Paradox of Authorial Identity

Measuring style decay and semantic retention under iterative LLM paraphrasing, using the
[Ship of Theseus paraphrased corpus](https://github.com/tripto03/Ship_of_theseus_paraphrased_copus)
(Tripto et al., ACL 2024).

Team 5, Northeastern University: Preethi Gajawada, Tanmayee Durga Bulusu, Madhu Babu Cherukuri,
Teja Papadasu.

- **RQ1** Which stylistic features decay before semantic content?
- **RQ2** At which paraphrase generation does authorship attribution fail?
- **RQ3** Do paraphrasers leave a recoverable fingerprint?

## Setup

```bash
python3.11 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m spacy download en_core_web_sm
```

Download the corpus and place its CSVs under `data/raw/<dataset>/` (see
[data/raw/README.md](data/raw/README.md)).

## Run

All commands run from the repository root.

```bash
# 1. Preprocess all 7 datasets (~30 s) -> data/processed/, data/metadata/
.venv/bin/python -m src.data.preprocess --show

# 2. Baseline similarity + stylometry + figures -> experiments/, figures/
.venv/bin/python -m src.run_baseline --small --no-bertscore   # quick check (~2 min)
.venv/bin/python -m src.run_baseline                          # ChatGPT chains, 700 docs (~10 min)
.venv/bin/python -m src.run_baseline --all                    # all paraphrasers + WordNet (~1 h)

# 3. RQ1: feature-family decay vs. meaning (~6 min first time, then cached)
.venv/bin/python -m src.run_rq1

# 4. RQ2: attribution decay T0 -> T3 (~45 min on a laptop CPU first time, then cached)
.venv/bin/python -m src.run_rq2

# 5. RQ3: paraphraser fingerprint (~12 min first time, then cached)
.venv/bin/python -m src.attribution.paraphraser_id
.venv/bin/python -m src.attribution.paraphraser_id_repeats        # 10 random splits
.venv/bin/python -m src.attribution.paraphraser_id_cross_domain   # leave-one-domain-out

# 6. Follow-ups: where does the lost identity go? (~2 min / ~25 min)
.venv/bin/python -m src.attribution.source_analysis   # per-source decay, self-paraphrase
.venv/bin/python -m src.attribution.open_set          # open-set attribution (retrains)

# 7. Entity survival across T1-T3, and the synthesis figure
.venv/bin/python -m src.features.entity_features
.venv/bin/python -m src.visualization.synthesis

# 8. The decay dashboard
.venv/bin/python -m streamlit run streamlit_app/app.py

# 9. Explore results
.venv/bin/jupyter notebook notebooks/
```

> If `.venv/bin/pip` reports a bad interpreter, the virtualenv was moved; use
> `.venv/bin/python -m pip ...` or recreate it.

| Option | Effect |
|---|---|
| `preprocess --show xsum-3981 --paraphraser dipper` | Print one document's T0 → T3 chain |
| `preprocess --datasets xsum yelp` | Preprocess a subset of datasets |
| `preprocess --verbose` | Show DEBUG logs on the console |
| `run_baseline --paraphraser palm` | One paraphraser: `chatgpt`, `palm`, `dipper`, `dipper(low)`, `dipper(high)`, `pegasus(full)`, `pegasus(slight)`, `wordnet` |

## Repository structure

```
├── data/
│   ├── raw/<dataset>/            corpus CSVs (not committed)
│   ├── processed/                t0_human/, t1–t3_paraphrased/, train/  (Parquet, regenerable)
│   └── metadata/                 dataset_splits.json, paraphraser_labels.json
├── notebooks/                    01 exploration → 07 Update 2 (RQ1 refresh, RQ2)
├── src/
│   ├── data/                     load_data, preprocess, split_data, wordnet_baseline
│   ├── features/                 lexical, stylometric, syntactic, profiles, semantic, entity
│   ├── similarity/               bleu_rouge, bertscore, sbert_similarity
│   ├── attribution/              train_classifier, evaluate_decay, paraphraser_id (+repeats,
│   │                             cross_domain), source_analysis, open_set, rq2_bootstrap
│   ├── visualization/            decay_plots, trajectory_plots, tsne_umap, synthesis
│   ├── utils/                    config (paths, constants), metrics, helpers
│   ├── run_baseline.py           Weeks 1–4: similarity + stylometry baseline
│   ├── run_rq1.py                Weeks 7–8: RQ1 feature-family decay analysis
│   └── run_rq2.py                Weeks 9–10: RQ2 attribution decay
├── experiments/                  baseline_results/, stylometry_results/, attribution_results/
├── figures/                      decay_curves/, tsne_plots/, attribution_charts/
├── streamlit_app/                the decay dashboard (app.py, components.py)
├── paper/                        report_acm.tex (ACM, submitted), acl202X.tex (ACL), sections/, references.bib
└── docs/                         project_proposal, weekly_progress, final_checklist, slides,
                                  project_report_final.pdf
```

## Data

7 datasets (xsum, yelp, cmv, eli5, sci_gen, tldr, wp) × 7 sources that wrote T0 (Human + 6 LLMs)
× 7 paraphraser configurations (ChatGPT, PaLM2, DIPPER default/low/high, Pegasus full/slight),
each applied three times (T0 → T1 → T2 → T3).

Preprocessing cleans text (HTML entities, Unicode, quotes, whitespace), aligns complete T0–T3
chains for all paraphrasers, drops texts under 30 words, flags degenerate paraphrases
(`dipper(high)` outputs are largely unrelated to their source), splits the train files by key and
checks that train and paraphrased files share no documents. Output: 16,386 chains and 19,200
training texts; the baseline analyses a fixed sample of 100 Human documents per domain.
See [data/processed/README.md](data/processed/README.md).

## Concepts and notation

Everything below is used in the Results section, the paper and the dashboard. Definitions here
match the code; the file that implements each one is named alongside it.

### The corpus, and how a document moves through it

| Term | Definition |
|---|---|
| **Chain** | One document followed through three rounds of the *same* paraphraser: T0 → T1 → T2 → T3. Identified by a key such as `xsum-3981`. The corpus holds 16,386 chains. |
| **Generation (T0–T3)** | T0 is the original text; T*k* is the text after *k* successive paraphrases. Each round rewrites the **previous round's output**, not the original, so T3 has been through three rewrites and may have drifted a long way from T0. |
| **Source** | Who wrote T0: `Human` or one of six model families (`OpenAI`, `LLAMA`, `PaLM`, `Tsinghua`, `BigScience`, `Eleuther-AI`). This is a *provenance* label — one bucket for all human writers — not an individual author's identity. |
| **Paraphraser** | The system doing the rewriting: ChatGPT, PaLM2, DIPPER (default / low / high diversity), Pegasus (full / slight), plus a WordNet synonym-swap baseline. A *setting* is one configuration of one model, so DIPPER and DIPPER (low) are two settings of one model. |
| **Domain** | The genre a document comes from: `xsum` news, `yelp` reviews, `cmv` opinion, `eli5` QA, `sci_gen` science, `tldr` summaries, `wp` stories. |
| **Degenerate** | `dipper(high)` returns text largely unrelated to its input (only 4% of named entities survive). It is a property of the released corpus, not of our pipeline; we exclude it from the analysis and say so wherever a count would otherwise include it. |

### The one scale: retention

Style, meaning, entities and authorship are measured in completely different units — a Jaccard
overlap, a cosine, an F1. To compare them, each is divided by what that same measure gives for a
document the author never wrote. That turns every measure into the same 0-to-1 scale.

```
normalised distance   nd = d(Tk, T0) / d(unrelated T0 from the same domain, T0)
retention             R  = 1 − mean(nd)          averaged over 5 random unrelated partners
```

| Value | Reading |
|---|---|
| **R = 1** | Unchanged — the paraphrase is identical to the original on this feature. |
| **R = 0** | As different from the original as a text **by another author in the same domain**. The feature carries no trace of the original. |
| **R < 0** | Pushed *past* that point: further from the original than an unrelated document is. The feature has not merely been lost, it has been driven somewhere else. This is the observation the replacement argument rests on. |

Implemented in [src/run_rq1.py](src/run_rq1.py); the unrelated-partner normalisation is what makes
"style decays faster than meaning" a statement about *rates* rather than about incommensurable units.

### Feature families

Style is not one thing, so it is measured in ten families — nine of style plus meaning — each with
the distance appropriate to its data type ([src/features/profiles.py](src/features/profiles.py)).

| Family | What it captures | Compared with |
|---|---|---|
| **Word choice** | Which content words appear at all | Jaccard on word types |
| **Function words** | Rate profile over a fixed function-word list — the classic authorship signal | Jensen–Shannon |
| **Punctuation** | The mix of punctuation marks | Jensen–Shannon |
| **Lexical richness** | MATTR (moving-average type–token ratio), average word length | z-scored distance |
| **Sentence shape** | Mean and standard deviation of sentence length | z-scored distance |
| **POS profile** | Part-of-speech mix | Jensen–Shannon |
| **Dependency labels** | Mix of syntactic relations | Jensen–Shannon |
| **Tree depth** | Mean/max dependency-tree depth, mean dependency distance | z-scored distance |
| **Readability** | Flesch–Kincaid grade level | z-scored distance |
| **Meaning (SBERT)** | Sentence-embedding similarity — what the text *says* | Cosine |

Three groupings are used throughout:

- **Lexical skin** — Word choice, Function words, Punctuation, Lexical richness. The surface wording.
- **Syntactic skeleton** — Sentence shape, POS profile, Dependency labels, Tree depth, Readability. The structure underneath. The intuition we test (and reject) is that the skeleton should be more durable than the skin.
- **Style** — all nine non-meaning families. *Meaning* is always reported separately, because the whole question is whether it behaves differently.

### Timing: how front-loaded is the loss?

```
share of loss at T1 = (1 − R(T1)) / (1 − R(T3))
```

The fraction of the whole three-round loss that has already happened after **one** paraphrase. 100%
means the first pass did all the damage and rounds two and three changed nothing. Across style
families this runs 82–92% for ChatGPT, which is why the point of no return turns out to be T1 rather
than T3.

### Attribution

| Term | Definition |
|---|---|
| **Attribution model** | Character 2–4-gram TF-IDF with logistic regression, plus a stylometric-feature variant. Trained **only** on un-paraphrased train files, which share no document key with any chain ([src/attribution/train_classifier.py](src/attribution/train_classifier.py)). |
| **Task** | `source7` — 7-way, who wrote T0 (chance 1/7 = 0.14). `human_vs_ai` — the binary detector question. |
| **macro-F1** | F1 averaged equally across classes, so a large class cannot carry the score. |
| **Attribution retention A** | `A = (F1_Tk − chance) / (F1_T0 − chance)`. Deliberately the same reading as R: **1 = as attributable as the original, 0 = indistinguishable from chance.** |
| **Point of no return** | The first generation where `A < 0.5` — the round at which more than half of the above-chance signal is gone. The 0.5 is a choice, so the full curve is reported alongside it. |

### Erasure or replacement — the distinction the whole paper turns on

A falling attribution curve is consistent with two different things, and they have opposite
consequences for anyone building a detector.

- **Erasure** — the author's signal is destroyed and nothing coherent takes its place. The text becomes unattributable, and a model that can say so will say so.
- **Replacement (overwriting)** — the author's signal is replaced by the paraphraser's own style. The text is not unattributable; it is confidently attributed to **someone else**.

Three constructs separate them:

| Term | Definition |
|---|---|
| **Open-set attribution / reject option** | The classifier may answer "unknown" when its confidence falls below a threshold. Rising rejection indicates erasure; *flat* rejection with a shifted prediction indicates replacement ([src/attribution/open_set.py](src/attribution/open_set.py)). |
| **Self-paraphrase control** | Paraphrasing text that the paraphraser's own model family wrote. If attribution of that text *improves* while every other author's collapses, the process must be adding style rather than removing it — an erasure process cannot make one particular author easier to recognise. |
| **Attraction** | The share of texts attributed to the paraphraser's own model after rewriting, against the same share on the originals. |

### The paraphraser's fingerprint (RQ3)

| Term | Definition |
|---|---|
| **Fingerprint** | Whether the *paraphraser* can be named from style features alone — 6 classes, chance 1/6 ≈ 17%. The mirror image of RQ2: as the author becomes unrecognisable, the rewriter becomes recognisable. |
| **Leave-one-domain-out** | Train on six domains, test on the seventh. Accuracy that survives this cannot be coming from topic or vocabulary peculiar to a genre ([src/attribution/paraphraser_id_cross_domain.py](src/attribution/paraphraser_id_cross_domain.py)). |
| **Document-level split** | All 18 texts of one document (6 paraphrasers × 3 generations) stay on the same side of a train/test split, so the classifier can never recognise a *document* it has already seen. |

### Named entities

Entity retention asks the strict version of "is the content still there". SBERT is forgiving — swap
*1991* for *the early nineties* and the cosine barely moves — whereas an entity either survives
verbatim or it does not.

- **Recall** — the share of T0's named entities still present at T*k*. The headline content measure.
- **Precision** — the share of T*k*'s entities that were in T0, i.e. how much the paraphraser invented.
- **Jaccard** — overlap of the two entity sets.

Matching is **exact**, so a reworded entity (*24 july 1991* vs. *july 24, 1991*) counts as lost and
every figure is a lower bound on content survival ([src/features/entity_features.py](src/features/entity_features.py)).


## Results

| Path | Contents |
|---|---|
| `experiments/baseline_results/paraphraser_comparison.csv` | BLEU-4, ROUGE-L, BERTScore (raw, rescaled), SBERT; every paraphraser × T0–T3 |
| `experiments/baseline_results/domain_comparison.csv` | Same, per domain |
| `experiments/stylometry_results/feature_comparison.csv` | Stylometric features; every paraphraser × T0–T3 |
| `figures/decay_curves/paraphraser_trajectories.png` | Wording kept vs. meaning kept, T0 → T3, all paraphrasers |
| `figures/decay_curves/<paraphraser>/` | Decay curve, feature evolution, heatmap, semantic vs. stylistic, `linguistic_delta.png` (RQ1) |
| `experiments/stylometry_results/rq1/` | RQ1: retention per feature family (with CIs), decay ranking, statistical tests, feature shifts |
| `figures/decay_curves/retention_heatmap.png` | RQ1: retention at T3, feature family × paraphraser |
| `experiments/baseline_results/sbert_chunking_effect.csv` | SBERT before (truncated at 256 word pieces) and after chunked encoding |
| `experiments/attribution_results/` | RQ2: tuning, macro-F1 decay, point of no return, confusion matrices, attraction to the paraphraser's own model |
| `figures/attribution_charts/` | RQ2: attribution decay, Human-vs-AI decay, confusion matrices, per-source recall |
| `experiments/attribution_results/retention_by_source.csv`, `self_paraphrase.csv` | RQ2 follow-up: decay per true source; does a model's own paraphrase protect its own text? |
| `experiments/attribution_results/open_set.csv` | RQ2 follow-up: attribution with a reject option (is the pull to OpenAI a forced choice?) |
| `experiments/attribution_results/paraphraser_id/` | RQ3: accuracy by feature set and generation, per-class recall, confusion, 10 repeated splits, `cross_domain.csv` |
| `experiments/stylometry_results/entity_retention.csv` | Named-entity recall/precision vs. T0 at T1–T3, per paraphraser |
| `figures/decay_curves/synthesis.png`, `synthesis_column.png` | The whole audit on one axis: what is lost (A) vs. what takes its place (B) |
| `figures/tsne_plots/` | Identity trajectory (t-SNE and PCA) with `identity_trajectory_metrics.csv` |

**RQ1 — style vs. content.** Style is replaced long before meaning, and almost all of it in one
pass. At T3 every style family sits near an unrelated author's level while 86% of the meaning
remains; 82–92% of each family's three-round loss happens at T1; and the syntactic skeleton goes as
fast as the lexical skin (ChatGPT 0.14 vs. 0.15). Named entities decay on the same schedule
(0.66 → 0.63 → 0.61 for ChatGPT, 87% of the loss at T1) but nothing like as far, settling at 0.61
where every style family falls to 0.34 or below.

**RQ2 — the point of no return.** Attribution models trained on un-paraphrased text (macro-F1 0.73
on originals, chance 0.14) keep only 22% of their above-chance signal after one ChatGPT pass, so
the point of no return is **T1** for ChatGPT and DIPPER, T2 for PaLM2, and beyond T3 only for
paraphrasers that leave most sentences untouched. Human writers who paraphrase their own work lose
the Human label (0.63 → 0.41 after one pass).

**RQ3 — the paraphraser's fingerprint.** A classifier names the paraphraser from style alone in
57.5% of texts (chance 17%), 53.1% in a domain it has never seen (leave-one-domain-out), and the
signature *strengthens* with each round (53% → 61%).

**Erasure or replacement?** Four tests agree that identity is overwritten, not deleted: several
features are pushed *past* an unrelated document (R < 0); 61% of human texts are attributed to
OpenAI after three ChatGPT rounds; an open-set model allowed to answer "unknown" declines the
option (rejection stays at 10%, as on originals) and raises its OpenAI share; and OpenAI-written
text becomes *more* attributable under ChatGPT paraphrasing (recall 0.86 → 0.94) while every other
author collapses to 0.13. ChatGPT produces *confident misattribution*; DIPPER produces *genuine
erasure* (rejection 0.09 → 0.20) — two failure modes, not one.

See [experiments/README.md](experiments/README.md) and [docs/weekly_progress.md](docs/weekly_progress.md).

## Paper

`paper/report_acm.tex` is the final report in the **ACM proceedings template** (`acmart`, sigconf),
as the course requires: 9 pages, with the sections the course asks for (Problem Description,
Background with 22 reviewed conference papers, Dataset, Methodology, Result Analysis, Conclusion and
Discussion, Future Directions), followed by Limitations and Ethical Considerations. It includes
`sections/*.tex` and reads figures from `../figures/`.

```bash
cd paper
pdflatex report_acm && bibtex report_acm && pdflatex report_acm && pdflatex report_acm
```

A compiled copy is at [docs/project_report_final.pdf](docs/project_report_final.pdf). For Overleaf,
upload [docs/overleaf_report_acm.zip](docs/overleaf_report_acm.zip) as a new project (it keeps the
`paper/` and `figures/` layout) and set `paper/report_acm.tex` as the main document.

`paper/acl202X.tex` builds the same sections in the official ACL two-column format (`acl.sty` and
`acl_natbib.bst` are committed alongside it); at ACL's larger type it runs to 12 pages.

`paper/project_report.tex` is the earlier single-file Update-1 report, kept for reference.

## Dashboard

```bash
.venv/bin/python -m streamlit run streamlit_app/app.py
```

Five tabs. **Style drift (live)** measures a single document on demand: pick a domain, source,
paraphraser and document, and the app shows its T0–T3 texts with a word-level diff, wording vs.
meaning kept, the five stylometric features, and the ten RQ1 feature families on the retention
scale. **RQ1 / RQ2 / RQ3** show the corpus-level results from `experiments/`, and **The paradox**
collects the synthesis. SBERT and spaCy are loaded lazily, so the app starts without them and
explains what to install if a panel needs them.
