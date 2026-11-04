"""
run_rq2.py
Weeks 9-10, RQ2: at which paraphrase generation does authorship attribution fail?

Models are trained on the un-paraphrased train files (19,200 texts, 7 sources, key-level
train/val split) and tested on every T0-T3 text of the paraphrased files (16,386 chains, no
key in common with training). Two models (src/attribution/train_classifier.py) x two tasks
(7-way source, Human vs. AI).

Outputs (experiments/attribution_results/):
  tuning.csv               validation macro-F1 for every C
  predictions_<model>.parquet  one prediction per text and task (reloaded instead of re-scoring)
  models/                  fitted featurisers and classifiers (cache; not committed)
  decay.csv                macro-F1, accuracy, per-class recall, attribution retention
  point_of_no_return.csv   first generation where attribution retention < 0.5
  decay_by_domain.csv      macro-F1 per domain, T0 vs. T3
  confusion.csv            row-normalised confusion matrices (T0, ChatGPT T3, PaLM2 T3)
  attraction.csv           share of other sources' texts attributed to the paraphraser's own model
Figures (figures/attribution_charts/): attribution_decay.png, human_detection_decay.png,
                                       confusion_chatgpt.png

Usage (from the repository root, after preprocessing):
    python -m src.run_rq2              # ~45 min on a laptop CPU, then cached
    python -m src.run_rq2 --refresh    # retrain and re-score
    python -m src.run_rq2 --small      # quick check on 100 chains per domain
"""

import argparse
import logging
import os

import joblib
import pandas as pd

from src.attribution.evaluate_decay import (attraction, confusion, decay_table, point_of_no_return,
                                            predict_chains)
from src.attribution.train_classifier import MODELS, TASKS, train
from src.data.load_data import load_chains, load_train
from src.utils.config import ATTRIBUTION_DIR, ATTRIBUTION_FIG_DIR, GENERATIONS, SEED, SOURCES
from src.utils.helpers import setup_logging
from src.visualization.attribution_plots import plot_confusions, plot_decay

logger = logging.getLogger("rq2")

CLASSES = {"source7": SOURCES, "human_vs_ai": ["Human", "AI"]}
OWN_LABEL = {"chatgpt": "OpenAI", "palm": "PaLM"}      # paraphraser -> its own source label


def score(chains, train_df, out_dir, refresh=False):
    preds, tuning = [], []
    model_dir = os.path.join(ATTRIBUTION_DIR, "models")      # shared by full and --small runs
    os.makedirs(model_dir, exist_ok=True)
    for name in MODELS:
        model_path = os.path.join(model_dir, f"{name}.joblib")
        if os.path.exists(model_path) and not refresh:
            logger.info(f"  loading trained {name} ({model_path})")
            feat, clfs, rows = joblib.load(model_path)
        else:
            logger.info(f"  training {name}")
            feat, clfs, rows = train(train_df, name)
            joblib.dump((feat, clfs, rows), model_path)
        tuning += rows
        pred_path = os.path.join(out_dir, f"predictions_{name}.parquet")
        if os.path.exists(pred_path) and not refresh:
            logger.info(f"  using cached predictions ({pred_path})")
            preds.append(pd.read_parquet(pred_path))
            continue
        logger.info(f"  scoring {name} on {len(chains):,} chains x {1 + 3 * 7} versions")
        preds.append(predict_chains(name, feat, clfs, chains, logger=logger))
        preds[-1].to_parquet(pred_path, index=False)
    tuning = pd.DataFrame(tuning)
    tuning.to_csv(os.path.join(out_dir, "tuning.csv"), index=False)
    return pd.concat(preds, ignore_index=True), tuning


