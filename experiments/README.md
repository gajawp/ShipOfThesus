# Experiments

| Folder | Written by | Contents |
|---|---|---|
| `baseline_results/` | `python -m src.run_baseline --all` | Per paraphraser: `semantic_metrics.csv` (overall), `semantic_metrics_<domain>.csv`, `summary.json`, `all_generations.json`. Top level: `paraphraser_comparison.csv` (all paraphrasers × T0–T3) and `domain_comparison.csv` (× domain) |
| `stylometry_results/` | same | Per paraphraser: `stylometric_features.csv`. Top level: `feature_comparison.csv` |
| `stylometry_results/rq1/` | `python -m src.run_rq1` | RQ1 analysis (see below) |
| `attribution_results/` | `python -m src.run_rq2` | RQ2 attribution decay (see below); RQ3 paraphraser-ID results planned |
| `logs/` | `python -m src.data.preprocess` | `preprocess.log` (full DEBUG log; not committed) |
| `small_run/` | `--small` test runs | Same layout on 20 docs per domain; not committed |

Current results: 700 Human documents (100 per domain), 7 Ship of Theseus paraphrasers plus the
rule-based WordNet baseline. Metrics compare each T1–T3 with its T0. `dipper(high)` outputs are
largely unrelated to their source and are excluded from interpretation.

## RQ1 outputs (`stylometry_results/rq1/`)

Each document is compared with its own T0 for 10 feature families (`src/features/profiles.py`).
Distances are divided by the distance from T0 to unrelated same-domain documents, so
**retention = 1 − normalised distance**: 1 = unchanged, 0 = as different as another author's
document, < 0 = pushed beyond that.

| File | Contents |
|---|---|
| `retention.csv` | Retention per paraphraser × family × generation, 95% bootstrap CI |
| `retention_by_domain.csv` | Same, per domain |
| `decay_ranking.csv` | Families ordered by T1 retention ("replaced first"), share of the T0→T3 loss at T1 |
| `style_vs_meaning_tests.csv` | Paired Wilcoxon, style distance > meaning distance (Holm-corrected, rank-biserial r) |
| `progression_tests.csv` | Paired Wilcoxon, distance(T2) > distance(T1), distance(T3) > distance(T2) |
| `feature_shifts.csv` | Direction of change T0 → T3 per scalar feature (means, Cohen's d_z, Holm p) |
| `unrelated_baseline.csv` | The unrelated-document distance per domain × family |
| `normalised_distances.parquet` | Per-document normalised distances behind all of the above |
| `text_profiles.parquet`, `sbert_embeddings.npy` | Caches (not committed) |

## SBERT chunking (`baseline_results/sbert_chunking_effect.csv`)

all-MiniLM-L6-v2 reads at most 256 word pieces, which truncated 43% of the sampled originals. SBERT now
embeds long texts as the token-weighted mean of whole-sentence chunks. The file compares SBERT to T0
before and after, per paraphraser, domain and generation. Only SBERT changed (+0.01–0.02 at T3,
stories +0.04); BLEU, ROUGE-L, BERTScore and every style family are identical.

## RQ2 outputs (`attribution_results/`)

Two attribution models (`src/attribution/train_classifier.py`: stylometric SVM, character 2–4-gram
logistic regression) are trained on the train files (key-level train/val split, C tuned on val) and
scored on every T0–T3 text of the 16,386 chains, for two tasks: 7-way source and Human vs. AI.
**Attribution retention** A = (F1_Tk − chance) / (F1_T0 − chance); the **point of no return** is the
first generation with A < 0.5.

| File | Contents |
|---|---|
| `tuning.csv` | Validation macro-F1 for every C; the chosen C per model and task |
| `decay.csv` | Macro-F1, accuracy, per-class recall and A per model × task × paraphraser × generation |
| `point_of_no_return.csv` | A at T1–T3, point of no return, share of the T0→T3 loss at T1 |
| `decay_by_domain.csv` | 7-way macro-F1 per domain at T0 and T3 |
| `confusion.csv` | Row-normalised confusion matrices: originals, ChatGPT T3, PaLM2 T3 |
| `attraction.csv` | Share of other sources' texts attributed to OpenAI / PaLM, per paraphraser × generation |
| `predictions_<model>.parquet` | One prediction per text, model and task (≈720k rows); `models/` (fitted models) is a cache, not committed |
