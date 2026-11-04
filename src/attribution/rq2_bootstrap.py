"""
rq2_bootstrap.py
95% bootstrap CIs for the RQ2 attribution retention A (7-way, source attribution): chains are
resampled by (domain, key) with all their generations, macro-F1 is recomputed from the saved
predictions, and A = (F1_Tk - chance) / (F1_T0 - chance) with chance = 1/7.

Output: experiments/attribution_results/retention_ci.csv
Usage (repository root):  python -m src.attribution.rq2_bootstrap
"""

import os

import numpy as np
import pandas as pd
from sklearn.metrics import f1_score

from src.utils.config import ATTRIBUTION_DIR, SEED

N_BOOT = 200
PARAPHRASERS = ["chatgpt", "palm", "dipper", "dipper(low)", "pegasus(full)", "pegasus(slight)"]


def _macro_f1(true, pred, classes, w=None):
    """Macro-F1 from integer-coded labels; w are row weights (bootstrap multiplicities)."""
    k = len(classes)
    hit = true == pred
    tp = np.bincount(true[hit], weights=None if w is None else w[hit], minlength=k)
    pc = np.bincount(pred, weights=w, minlength=k)
    tc = np.bincount(true, weights=w, minlength=k)
    return np.mean(2 * tp / np.maximum(pc + tc, 1e-9))


def run(model="char_tfidf_lr"):
    p = pd.read_parquet(os.path.join(ATTRIBUTION_DIR, f"predictions_{model}.parquet"))
    p = p[p.task == "source7"]
    classes = np.array(sorted(p.true.unique()))
    chance = 1 / len(classes)
    p["doc"] = p.domain + "/" + p.key
    docs = p.doc.unique()
    doc_id = {d: i for i, d in enumerate(docs)}
    p["d"] = p.doc.map(doc_id)

    groups = {("original", "T0"): p[p.generation == "T0"]}
    for par in PARAPHRASERS:
        for g in ["T1", "T2", "T3"]:
            groups[(par, g)] = p[(p.paraphraser == par) & (p.generation == g)]
    # per group: coded labels and the document of each row; a resample is a weight per document
    stats = {k: (np.searchsorted(classes, d.true.values), np.searchsorted(classes, d.pred.values),
                 d.d.values) for k, d in groups.items()}

    rng = np.random.default_rng(SEED)
    boots = {k: [] for k in groups}
    for _ in range(N_BOOT):
        w = np.bincount(rng.integers(0, len(docs), len(docs)), minlength=len(docs))
        for k, (t, pr, idx) in stats.items():
            boots[k].append(_macro_f1(t, pr, classes, w[idx].astype(float)))
    f1_0 = np.array(boots[("original", "T0")])
    rows = []
    for par in PARAPHRASERS:
        for g in ["T1", "T2", "T3"]:
            f = np.array(boots[(par, g)])
            a = (f - chance) / (f1_0 - chance)
            est = (_macro_f1(*stats[(par, g)][:2], classes) - chance) / (
                _macro_f1(*stats[("original", "T0")][:2], classes) - chance)
            rows.append(dict(model=model, paraphraser=par, generation=g, A=est,
                             A_lo=np.percentile(a, 2.5), A_hi=np.percentile(a, 97.5)))
    f0 = _macro_f1(*stats[("original", "T0")][:2], classes)
    print(f"{model}: T0 macro-F1 {f0:.3f} (95% CI {np.percentile(f1_0, 2.5):.3f}-"
          f"{np.percentile(f1_0, 97.5):.3f})")
    return pd.DataFrame(rows)


if __name__ == "__main__":
    out = pd.concat([run(m) for m in ["char_tfidf_lr", "stylometric_svm"]])
    out.to_csv(os.path.join(ATTRIBUTION_DIR, "retention_ci.csv"), index=False)
    print(out.round(3).to_string())
