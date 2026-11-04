"""
entity_plots.py
Pegasus coverage figure for the entity audit (slide 09): the same numbers as
notebooks/06_pos_ner_audit.ipynb, but with 95% bootstrap intervals of the mean instead of +-1 SD
(recall, precision and Jaccard are bounded by 1, so SD bars above 1.0 are not meaningful).
Reads the notebook's cache (data/processed/pos_ner/paired_all.pkl); saves
figures/pos_ner/pegasus_slight_vs_full_ci.png.

Usage (repository root):  python -m src.visualization.entity_plots
"""

import os

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src.utils.config import FIGURES_DIR, SEED

CACHE = os.path.join("data", "processed", "pos_ner", "paired_all.pkl")
N_BOOT = 2000


def entity_metrics(A, B):
    if not A:
        return np.nan, np.nan, np.nan
    inter = len(A & B)
    return inter / len(A | B), inter / len(A), (inter / len(B) if B else np.nan)


def bootstrap_ci(x, rng):
    x = x[~np.isnan(x)]
    means = x[rng.integers(0, len(x), (N_BOOT, len(x)))].mean(1)
    return x.mean(), np.percentile(means, [2.5, 97.5]), len(x)


def main():
    paired = pd.read_pickle(CACHE)
    rng = np.random.default_rng(SEED)
    names = {"jac": "Jaccard", "rec": "Recall\n(dropping)", "prec": "Precision\n(hallucination)"}
    fig, ax = plt.subplots(figsize=(7, 4.3))
    x, w = np.arange(3), 0.36
    for i, (s, colour, label) in enumerate([("pegasus_slight", "#4c9a6a", "pegasus(slight)"),
                                            ("pegasus_full", "#c0504d", "pegasus(full)")]):
        vals = np.array([entity_metrics(a, b) for a, b in zip(paired["ents_T0"], paired[f"ents_{s}"])])
        stats = [bootstrap_ci(vals[:, j], rng) for j in range(3)]
        means = np.array([m for m, _, _ in stats])
        err = np.array([[m - lo, hi - m] for m, (lo, hi), _ in stats]).T
        bars = ax.bar(x + (i - 0.5) * w, means, w, yerr=err, capsize=4, color=colour, label=label)
        ax.bar_label(bars, fmt="%.3f", padding=3, fontsize=9, label_type="center", color="white")
        print(label, [f"{m:.3f} [{lo:.3f},{hi:.3f}] n={n}" for m, (lo, hi), n in stats])
    ax.set_xticks(x, list(names.values()))
    ax.set_xlabel("Entity metric (T0 vs. T1)")
    ax.set_ylabel("Mean score (error bars: 95% CI of the mean)")
    ax.set_ylim(0, 1.15)
    ax.set_title("Pegasus coverage: 25% vs. 100% of sentences paraphrased")
    ax.legend(loc="upper center", ncol=2)
    fig.tight_layout()
    path = os.path.join(FIGURES_DIR, "pos_ner", "pegasus_slight_vs_full_ci.png")
    fig.savefig(path, dpi=150)
    print("saved", path)


if __name__ == "__main__":
    main()
