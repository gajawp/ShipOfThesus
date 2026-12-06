"""
open_set.py
RQ2, follow-up: the attribution models of run_rq2 are closed-set -- they must name one of the
seven sources, so a paraphrased text that belongs to none of them is still forced into a label.
Part of the pull towards OpenAI (61% of human texts after three ChatGPT rounds) could therefore
be an artefact of that forced choice rather than a real signature.

This script repeats the character-n-gram attribution with a reject option. The model's maximum
class probability is thresholded at tau, chosen on the *validation* keys of the train files so
that 10% of un-paraphrased texts are rejected; a text below tau is labelled "unknown" instead of
being forced into a source.

If the OpenAI pull is a forced choice, paraphrased texts should mostly fall below tau and be
rejected, and the OpenAI share among accepted texts should fall back towards its T0 value.
If ChatGPT really stamps its own style, the texts should be accepted *confidently* as OpenAI.

Outputs (experiments/attribution_results/):
  open_set.csv   per paraphraser x generation: rejection rate, accuracy among accepted,
                 and the share of non-OpenAI texts confidently attributed to OpenAI
Usage (repository root):  python -m src.attribution.open_set      # ~20-40 min (trains the model)
"""

import os

import numpy as np
import pandas as pd
from sklearn.metrics import f1_score

from src.attribution.train_classifier import MODELS as MODEL_SPECS
from src.data.load_data import load_chains, load_train
from src.utils.config import ATTRIBUTION_DIR, EXCLUDED_PARAPHRASERS, GENERATIONS, SEED, SOURCES

MODEL = "char_tfidf_lr"
C = 10                      # chosen on validation in run_rq2 (see tuning.csv)
REJECT_RATE = 0.10          # share of un-paraphrased validation texts rejected -> sets tau
N_PER_DOMAIN = 500          # chains sampled per domain for scoring
PARAPHRASERS = [p for p in ["chatgpt", "palm", "dipper", "pegasus(slight)"]
                if p not in EXCLUDED_PARAPHRASERS]


def main():
    train_df = load_train()
    make_feat, make_clf, _ = MODEL_SPECS[MODEL]
    tr = (train_df["split"] == "train").to_numpy()

    # tau from the validation keys: featurise and fit on train keys only
    print("fitting on train keys to calibrate tau ...", flush=True)
    feat = make_feat().fit(train_df.loc[tr, "text"])
    clf = make_clf(C).fit(feat.transform(train_df.loc[tr, "text"]),
                          train_df.loc[tr, "source"].to_numpy())
    val_conf = clf.predict_proba(feat.transform(train_df.loc[~tr, "text"])).max(axis=1)
    tau = float(np.quantile(val_conf, REJECT_RATE))
    print(f"tau = {tau:.3f} (rejects {REJECT_RATE:.0%} of un-paraphrased validation texts)")

    # refit on train + val, as run_rq2 does
    print("refitting on train + val ...", flush=True)
    feat = make_feat().fit(train_df["text"])
    clf = make_clf(C).fit(feat.transform(train_df["text"]), train_df["source"].to_numpy())
    classes = list(clf.classes_)
    openai_i = classes.index("OpenAI")

    chains = load_chains().groupby("domain", group_keys=False).sample(N_PER_DOMAIN,
                                                                      random_state=SEED)
    print(f"scoring {len(chains):,} chains", flush=True)
    true = chains["source"].to_numpy()
    not_openai = true != "OpenAI"

    rows = []
    columns = [("original", "T0", "T0")] + [(p, g, f"{p}_{g}") for p in PARAPHRASERS
                                            for g in GENERATIONS[1:]]
    for p, g, col in columns:
        proba = clf.predict_proba(feat.transform(chains[col]))
        conf = proba.max(axis=1)
        pred = np.array(classes)[proba.argmax(axis=1)]
        accept = conf >= tau
        rows.append(dict(
            paraphraser=p, generation=g, n=len(chains),
            mean_confidence=float(conf.mean()),
            rejection_rate=float(1 - accept.mean()),
            # closed-set, for reference
            accuracy_closed=float((pred == true).mean()),
            macro_f1_closed=float(f1_score(true, pred, average="macro")),
            # open-set: among texts the model is willing to label
            accuracy_accepted=float((pred[accept] == true[accept]).mean()) if accept.any() else np.nan,
            # the OpenAI pull, before and after the reject option
            openai_share_closed=float((pred[not_openai] == "OpenAI").mean()),
            openai_share_accepted=float(
                (pred[not_openai & accept] == "OpenAI").mean()) if (not_openai & accept).any() else np.nan,
            # share of ALL non-OpenAI texts both accepted and called OpenAI
            openai_confident_share=float((not_openai & accept & (pred == "OpenAI")).sum()
                                         / max(not_openai.sum(), 1)),
            mean_openai_proba=float(proba[not_openai, openai_i].mean()),
        ))
        print(f"  {p:<16} {g}  reject {rows[-1]['rejection_rate']:.2f}  "
              f"acc(acc.) {rows[-1]['accuracy_accepted']:.3f}  "
              f"OpenAI share {rows[-1]['openai_share_closed']:.2f} -> "
              f"{rows[-1]['openai_share_accepted']:.2f}", flush=True)

    out = pd.DataFrame(rows).assign(tau=tau, reject_rate_target=REJECT_RATE)
    path = os.path.join(ATTRIBUTION_DIR, "open_set.csv")
    out.to_csv(path, index=False)
    print(f"\nwrote {path}")
    print(out.round(3).to_string())


if __name__ == "__main__":
    main()
