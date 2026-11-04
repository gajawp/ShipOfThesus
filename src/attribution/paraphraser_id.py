"""
paraphraser_id.py
RQ3, initial result: can the paraphraser be named from the text alone?

Six paraphrasers (ChatGPT, PaLM2, DIPPER, DIPPER-low, Pegasus-full, Pegasus-slight; DIPPER-high
is excluded) x T1-T3 outputs for N_DOCS documents. Every text is profiled with the RQ1 feature
code (src/features/profiles.py). The split is by document key: all 18 texts of one document
(6 paraphrasers x 3 generations) are in train or in test, never both, so a classifier cannot
recognise a document, only a paraphraser.

Feature sets (columns of the profile table):
  length only         n_words
  lexical diversity   MATTR, average word length
  lexical + function  + function-word and punctuation rates
  syntax              POS shares, dependency labels, tree depth, sentence shape, readability
  style (no length)   everything except n_words
  style + length      everything

Outputs (experiments/attribution_results/paraphraser_id/):
  profiles.parquet         cache (one row per text)
  accuracy_by_features.csv test accuracy / macro-F1 per feature set and model
  accuracy_by_generation.csv, per_class.csv, confusion.csv  for the best style-only model
Figure: figures/attribution_charts/paraphraser_confusion.png

Usage (repository root):  python -m src.attribution.paraphraser_id        # ~12 min first run
"""

import os

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, confusion_matrix
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from src.data.load_data import load_chains
from src.features.profiles import text_profiles
from src.utils.config import (EXPERIMENTS_DIR, ATTRIBUTION_FIG_DIR, PARAPHRASERS,
                              EXCLUDED_PARAPHRASERS, GENERATIONS, SEED)

OUT_DIR = os.path.join(EXPERIMENTS_DIR, "attribution_results", "paraphraser_id")
LABELS = [p for p in PARAPHRASERS if p not in EXCLUDED_PARAPHRASERS]
N_DOCS = 1200
TEST_SIZE = 0.25
DISPLAY = {"chatgpt": "ChatGPT", "palm": "PaLM2", "dipper": "DIPPER", "dipper(low)": "DIPPER-low",
           "pegasus(full)": "Pegasus-full", "pegasus(slight)": "Pegasus-slight"}


def sample_texts():
    """One row per (document, paraphraser, generation); documents complete for all paraphrasers."""
    chains = load_chains()
    cols = [f"{p}_{g}" for p in LABELS for g in GENERATIONS[1:]]
    chains = chains.dropna(subset=cols)
    chains = chains[chains[cols].apply(lambda c: c.str.split().str.len() >= 30).all(axis=1)]
    chains = chains.sample(min(N_DOCS, len(chains)), random_state=SEED)
    chains = chains.reset_index(drop=True)
    rows = []
    for p in LABELS:
        for g in GENERATIONS[1:]:
            rows.append(pd.DataFrame({"doc": chains.index, "domain": chains["domain"],
                                      "paraphraser": p, "generation": g,
                                      "text": chains[f"{p}_{g}"].values}))
    return pd.concat(rows, ignore_index=True)


def load_profiles(refresh=False):
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, "profiles.parquet")
    if os.path.exists(path) and not refresh:
        return pd.read_parquet(path)
    texts = sample_texts()
    prof = text_profiles(texts["text"].tolist())
    meta = texts.drop(columns="text").reset_index(drop=True)
    out = pd.concat([meta, prof.reset_index(drop=True)], axis=1)
    out.to_parquet(path, index=False)
    return out


def feature_sets(cols):
    fw = [c for c in cols if c.startswith(("fw_", "punct_"))]
    syn = [c for c in cols if c.startswith(("pos_", "dep_"))] + [
        "mean_tree_depth", "max_tree_depth", "mean_dep_distance", "mean_sentence_length",
        "sentence_length_std", "fk_grade"]
    lex = ["mattr", "avg_word_length"]
    return {"length only": ["n_words"],
            "lexical diversity": lex,
            "lexical + function words": lex + fw,
            "syntax": syn,
            "style (no length)": [c for c in cols if c != "n_words"],
            "style + length": list(cols)}


def models():
    return {"logistic regression": make_pipeline(StandardScaler(),
                                                 LogisticRegression(C=0.3, max_iter=3000)),
            "gradient boosting": HistGradientBoostingClassifier(max_iter=250, learning_rate=0.08,
                                                                random_state=SEED)}


