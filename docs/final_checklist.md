# Final checklist

## What success looks like
- [x] Clear research questions explicitly answered with evidence (RQ1 §5.2, RQ2 §5.3–5.4, RQ3 §5.5)
- [x] Well-justified feature choices and evaluation metrics (similarity, lexical, syntactic, entity)
- [x] At least one strong visualisation per research question
      — RQ1: retention heatmap; RQ2: attribution decay; RQ3: fingerprint confusion + cross-domain;
      synthesis figure across all three
- [x] Reproducible code with a clean repository structure (no placeholder modules remain)
- [x] A coherent ACL-style paper with interpretable results (official ACL format, 8 pages)

## Weekly checkpoints
- [x] **Week 2:** data loads; T0 → T3 displayed for a document; one similarity metric computed
- [x] **Week 4:** baseline BLEU/ROUGE/BERTScore across T0–T3; initial observations documented
- [x] **Week 6:** at least five stylometric features extracted; one decay plot generated
- [x] **Week 8:** feature trends analysed; preliminary answers to RQ1 drafted
- [x] **Week 10:** authorship attribution model trained on T0 and evaluated on T1–T3
- [x] **Week 12:** all experiments complete; figures finalised
- [x] **Week 14:** paper polished, code reproducible, final submission ready

## Canonical workflow
- [x] Load and inspect the Ship of Theseus corpus
- [x] Compute baseline lexical and semantic similarity
- [x] Extract stylometric and syntactic features
- [x] Analyse decay across T0 → T3
- [x] Train attribution and paraphraser-identification models
- [x] Visualise identity drift (t-SNE + PCA trajectory with quantitative metrics; synthesis figure)
- [x] Write and refine the research paper

## Pitfalls to avoid
- [x] Training and testing on the same paraphrase level: train files and paraphrased files share
      no keys; RQ2 trains only on un-paraphrased text; RQ3 splits by document and by domain
- [x] Using BLEU as a semantic metric: BLEU/ROUGE reported as wording-kept only; meaning from
      BERTScore/SBERT, with exact-match entities as a strict content check
- [x] Over-interpreting t-SNE without quantitative support: every trajectory claim is computed in
      the full z-scored space (centroid distances, dispersion, machine share, silhouette) with
      bootstrap CIs; the 2-D plot is labelled a sketch (18% of variance)
- [x] Reporting accuracy without explanation: macro-F1 with retention rescaling, error analysis,
      open-set and per-source follow-ups
- [x] Missing a limitations section: unnumbered Limitations + Ethical Considerations in the paper

## RQ → required-method coverage
| RQ | Required | Where |
|---|---|---|
| RQ1 | ≥3 stylistic features | 10 feature families (lexical + syntactic), §5.2 |
| RQ1 | ≥1 semantic metric | BERTScore + SBERT (chunked), Table 1 |
| RQ1 | plot of relative decay rates | retention heatmap; synthesis figure |
| RQ2 | attribution trained only on un-paraphrased text | `src/run_rq2.py`, train files only |
| RQ2 | performance per Tn | Figure 3, Table 2, bootstrap CIs |
| RQ2 | where identity is lost | point of no return (first Tk with A < 0.5) |
| RQ2 | error analysis | confusion structure, open-set reject option, per-source decay |
| RQ3 | ≥2 paraphrasers compared | 6 settings, 4 model families |
| RQ3 | confusion matrix / clustering | Figure 5 + `paraphraser_id/confusion.csv` |
| RQ3 | which features differentiate | feature-set ablation (§5.5) |

## Final submission
- [x] All three research questions answered
- [x] Each figure referenced and explained in text (verified: no undefined references)
- [x] Code runs end-to-end from README
- [x] Results interpreted, not just reported (Discussion §6: erasure vs. replacement)
- [x] Limitations and future work included

## Defence deliverables (15-minute final defence)
- [x] **Final synthesis of decay (RQ1 + RQ2)** — `figures/decay_curves/synthesis.png`: meaning
      0.86 and entities 0.61 survive at T3 while style and authorship fall to 0.14 / 0.12
- [x] **Multi-modal audit: skeleton vs. skin** — syntactic retention 0.14 vs. lexical 0.15 for
      ChatGPT; the skeleton is *not* more stable than the vocabulary
- [x] **The decay dashboard** — `streamlit_app/app.py`, live T0-vs-T3 style-drift comparison
- [x] **Forensic conclusions: the paradox** — paper §6 and the dashboard's "The paradox" tab:
      identity is transferred, not dissolved
- [x] **Deliverables** — 8-page ACL paper (`paper/acl202X.tex`, PDF in `docs/`), code repository,
      identity-trajectory data (`figures/tsne_plots/identity_trajectory_metrics.csv`)
