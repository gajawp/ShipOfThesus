"""
paraphraser_id_repeats.py
RQ3 robustness: repeat the document-level split of paraphraser_id.py with several seeds and
report mean and range of test accuracy (style features, no length).

Usage (repository root):  python -m src.attribution.paraphraser_id_repeats
"""

import os

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import GroupShuffleSplit

from src.attribution.paraphraser_id import OUT_DIR, TEST_SIZE, load_profiles, models

N_REPEATS = 10


def run():
    data = load_profiles()
    cols = [c for c in data.columns if c not in ("doc", "domain", "paraphraser", "generation", "n_words")]
    y = data["paraphraser"].values
    rows = []
    for seed in range(N_REPEATS):
        tr, te = next(GroupShuffleSplit(1, test_size=TEST_SIZE, random_state=seed)
                      .split(data, groups=data["doc"]))
        for name, model in models().items():
            model.fit(data.loc[tr, cols], y[tr])
            pred = model.predict(data.loc[te, cols])
            rows.append(dict(seed=seed, model=name, accuracy=accuracy_score(y[te], pred),
                             macro_f1=f1_score(y[te], pred, average="macro")))
            print(rows[-1])
    res = pd.DataFrame(rows)
    res.to_csv(os.path.join(OUT_DIR, "accuracy_repeated_splits.csv"), index=False)
    print(res.groupby("model")[["accuracy", "macro_f1"]].agg(["mean", "std", "min", "max"]).round(3))
    return res


if __name__ == "__main__":
    run()
