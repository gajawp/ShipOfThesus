"""
paraphraser_id_cross_domain.py
RQ3 robustness: does the paraphraser fingerprint transfer to an unseen domain?

paraphraser_id.py splits by document, so train and test share the seven domains. A fingerprint
that only works within a domain would be a domain cue, not a paraphraser cue. Here the split is
by *domain*: train on six domains, test on the seventh (leave-one-domain-out), so the classifier
never sees the held-out domain's text during training. Documents belong to exactly one domain, so
the document-level constraint of paraphraser_id.py still holds.

Features are the style profile without length ("style (no length)"), identical to the main RQ3
result, and the models are the same two.

Outputs (experiments/attribution_results/paraphraser_id/):
  cross_domain.csv            accuracy and macro-F1 per held-out domain and model
  cross_domain_per_class.csv  per-paraphraser recall, pooled over the held-out folds

Usage (repository root):  python -m src.attribution.paraphraser_id_cross_domain
"""

import os

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score

from src.attribution.paraphraser_id import LABELS, OUT_DIR, load_profiles, models

META = ("doc", "domain", "paraphraser", "generation", "n_words")


def run():
    data = load_profiles()
    cols = [c for c in data.columns if c not in META]
    y = data["paraphraser"].to_numpy()
    chance = 1 / len(LABELS)
    domains = sorted(data["domain"].unique())
    print(f"{len(data):,} texts, {len(domains)} domains, {len(cols)} features; chance {chance:.3f}")

    rows, pooled = [], []
    for held in domains:
        te = (data["domain"] == held).to_numpy()
        for name, model in models().items():
            model.fit(data.loc[~te, cols], y[~te])
            pred = model.predict(data.loc[te, cols])
            acc = accuracy_score(y[te], pred)
            rows.append(dict(held_out_domain=held, model=name, n_test=int(te.sum()),
                             accuracy=acc, macro_f1=f1_score(y[te], pred, average="macro")))
            print(f"  {held:<9} {name:<20} acc {acc:.3f}  (chance {chance:.3f})")
            pooled.append(pd.DataFrame({"model": name, "true": y[te], "pred": pred}))

    res = pd.DataFrame(rows)
    res.to_csv(os.path.join(OUT_DIR, "cross_domain.csv"), index=False)

    pooled = pd.concat(pooled, ignore_index=True)
    per_class = (pooled.assign(ok=pooled.pred == pooled.true)
                 .groupby(["model", "true"]).ok.mean().rename("recall").reset_index()
                 .rename(columns={"true": "paraphraser"}))
    per_class.to_csv(os.path.join(OUT_DIR, "cross_domain_per_class.csv"), index=False)

    print("\nLeave-one-domain-out, pooled over folds:")
    print(res.groupby("model")[["accuracy", "macro_f1"]].agg(["mean", "std", "min", "max"]).round(3))
    print("\nPer paraphraser (recall, pooled):")
    print(per_class.pivot(index="paraphraser", columns="model", values="recall")
          .reindex(LABELS).round(3).to_string())
    return res, per_class


if __name__ == "__main__":
    run()
