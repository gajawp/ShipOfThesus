"""
source_analysis.py
RQ2, follow-up: the headline decay pools all seven sources. Here each source is analysed
separately, to answer two questions the pooled curve hides.

  1. Human vs. LLM-written originals. Is a human author harder or easier to erase than an LLM
     author? Reported as attribution retention per source,
         A_source(Tk) = (recall_Tk - chance) / (recall_T0 - chance),  chance = 1/7,
     the per-class analogue of the pooled retention in evaluate_decay.py.

  2. Self-paraphrase. Does a model's own paraphrase keep its text attributable -- OpenAI text
     under ChatGPT, PaLM text under PaLM2? If paraphrasing merely erased style, every source
     would decay alike; if it *overwrites* style with the paraphraser's own, the paraphraser's
     own source should decay least, or even improve.

Reads the cached per-text predictions of run_rq2 (no retraining).

Outputs (experiments/attribution_results/):
  retention_by_source.csv   recall and retention per model x paraphraser x generation x source
  self_paraphrase.csv       the own-source vs. other-source comparison for ChatGPT and PaLM2
Figure: figures/attribution_charts/retention_by_source.png

Usage (repository root):  python -m src.attribution.source_analysis
"""

import os

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src.utils.config import (ATTRIBUTION_DIR, ATTRIBUTION_FIG_DIR, EXCLUDED_PARAPHRASERS,
                              GENERATIONS, SOURCES)

MODELS = ["char_tfidf_lr", "stylometric_svm"]
OWN_LABEL = {"chatgpt": "OpenAI", "palm": "PaLM"}      # paraphraser -> the source it is built on
CHANCE = 1 / len(SOURCES)
DISPLAY = {"chatgpt": "ChatGPT", "palm": "PaLM2", "dipper": "DIPPER", "dipper(low)": "DIPPER-low",
           "pegasus(full)": "Pegasus-full", "pegasus(slight)": "Pegasus-slight"}


def load_predictions():
    frames = []
    for m in MODELS:
        path = os.path.join(ATTRIBUTION_DIR, f"predictions_{m}.parquet")
        d = pd.read_parquet(path)
        frames.append(d[d.task == "source7"])
    return pd.concat(frames, ignore_index=True)


def recall_table(preds):
    """Per-source recall for every model x paraphraser x generation (T0 shared by all)."""
    ok = preds.assign(ok=preds.true == preds.pred)
    rec = (ok.groupby(["model", "paraphraser", "generation", "true"], observed=True)
           .ok.mean().rename("recall").reset_index().rename(columns={"true": "source"}))
    # T0 is scored once, under paraphraser "original"; attach it to every paraphraser
    t0 = rec[rec.paraphraser == "original"].drop(columns=["paraphraser", "generation"])
    rest = rec[rec.paraphraser != "original"]
    t0 = (rest[["model", "paraphraser"]].drop_duplicates()
          .merge(t0, on="model", how="left").assign(generation="T0"))
    return pd.concat([t0, rest], ignore_index=True)


def add_retention(rec):
    base = (rec[rec.generation == "T0"][["model", "paraphraser", "source", "recall"]]
            .rename(columns={"recall": "recall_T0"}))
    out = rec.merge(base, on=["model", "paraphraser", "source"], how="left")
    denom = out.recall_T0 - CHANCE
    out["retention"] = np.where(denom > 0.02, (out.recall - CHANCE) / denom, np.nan)
    return out


def run():
    preds = load_predictions()
    rec = add_retention(recall_table(preds))
    rec = rec[~rec.paraphraser.isin(EXCLUDED_PARAPHRASERS)]
    rec.to_csv(os.path.join(ATTRIBUTION_DIR, "retention_by_source.csv"), index=False)

    char = rec[rec.model == "char_tfidf_lr"]

    print("Attribution retention per source (character model, T3):")
    piv = (char[char.generation == "T3"].pivot(index="source", columns="paraphraser",
                                               values="retention").reindex(SOURCES))
    print(piv.round(2).to_string())

    # ── Human vs. LLM-written originals ───────────────────────────
    llm = [s for s in SOURCES if s != "Human"]
    rows = []
    for m in MODELS:
        part = rec[rec.model == m]
        for p in sorted(part.paraphraser.unique()):
            q = part[part.paraphraser == p]
            for g in GENERATIONS[1:]:
                gg = q[q.generation == g].set_index("source")
                rows.append(dict(model=m, paraphraser=p, generation=g,
                                 human=gg.retention.get("Human", np.nan),
                                 llm_mean=gg.retention.reindex(llm).mean()))
    hv = pd.DataFrame(rows)
    print("\nHuman vs. LLM-written originals (character model, retention):")
    print(hv[hv.model == "char_tfidf_lr"].pivot(index="paraphraser", columns="generation",
                                                values=["human", "llm_mean"]).round(2).to_string())

    # ── Self-paraphrase ───────────────────────────────────────────
    rows = []
    for m in MODELS:
        for p, own in OWN_LABEL.items():
            q = rec[(rec.model == m) & (rec.paraphraser == p)]
            others = [s for s in SOURCES if s != own]
            for g in GENERATIONS:
                gg = q[q.generation == g].set_index("source")
                rows.append(dict(model=m, paraphraser=p, own_source=own, generation=g,
                                 recall_own=gg.recall.get(own, np.nan),
                                 recall_others=gg.recall.reindex(others).mean(),
                                 retention_own=gg.retention.get(own, np.nan),
                                 retention_others=gg.retention.reindex(others).mean()))
    self_p = pd.DataFrame(rows)
    self_p.to_csv(os.path.join(ATTRIBUTION_DIR, "self_paraphrase.csv"), index=False)
    print("\nSelf-paraphrase (character model): recall of the paraphraser's own source vs. the rest")
    print(self_p[self_p.model == "char_tfidf_lr"]
          .pivot(index=["paraphraser", "own_source"], columns="generation",
                 values=["recall_own", "recall_others"]).round(2).to_string())

    # ── Figure ────────────────────────────────────────────────────
    os.makedirs(ATTRIBUTION_FIG_DIR, exist_ok=True)
    shown = ["chatgpt", "palm", "dipper"]
    fig, axes = plt.subplots(1, len(shown), figsize=(11, 3.6), sharey=True)
    cmap = plt.get_cmap("tab10")
    for ax, p in zip(axes, shown):
        q = char[char.paraphraser == p]
        for i, s in enumerate(SOURCES):
            v = q[q.source == s].set_index("generation").recall.reindex(GENERATIONS)
            own = s == OWN_LABEL.get(p)
            ax.plot(GENERATIONS, v.values, marker="o", ms=4, color=cmap(i),
                    lw=2.4 if own else 1.2, zorder=3 if own else 2,
                    label=s + (" (own)" if own else ""))
        ax.axhline(CHANCE, ls=":", c="grey", lw=1)
        ax.set_title(DISPLAY[p]); ax.set_xlabel("Generation"); ax.set_ylim(0, 1)
    axes[0].set_ylabel("Recall of the true source")
    axes[-1].legend(fontsize=6.5, loc="upper right", ncol=2, framealpha=.9)
    fig.suptitle("Attribution by true source: the paraphraser's own source resists "
                 "(character model, dotted = chance)", fontsize=9.5)
    fig.tight_layout()
    fig.savefig(os.path.join(ATTRIBUTION_FIG_DIR, "retention_by_source.png"), dpi=160)
    plt.close(fig)
    return rec, hv, self_p


if __name__ == "__main__":
    run()