def run(refresh=False):
    data = load_profiles(refresh)
    feat_cols = [c for c in data.columns if c not in ("doc", "domain", "paraphraser", "generation")]
    tr, te = next(GroupShuffleSplit(1, test_size=TEST_SIZE, random_state=SEED)
                  .split(data, groups=data["doc"]))
    assert not set(data.doc[tr]) & set(data.doc[te])
    y = data["paraphraser"].values
    print(f"{len(data):,} texts, {data.doc.nunique()} documents; train {len(tr):,} / test {len(te):,};"
          f" chance = {1 / len(LABELS):.3f}")

    rows, best = [], None
    for fs_name, cols in feature_sets(feat_cols).items():
        for m_name, model in models().items():
            model.fit(data.loc[tr, cols], y[tr])
            pred = model.predict(data.loc[te, cols])
            acc, f1 = accuracy_score(y[te], pred), f1_score(y[te], pred, average="macro")
            rows.append(dict(features=fs_name, model=m_name, n_features=len(cols),
                             accuracy=acc, macro_f1=f1))
            print(f"  {fs_name:26s} {m_name:20s} acc {acc:.3f}  F1 {f1:.3f}")
            if fs_name == "style (no length)" and (best is None or acc > best[0]):
                best = (acc, m_name, pred)
    res = pd.DataFrame(rows)
    res.to_csv(os.path.join(OUT_DIR, "accuracy_by_features.csv"), index=False)

    acc, m_name, pred = best
    test = data.loc[te].assign(pred=pred)
    by_gen = (test.assign(ok=test.pred == test.paraphraser).groupby("generation").ok.mean()
              .rename("accuracy").reset_index())
    by_gen.to_csv(os.path.join(OUT_DIR, "accuracy_by_generation.csv"), index=False)
    f1s = f1_score(test.paraphraser, test.pred, labels=LABELS, average=None)
    recall = (test.assign(ok=test.pred == test.paraphraser).groupby("paraphraser").ok.mean()
              .reindex(LABELS))
    pd.DataFrame({"paraphraser": LABELS, "recall": recall.values, "f1": f1s}).to_csv(
        os.path.join(OUT_DIR, "per_class.csv"), index=False)
    cm = confusion_matrix(test.paraphraser, test.pred, labels=LABELS, normalize="true")
    pd.DataFrame(cm, index=LABELS, columns=LABELS).to_csv(os.path.join(OUT_DIR, "confusion.csv"))

    os.makedirs(ATTRIBUTION_FIG_DIR, exist_ok=True)
    fig, ax = plt.subplots(figsize=(6.2, 5.2))
    im = ax.imshow(cm, cmap="Blues", vmin=0, vmax=1)
    names = [DISPLAY[l] for l in LABELS]
    ax.set_xticks(range(len(LABELS)), names, rotation=40, ha="right")
    ax.set_yticks(range(len(LABELS)), names)
    for i in range(len(LABELS)):
        for j in range(len(LABELS)):
            ax.text(j, i, f"{cm[i, j]:.2f}", ha="center", va="center", fontsize=8,
                    color="white" if cm[i, j] > .5 else "black")
    ax.set_xlabel("Predicted paraphraser"); ax.set_ylabel("True paraphraser")
    ax.set_title(f"Paraphraser fingerprint (style features only)\n"
                 f"{m_name}: accuracy {acc:.2f} vs. chance {1 / len(LABELS):.2f}")
    fig.tight_layout()
    fig.savefig(os.path.join(ATTRIBUTION_FIG_DIR, "paraphraser_confusion.png"), dpi=160)
    plt.close(fig)
    fam = {"chatgpt": "ChatGPT", "palm": "PaLM2", "dipper": "DIPPER", "dipper(low)": "DIPPER",
           "pegasus(full)": "Pegasus", "pegasus(slight)": "Pegasus"}
    test["fam_true"], test["fam_pred"] = test.paraphraser.map(fam), test.pred.map(fam)
    fam_acc = (test.fam_true == test.fam_pred).mean()
    print(f"model-family accuracy (4 families, majority baseline 0.333): {fam_acc:.3f}")
    pd.Series({"family_accuracy": fam_acc}).to_csv(os.path.join(OUT_DIR, "family_accuracy.csv"))
    return res, by_gen, pd.read_csv(os.path.join(OUT_DIR, "per_class.csv")), cm


if __name__ == "__main__":
    res, by_gen, per_class, cm = run()
    print(by_gen.round(3).to_string()); print(per_class.round(3).to_string())
