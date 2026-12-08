# Weekly progress

## Weeks 1–2: Data ingestion
- Downloaded the Ship of Theseus corpus: 7 datasets × (paraphrased + train) CSVs → `data/raw/`.
- Verified the schema: `source, key, text, version_name`; 7 sources, 7 paraphraser
  configurations × T1–T3.
- Loaded the data, displayed T0 → T3 for a document and computed SBERT similarity
  (`notebooks/01_data_exploration.ipynb`).

## Weeks 3–4: Preprocessing and baseline similarity
- **Preprocessing** (`src/data/preprocess.py`) for all 7 datasets and sources: text cleaning,
  T0–T3 chain alignment (complete chains for all 7 paraphrasers), 30-word filter, sanity checks,
  key-level train/val split of the train files, leakage check (paraphrased and train files share
  no keys). Output: 16,386 chains and 19,200 training texts.
- **Data issue found:** `dipper(high)` chains are largely unrelated to their source (54–95% of T1
  outputs share <10% of words with T0 in 5 of 7 domains); excluded from interpretation.
- **Baseline** (`src/run_baseline.py --all`) on 700 Human documents (100 per domain): BLEU-4,
  ROUGE-L, BERTScore (raw and rescaled), SBERT; five stylometric features; per-paraphraser and
  cross-paraphraser figures.
- **Initial observations:**
  - Wording is replaced far faster than meaning: ChatGPT T0→T3 loses 86% of BLEU but 12% of SBERT.
  - Most of the loss happens at T1 for ChatGPT and PaLM2 (80% of the SBERT loss); DIPPER and
    WordNet lose meaning more gradually.
  - The rule-based WordNet baseline keeps more wording but less meaning than LLM paraphrasers.
  - Science/summary/news text keeps the most meaning; stories and opinions the least.
  - Each paraphraser shifts style in its own direction (ChatGPT: longer words, fewer function
    words; DIPPER: the reverse; Pegasus-full: shorter sentences), an early sign for RQ3.
- Report updated (`paper/`); repository reorganised into the course structure.

## Weeks 5–6: Stylometric features
- Five stylometric features (TTR, function-word ratio, sentence length, punctuation density,
  word length) across T0–T3 for every paraphraser; decay plots per paraphraser.

## Weeks 7–8: Syntactic features and RQ1
- **Syntactic features** (`src/features/syntactic_features.py`, spaCy `en_core_web_sm`): Universal
  POS distribution, dependency-label distribution, tree depth, dependency distance,
  Flesch–Kincaid grade.
- **New lexical features:** MATTR (length-robust TTR), sentence-length standard deviation,
  function-word and punctuation profiles.
- **Per-document decay analysis** (`src/run_rq1.py`): 10 feature families compared with each
  document's own T0; distances normalised by the distance to unrelated same-domain documents,
  giving retention (1 = unchanged, 0 = another author). 95% bootstrap CIs, paired Wilcoxon tests
  with Holm correction, rank-biserial effect sizes.
- **Preliminary RQ1 answer:**
  - Style is replaced long before meaning: for every LLM paraphraser, meaning is the most retained
    family (ChatGPT T3: meaning 0.85 vs. style ≤ 0.34); in 61/63 tests at T1 the style change is
    significantly larger than the meaning change (exceptions: two WordNet families).
  - The syntactic skeleton goes as fast as the lexical skin (ChatGPT 0.14 vs. 0.15; PaLM2 0.30 vs.
    0.33); Pegasus-full restructures most (syntactic retention −0.53).
  - 82–92% of each style family's loss happens at T1 for ChatGPT and PaLM2; conservative
    settings and WordNet decay more gradually.
  - Several features are overwritten, not just erased (retention < 0): ChatGPT raises the reading
    grade 9.8 → 12.4 and word length 4.68 → 5.21; DIPPER moves the other way, a lead for RQ3.
  - MATTR confirms ChatGPT's vocabulary diversification is real, not a length artefact.
- Figures: `figures/decay_curves/<paraphraser>/linguistic_delta.png`,
  `figures/decay_curves/retention_heatmap.png`. Paper section "RQ1: Which Planks Are Replaced
  First?" added.

## Weeks 9–10: Update 2 (RQ2)
- **SBERT fix:** long texts are embedded in sentence chunks (43% of originals were truncated at 256
  word pieces). SBERT at T3 rises by 0.01–0.02 (ChatGPT stories 0.817 → 0.861); all other metrics and
  the RQ1 conclusions are unchanged (`experiments/baseline_results/sbert_chunking_effect.csv`).
- **Reproducibility fix:** the WordNet baseline chose synonyms from an unordered set, so its chains
  changed between runs; candidates are now sorted.
- **Entity audit** (`notebooks/06_pos_ner_audit.ipynb`): one ChatGPT pass keeps 63% of named entities
  (precision 0.77); rewriting 100% vs. 25% of sentences costs recall 0.89 → 0.56 but precision only
  0.97 → 0.85.