def run(refresh=False, small=False):
    out_dir = os.path.join(ATTRIBUTION_DIR, "small_run") if small else ATTRIBUTION_DIR
    fig_dir = os.path.join(out_dir, "figures") if small else ATTRIBUTION_FIG_DIR
    os.makedirs(out_dir, exist_ok=True)
    logger.info("=" * 60)
    logger.info("RQ2: attribution decay across paraphrase generations")
    logger.info("=" * 60)

    train_df, chains = load_train(), load_chains()
    if small:
        chains = chains.groupby("domain", group_keys=False).sample(100, random_state=SEED)
    logger.info(f"[1/3] {len(train_df):,} training texts "
                f"({(train_df.split == 'train').sum():,} train / {(train_df.split == 'val').sum():,} val), "
                f"{len(chains):,} test chains")

    logger.info("[2/3] Train, tune on val, score every T0-T3 text")
    preds, tuning = score(chains, train_df, out_dir, refresh)

    logger.info("[3/3] Tables and figures")
    decay = pd.concat([decay_table(part, CLASSES[t]) for (m, t), part
                       in preds.groupby(["model", "task"], sort=False)], ignore_index=True)
    decay.to_csv(os.path.join(out_dir, "decay.csv"), index=False)
    ponr = point_of_no_return(decay)
    ponr.to_csv(os.path.join(out_dir, "point_of_no_return.csv"), index=False)

    src7 = preds[preds.task == "source7"]
    by_domain = []
    for (m, d), part in src7.groupby(["model", "domain"]):
        t = decay_table(part, SOURCES)
        by_domain.append(t[t.generation.isin(["T0", "T3"])].assign(domain=d))
    pd.concat(by_domain)[["model", "domain", "paraphraser", "generation", "macro_f1"]].to_csv(
        os.path.join(out_dir, "decay_by_domain.csv"), index=False)

    conf = []
    for m in MODELS:
        part = src7[src7.model == m]
        for p, g in [("original", "T0"), ("chatgpt", "T3"), ("palm", "T3")]:
            c = confusion(part, p, g, SOURCES)
            conf.append(c.stack().rename("share").reset_index()
                        .rename(columns={"true": "true", "pred": "pred"})
                        .assign(model=m, paraphraser=p, generation=g))
    conf = pd.concat(conf, ignore_index=True)
    conf.to_csv(os.path.join(out_dir, "confusion.csv"), index=False)

    pd.concat([attraction(src7[src7.model == m], label).assign(model=m)
               for m in MODELS for label in OWN_LABEL.values()]).to_csv(
        os.path.join(out_dir, "attraction.csv"), index=False)

    # Log the headline numbers
    for (m, t), part in decay.groupby(["model", "task"], sort=False):
        f1 = part.pivot(index="paraphraser", columns="generation", values="macro_f1")[GENERATIONS]
        logger.info(f"  {m} / {t}: macro-F1 T0 {f1['T0'].iat[0]:.3f}, chance "
                    f"{part['chance_f1'].iat[0]:.3f}; T3 " +
                    ", ".join(f"{p} {v:.3f}" for p, v in f1["T3"].items()))

    plot_decay(decay, os.path.join(fig_dir, "attribution_decay.png"))
    plot_decay(decay, os.path.join(fig_dir, "human_detection_decay.png"), task="human_vs_ai",
               metric="recall_Human", ylabel="Human-written texts still labelled Human",
               title="Human vs. AI: is the human author still recognised?")
    best = decay[(decay.task == "source7") & (decay.generation == "T0")] \
        .sort_values("macro_f1").model.iat[-1]
    part = src7[src7.model == best]
    plot_confusions([confusion(part, "original", "T0", SOURCES), confusion(part, "chatgpt", "T3", SOURCES)],
                    ["T0: originals", "T3: after three ChatGPT rounds"],
                    os.path.join(fig_dir, "confusion_chatgpt.png"))
    logger.info(f"Done. Tables in {os.path.relpath(out_dir)}/, figures in {os.path.relpath(fig_dir)}/")
    return decay, ponr, tuning


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--refresh", action="store_true", help="Retrain and re-score")
    parser.add_argument("--small", action="store_true", help="100 chains per domain (quick check)")
    args = parser.parse_args()
    setup_logging("rq2", logfile="rq2.log")
    run(args.refresh, args.small)
