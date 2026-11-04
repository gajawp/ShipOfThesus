"""
evaluate_decay.py  (RQ2)
Evaluate train-file attribution models on T0, T1, T2, T3 of the paraphrased files (no key in
common with the training data) for every paraphraser, and summarise the decay.

  attribution retention  A = (F1_Tk - chance) / (F1_T0 - chance)
      1 = as attributable as the original, 0 = chance. Same reading as RQ1's retention.
  point of no return     first generation with A < 0.5 (more than half of the
                         above-chance signal lost)
"""

import numpy as np
import pandas as pd
from sklearn.metrics import f1_score, recall_score

from src.attribution.train_classifier import TASKS
from src.utils.config import GENERATIONS, PARAPHRASERS, SEED


def predict_chains(name, feat, clfs, chains, paraphrasers=PARAPHRASERS, logger=None):
    """One row per text and task: key, source, domain, paraphraser, generation, true, pred.
    Each text is featurised once and scored by every task's classifier."""
    ids = chains[["key", "source", "domain"]]
    columns = [("original", "T0", "T0")] + [(p, g, f"{p}_{g}") for p in paraphrasers
                                           for g in GENERATIONS[1:]]
    frames = []
    for p, g, col in columns:
        X = feat.transform(chains[col])
        for task, clf in clfs.items():
            frames.append(ids.assign(model=name, task=task, paraphraser=p, generation=g,
                                     true=chains["source"].map(TASKS[task]).to_numpy(),
                                     pred=clf.predict(X)))
        if logger:
            logger.info(f"    {name}: scored {col}")
    return pd.concat(frames, ignore_index=True)


def chance_f1(y, classes, n_draws=20, seed=SEED):
    """Macro-F1 of a uniform random guesser on these labels."""
    rng = np.random.default_rng(seed)
    return float(np.mean([f1_score(y, rng.choice(classes, len(y)), average="macro")
                          for _ in range(n_draws)]))


def decay_table(preds, classes):
    """Macro-F1, accuracy and per-class recall for every paraphraser x generation."""
    t0 = preds[preds.generation == "T0"]
    chance = chance_f1(t0["true"].to_numpy(), classes)
    rows = []
    for p in [x for x in preds.paraphraser.unique() if x != "original"]:
        for g in GENERATIONS:
            part = t0 if g == "T0" else preds[(preds.paraphraser == p) & (preds.generation == g)]
            recall = recall_score(part["true"], part["pred"], labels=classes, average=None,
                                  zero_division=0)
            rows.append({"model": part["model"].iat[0], "task": part["task"].iat[0],
                         "paraphraser": p, "generation": g, "n": len(part),
                         "macro_f1": f1_score(part["true"], part["pred"], average="macro"),
                         "accuracy": float((part["true"] == part["pred"]).mean()),
                         "chance_f1": chance,
                         **{f"recall_{c}": r for c, r in zip(classes, recall)}})
    out = pd.DataFrame(rows)
    f1_t0 = out.loc[out.generation == "T0", "macro_f1"].iat[0]
    out["attribution_retention"] = (out["macro_f1"] - chance) / (f1_t0 - chance)
    return out


def point_of_no_return(decay, threshold=0.5):
    """First generation per model x task x paraphraser whose attribution retention < threshold."""
    rows = []
    for (m, t, p), part in decay.groupby(["model", "task", "paraphraser"], sort=False):
        below = part[part["attribution_retention"] < threshold]["generation"]
        r = part.set_index("generation")["attribution_retention"]
        rows.append({"model": m, "task": t, "paraphraser": p,
                     "point_of_no_return": below.iat[0] if len(below) else "beyond T3",
                     **{f"A_{g}": r[g] for g in GENERATIONS[1:]},
                     "share_of_loss_at_T1": (1 - r["T1"]) / (1 - r["T3"]) if r["T3"] < 1 else np.nan})
    return pd.DataFrame(rows)


def confusion(preds, paraphraser, generation, classes):
    """Row-normalised confusion matrix (true x predicted) for one paraphraser and generation."""
    part = preds[preds.generation == "T0"] if generation == "T0" else \
        preds[(preds.paraphraser == paraphraser) & (preds.generation == generation)]
    m = pd.crosstab(part["true"], part["pred"], normalize="index")
    return m.reindex(index=classes, columns=classes, fill_value=0.0)


def attraction(preds, own_label):
    """Share of texts NOT written by `own_label` that are attributed to it, per paraphraser x gen."""
    part = preds[preds["true"] != own_label]
    t0 = (part[part.generation == "T0"]["pred"] == own_label).mean()
    rows = [{"paraphraser": p, "generation": g,
             "share_predicted": t0 if g == "T0" else
             (part[(part.paraphraser == p) & (part.generation == g)]["pred"] == own_label).mean()}
            for p in [x for x in part.paraphraser.unique() if x != "original"] for g in GENERATIONS]
    return pd.DataFrame(rows).assign(label=own_label)