- **RQ2 attribution decay** (`src/run_rq2.py`): stylometric SVM and character n-gram models trained on
  the train files (val macro-F1 0.67 / 0.74), tested on all 16,386 chains (≈360k texts).
  - Originals: macro-F1 0.65 / 0.73 (chance 0.14). One ChatGPT pass: 0.28 / 0.27, i.e. 22–27% of the
    above-chance signal left. Point of no return: T1 for ChatGPT and DIPPER, T2 for PaLM2,
    beyond T3 for Pegasus (slight). 75–90% of the loss happens at T1.
  - Human vs. AI: human texts still labelled Human fall 0.63 → 0.41 (ChatGPT T1) / 0.30 (PaLM2 T1).
  - Error analysis: after three ChatGPT rounds 61% of human texts and 64% of all non-OpenAI texts are
    attributed to OpenAI (3% on originals): identity is replaced, not just erased (lead for RQ3).
- Report restructured into Problem, Background, Dataset, Methodology, Result Analysis, Final stage
  plan (6 pages); slides `docs/progress_update2.pptx`; notebook `07_update2_attribution.ipynb`.

## Weeks 11–12: RQ3 and the erasure-vs-replacement question
- **Paraphraser fingerprint** (`src/attribution/paraphraser_id.py`): 1,200 documents × 6
  paraphrasers × T1–T3 (21,600 texts), 280 style features, document-level split. Gradient boosting
  57.5% accuracy (macro-F1 0.56) vs. 17% chance; 57.1% mean over ten splits (s.d. 0.6). Four model
  families: 70% vs. a 33% majority baseline. Accuracy rises with the round (53% → 59% → 61%).
  Feature ablation: length alone 20%, lexical diversity 31%, syntax 50%, lexical + function words
  53%, all style 57.5%.
- **Cross-domain transfer** (`paraphraser_id_cross_domain.py`, new): leave-one-domain-out gives
  53.1% on a domain never seen in training, only 3.5 points below the same model's within-domain
  56.6% and over three times chance, in all seven domains (science hardest at 45–47%). The fingerprint is a
  paraphraser cue, not a domain cue.
- **Per-source decay and self-paraphrase** (`source_analysis.py`, new): under ChatGPT
  paraphrasing, recall on OpenAI-written text *rises* 0.86 → 0.94 (retention 1.12) while every
  other source falls to 0.13; under PaLM2, PaLM text holds at 0.65 (retention 0.96). An erasure
  process cannot make one particular author easier to recognise, so identity is **replaced**.
  Human-written text is the most fragile for five of six paraphrasers.
- **Open-set attribution** (`open_set.py`, new): with a reject option calibrated to refuse 10% of
  un-paraphrased validation texts, the rejection rate after ChatGPT paraphrasing stays at 9–10%
  (originals 8.7%), confidence barely moves (0.71 → 0.70), and the OpenAI share *rises* among
  accepted texts (0.63 → 0.66). The pull to OpenAI is not an artefact of forced choice. DIPPER
  behaves oppositely (rejection 0.09 → 0.20): two distinct failure modes — confident
  misattribution vs. genuine erasure.
- **Entity survival across the chain** (`src/features/entity_features.py`, new): extends the
  single-pass audit to T1–T3. ChatGPT keeps 0.66 → 0.63 → 0.61 of the original entities. The
  decay is front-loaded just as style is (87% of the loss at T1, against 82–92% for style); what
  differs is the level reached, not the timing.

## Weeks 13–14: Synthesis, dashboard and final paper
- **Synthesis figure** (`src/visualization/synthesis.py`, new): the whole audit on one axis —
  panel A (meaning, entities, style, authorship) falls, panel B (paraphraser fingerprint,
  attraction to the paraphraser's own model) rises. Wide and single-column variants.
- **Decay dashboard** (`streamlit_app/`): five tabs. "Style drift (live)" measures one chosen
  document on demand (word-level T0-vs-T3 diff, wording vs. meaning kept, stylometric features,
  and the ten RQ1 families computed live); the other tabs present RQ1, RQ2, RQ3 and the synthesis
  from `experiments/`. Heavy models load lazily.
- **Final paper**: converted from ACM `sigconf` to the **official ACL two-column format**
  (`paper/acl.sty`, `acl_natbib.bst`). Restructured into Introduction, Related Work, Dataset,
  Methodology, Results, Discussion, Conclusion, plus unnumbered Limitations and Ethical
  Considerations. 8 pages of content, no overfull boxes, all references and citations resolved;
  compiled copy at `docs/project_report_final.pdf`.
- **Code**: `src/features/semantic_features.py` implemented (cached SBERT embeddings per chain);
  no placeholder modules remain.

## Still open (future work)
- Fine-tuned RoBERTa attribution (Colab GPU) as a neural comparison for RQ2 — our claims about the
  point of no return hold for feature-based attribution.
- Fuzzy / embedding-based entity matching, to turn the exact-match entity recall from a lower
  bound into a point estimate.
- A fully open-world evaluation with held-out generators, beyond the single-threshold reject
  option used here.
