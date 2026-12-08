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
