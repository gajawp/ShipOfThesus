"""
attribution_plots.py
RQ2 figures: attribution decay curves (macro-F1 T0 -> T3 per paraphraser) and confusion
matrices. Saved to figures/attribution_charts/.
"""

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from src.utils.config import EXCLUDED_PARAPHRASERS, GENERATIONS

# Same highlight scheme as trajectory_plots.py: 3 validated hues, the rest in gray
_HIGHLIGHT = {"chatgpt": "#2a78d6", "palm": "#eb6834", "dipper": "#1baf7a"}
_GRAY, _INK, _INK_2, _GRID, _SURFACE = "#b4b2a9", "#0b0b0b", "#52514e", "#e8e7e3", "#fcfcfb"
NAMES = {"chatgpt": "ChatGPT", "palm": "PaLM2", "dipper": "DIPPER", "dipper(low)": "DIPPER (low)",
         "dipper(high)": "DIPPER (high)", "pegasus(full)": "Pegasus (full)",
         "pegasus(slight)": "Pegasus (slight)"}
MODEL_NAMES = {"stylometric_svm": "Stylometric features + SVM",
               "char_tfidf_lr": "Character n-grams + logistic regression"}


def _style(ax):
    ax.set_facecolor(_SURFACE)
    ax.grid(axis="y", color=_GRID, lw=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(_GRAY)
    ax.tick_params(colors=_INK_2, labelsize=8.5)


def _spread(values, gap):
    """Label positions >= gap apart, each as close as possible to its value (values sorted)."""
    pos = list(values)
    for _ in range(50):                      # relax: push overlapping neighbours apart symmetrically
        moved = False
        for i in range(1, len(pos)):
            overlap = gap - (pos[i] - pos[i - 1])
            if overlap > 1e-9:
                pos[i - 1] -= overlap / 2
                pos[i] += overlap / 2
                moved = True
        if not moved:
            break
    return pos


def plot_decay(decay, out_path, task="source7", metric="macro_f1", ylabel="Macro-F1 (7 sources)",
               title="Attribution after each paraphrase round"):
    """Small multiples, one panel per model: metric vs. generation, one line per paraphraser."""
    models = [m for m in MODEL_NAMES if m in decay["model"].unique()]
    fig, axes = plt.subplots(1, len(models), figsize=(5.2 * len(models), 4.0), sharey=True)
    axes = np.atleast_1d(axes)
    x = np.arange(len(GENERATIONS))
    for ax, m in zip(axes, models):
        part = decay[(decay.model == m) & (decay.task == task)]
        paras = [p for p in NAMES if p in part.paraphraser.unique() and p not in EXCLUDED_PARAPHRASERS]
        ends = []
        for p in sorted(paras, key=lambda p: p in _HIGHLIGHT):       # gray first, highlights on top
            y = part[part.paraphraser == p].set_index("generation").loc[GENERATIONS, metric].values
            hi = p in _HIGHLIGHT
            ax.plot(x, y, color=_HIGHLIGHT.get(p, _GRAY), lw=2 if hi else 1.4, marker="o",
                    markersize=6 if hi else 4.5, markeredgecolor=_SURFACE, markeredgewidth=1.2,
                    zorder=3 if hi else 2)
            ends.append((y[-1], p, hi))
        # Direct labels at T3, spread apart (gap in data units) and joined to their point
        ends.sort()
        for yv, p, hi, ypos in zip(*zip(*ends), _spread([e[0] for e in ends], gap=0.048)):
            ax.annotate(NAMES[p], (x[-1], yv), xytext=(x[-1] + 0.22, ypos), textcoords="data",
                        va="center", fontsize=8, color=_INK if hi else _INK_2,
                        fontweight="bold" if hi else "normal",
                        arrowprops=dict(arrowstyle="-", color=_GRAY, lw=0.7, shrinkA=0, shrinkB=3))
        chance = part["chance_f1"].iat[0] if metric == "macro_f1" else None
        if chance is not None:
            ax.axhline(chance, color=_GRAY, lw=1, ls=(0, (4, 3)), zorder=1)
            ax.text(0.02, chance + 0.012, "chance", color=_INK_2, fontsize=7.5)
        ax.set_xticks(x, ["T0\noriginal", "T1", "T2", "T3"])
        ax.set_xlim(-0.2, len(GENERATIONS) - 1 + 1.15)
        ax.set_title(MODEL_NAMES[m], fontsize=10, color=_INK, loc="left")
        _style(ax)
    axes[0].set_ylabel(ylabel, fontsize=9.5, color=_INK)
    axes[0].set_ylim(0, 1)
    fig.suptitle(title, fontsize=11, color=_INK, x=0.01, ha="left")
    fig.patch.set_facecolor(_SURFACE)
    fig.tight_layout()
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    plt.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close()
    print(f"[visualizations] Saved {os.path.relpath(out_path)}")


def plot_confusions(matrices, titles, out_path):
    """Row-normalised confusion matrices side by side (one-hue sequential scale)."""
    fig, axes = plt.subplots(1, len(matrices), figsize=(4.6 * len(matrices), 4.3))
    for ax, m, title in zip(np.atleast_1d(axes), matrices, titles):
        ax.imshow(m.to_numpy(), cmap="Blues", vmin=0, vmax=1)
        for i in range(m.shape[0]):
            for j in range(m.shape[1]):
                v = m.iat[i, j]
                ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=7.5,
                        color="white" if v > 0.55 else _INK)
        ax.set_xticks(range(m.shape[1]), m.columns, rotation=40, ha="right", fontsize=8)
        ax.set_yticks(range(m.shape[0]), m.index, fontsize=8)
        ax.set_xlabel("Predicted source", fontsize=9)
        ax.set_title(title, fontsize=10, loc="left")
        ax.tick_params(length=0)
        for side in ax.spines.values():
            side.set_visible(False)
    np.atleast_1d(axes)[0].set_ylabel("True source (who wrote T0)", fontsize=9)
    fig.tight_layout()
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    plt.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close()
    print(f"[visualizations] Saved {os.path.relpath(out_path)}")
