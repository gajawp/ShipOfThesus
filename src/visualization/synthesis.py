"""
synthesis.py
The final synthesis figure: everything the audit measures, on one T0 -> T3 axis.

Panel A -- what the ship loses. Four measures of "how much of the original survives", all on the
same retention scale (1 = unchanged, 0 = indistinguishable from an unrelated document / chance):
    meaning      SBERT retention                        (run_rq1)
    entities     exact-match named-entity recall         (features.entity_features)
    style        mean retention of the nine style families (run_rq1)
    authorship   attribution retention of the character model (run_rq2)

Panel B -- what the ship gains. Two measures of the *paraphraser's* identity taking its place:
    fingerprint  accuracy of naming the paraphraser from style alone, above chance
                 (attribution.paraphraser_id)
    attraction   share of texts attributed to the paraphraser's own source  (run_rq2)

Panel A falls, panel B rises: the planks are not merely removed, they are replaced.

Usage (repository root):  python -m src.visualization.synthesis
Output: figures/decay_curves/synthesis.png
"""

import os

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src.utils.config import (ATTRIBUTION_DIR, DECAY_FIG_DIR, GENERATIONS, RQ1_DIR,
                              STYLOMETRY_DIR)

PARAPHRASER = "chatgpt"
MODEL = "char_tfidf_lr"
N_SOURCES = 7
N_PARAPHRASERS = 6

# validated categorical palette (dataviz validator, light mode: all checks pass)
BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN = ("#257de0", "#f47230", "#00b894", "#f2a600",
                                              "#ee7fac", "#008a17")
TEXT, MUTED, GRID = "#191919", "#666666", "#e4e4e4"


def _load():
    ret = pd.read_csv(os.path.join(RQ1_DIR, "retention.csv"))
    ret = ret[ret.paraphraser == PARAPHRASER]
    style_fams = [f for f in ret.family.unique() if f != "Meaning (SBERT)"]

    meaning = ret[ret.family == "Meaning (SBERT)"].set_index("generation").retention
    style = (ret[ret.family.isin(style_fams)].groupby("generation").retention.mean())

    ent = pd.read_csv(os.path.join(STYLOMETRY_DIR, "entity_retention.csv"))
    ent = ent[ent.paraphraser == PARAPHRASER].set_index("generation").recall

    decay = pd.read_csv(os.path.join(ATTRIBUTION_DIR, "decay.csv"))
    attr = decay[(decay.model == MODEL) & (decay.task == "source7")
                 & (decay.paraphraser == PARAPHRASER)].set_index("generation")
    attr = attr.attribution_retention

    fp = pd.read_csv(os.path.join(ATTRIBUTION_DIR, "paraphraser_id",
                                  "accuracy_by_generation.csv")).set_index("generation").accuracy
    chance = 1 / N_PARAPHRASERS
    fp_norm = (fp - chance) / (1 - chance)

    att = pd.read_csv(os.path.join(ATTRIBUTION_DIR, "attraction.csv"))
    att = att[(att.model == MODEL) & (att.paraphraser == PARAPHRASER)
              & (att.label == "OpenAI")].set_index("generation").share_predicted

    def series(s, t0):
        return [t0] + [float(s.get(g, np.nan)) for g in GENERATIONS[1:]]

    return {
        "meaning": series(meaning, 1.0),
        "entities": series(ent, 1.0),
        "style": series(style, 1.0),
        "authorship": series(attr, 1.0),
        "fingerprint": series(fp_norm, 0.0),
        "attraction": series(att, float(att.get("T0", np.nan))),
    }


def _draw(d, stacked=False):
    """Build the figure. stacked=True gives a one-column (portrait) layout for the paper."""
    x = np.arange(len(GENERATIONS))
    if stacked:
        fig, (a, b) = plt.subplots(2, 1, figsize=(6.2, 6.6))
    else:
        fig, (a, b) = plt.subplots(1, 2, figsize=(10.4, 3.9))
    for ax in (a, b):
        ax.set_xticks(x, GENERATIONS)
        # in the stacked layout only the lower panel carries the shared x-label
        if not (stacked and ax is a):
            ax.set_xlabel("Paraphrase generation")
        ax.grid(color=GRID, lw=0.7)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color(GRID)
        ax.tick_params(colors=MUTED)
        ax.margins(x=0.16)

    # ── Panel A: what is lost ────────────────────────────────────
    # dy offsets keep the two overlapping lines (style and authorship) separately readable
    lost = [("meaning", "Meaning (SBERT)", BLUE, 0),
            ("entities", "Named entities", AQUA, 0),
            ("authorship", "Authorship (attribution)", MAGENTA, -9),
            ("style", "Style (9 families)", ORANGE, 9)]
    for key, label, colour, dy in lost:
        a.plot(x, d[key], marker="o", ms=7, lw=2, color=colour, zorder=3,
               markeredgecolor="white", markeredgewidth=1.2)
        a.annotate(label, (x[-1], d[key][-1]), textcoords="offset points", xytext=(8, dy),
                   fontsize=8, color=colour, va="center")
    a.axhline(0, color=MUTED, lw=1, zorder=1)
    a.text(0.02, 0.025, "an unrelated author / chance", fontsize=7.5, color=MUTED)
    a.set_ylim(-0.08, 1.06)
    a.set_ylabel("Retention" if stacked else "Retention — share of the original signal kept")
    a.set_title("A.  What the ship loses", fontsize=10.5, color=TEXT, loc="left",
                fontweight="bold")
    a.set_xlim(-0.25, 5.0 if stacked else 3.95)

    # ── Panel B: what is gained ──────────────────────────────────
    gained = [("fingerprint", "Paraphraser identifiable\nfrom style alone", GREEN),
              ("attraction", "Texts attributed to\nthe paraphraser's own model", YELLOW)]
    for key, label, colour in gained:
        b.plot(x, d[key], marker="o", ms=7, lw=2, color=colour, zorder=3,
               markeredgecolor="white", markeredgewidth=1.2)
        b.annotate(label, (x[-1], d[key][-1]), textcoords="offset points", xytext=(8, 0),
                   fontsize=8, color=colour, va="center")
    b.set_ylim(-0.03, 0.72)
    b.set_ylabel("Share of texts" if stacked
                 else "Share of texts carrying the paraphraser's identity")
    b.set_title("B.  What takes its place", fontsize=10.5, color=TEXT, loc="left",
                fontweight="bold")
    b.set_xlim(-0.25, 5.4 if stacked else 4.4)

    fig.suptitle("Iterative ChatGPT paraphrasing: the author's planks\n"
                 "are replaced, not merely removed" if stacked else
                 "Iterative ChatGPT paraphrasing: the author's planks are replaced, "
                 "not merely removed", fontsize=11, color=TEXT,
                 y=1.0)
    fig.tight_layout(rect=(0, 0, 1, 0.93 if stacked else 0.95))
    return fig


def run():
    d = _load()
    os.makedirs(DECAY_FIG_DIR, exist_ok=True)
    # wide version for slides and the dashboard; stacked version for the single-column paper
    for stacked, name in [(False, "synthesis.png"), (True, "synthesis_column.png")]:
        fig = _draw(d, stacked)
        path = os.path.join(DECAY_FIG_DIR, name)
        fig.savefig(path, dpi=200, bbox_inches="tight")
        plt.close(fig)
        print(f"wrote {path}")

    table = pd.DataFrame(d, index=GENERATIONS).round(3)
    table.to_csv(os.path.join(DECAY_FIG_DIR, "synthesis.csv"))
    print(table.to_string())
    return table


if __name__ == "__main__":
    run()
