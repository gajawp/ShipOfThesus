"""
train_classifier.py  (RQ2)
Authorship-attribution models trained on the un-paraphrased train files
(data/processed/train/, key-level train/val split):

  * stylometric_svm : 233 style rates (function words, punctuation, word and sentence length,
                      lexical richness, character classes) -> standardised -> RBF SVM
  * char_tfidf_lr   : character 2-4-gram TF-IDF -> multinomial logistic regression

Two tasks: "source7" (Human + 6 LLMs) and "human_vs_ai" (Human vs. any LLM).
C is chosen on the validation keys by macro-F1, then the model is refit on train + val.
Document length itself is not a feature, so a classifier cannot win by length alone.
"""

import logging
import re

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from src.features.lexical_features import FUNCTION_WORDS, mattr
from src.features.stylometric_features import PUNCTUATION_MARKS
from src.utils.config import SEED

logger = logging.getLogger("rq2")

TASKS = {"source7": lambda s: s, "human_vs_ai": lambda s: "Human" if s == "Human" else "AI"}

_WORD = re.compile(r"[a-z']+")
_SENT = re.compile(r"[.!?]+(?:\s+|$)")
_FW_INDEX = {w: i for i, w in enumerate(FUNCTION_WORDS)}
WORD_LENGTH_BINS = 13                     # 1..12 characters, 13+

STYLO_FEATURES = (["mean_word_length", "std_word_length", "mean_sentence_length",
                   "std_sentence_length", "mattr", "function_word_rate", "punctuation_rate",
                   "uppercase_rate", "digit_rate", "capitalised_word_rate"]
                  + [f"wordlen_{i}" for i in range(1, WORD_LENGTH_BINS + 1)]
                  + [f"fw_{w}" for w in FUNCTION_WORDS]
                  + [f"punct_{m}" for m in PUNCTUATION_MARKS])


def stylometric_vector(text):
    """Length-independent style rates for one text (see STYLO_FEATURES)."""
    lower = text.lower()
    words = _WORD.findall(lower)
    n = max(len(words), 1)
    n_chars = max(len(text), 1)
    lengths = np.array([len(w) for w in words] or [0])
    sent_lengths = [len(_WORD.findall(s)) for s in _SENT.split(lower)]
    sent_lengths = np.array([x for x in sent_lengths if x] or [0])

    fw = np.zeros(len(FUNCTION_WORDS))
    for w in words:
        i = _FW_INDEX.get(w)
        if i is not None:
            fw[i] += 1
    punct = np.array([text.count(m) for m in PUNCTUATION_MARKS], dtype=float)
    hist = np.bincount(np.minimum(lengths, WORD_LENGTH_BINS), minlength=WORD_LENGTH_BINS + 1)[1:]

    scalars = [lengths.mean(), lengths.std(), sent_lengths.mean(), sent_lengths.std(),
               mattr(words), fw.sum() / n, punct.sum() / n,
               sum(c.isupper() for c in text) / n_chars, sum(c.isdigit() for c in text) / n_chars,
               len(re.findall(r"\b[A-Z][a-z]", text)) / n]
    return np.concatenate([scalars, hist / n, fw / n, punct / n])


def stylometric_matrix(texts):
    return np.vstack([stylometric_vector(t) for t in texts]).astype(np.float32)


# ── Models ───────────────────────────────────────────────────────

class StyloFeaturizer:
    """Stateless featuriser with the same fit/transform interface as TfidfVectorizer."""

    def fit(self, texts):
        return self

    def transform(self, texts):
        return stylometric_matrix(texts)


def char_tfidf():
    return TfidfVectorizer(analyzer="char", ngram_range=(2, 4), lowercase=False, min_df=5,
                           max_features=200_000, sublinear_tf=True, dtype=np.float32)


MODELS = {
    # name: (featuriser factory, classifier factory, C grid)
    "stylometric_svm": (StyloFeaturizer, lambda C: make_pipeline(
        StandardScaler(), SVC(C=C, kernel="rbf", gamma="scale", class_weight="balanced",
                              random_state=SEED)), [1, 3, 10]),
    "char_tfidf_lr": (char_tfidf, lambda C: LogisticRegression(
        C=C, max_iter=3000, class_weight="balanced"), [1, 10, 30]),
}


def train(train_df, name, tasks=tuple(TASKS)):
    """
    For one model family: tune C per task on the val keys (featuriser fitted on train keys only),
    then refit featuriser and classifiers on train + val.
    Returns (featuriser, {task: classifier}, tuning rows).
    """
    make_feat, make_clf, grid = MODELS[name]
    tr = (train_df["split"] == "train").to_numpy()
    feat = make_feat().fit(train_df.loc[tr, "text"])
    X_tr, X_va = feat.transform(train_df.loc[tr, "text"]), feat.transform(train_df.loc[~tr, "text"])

    rows, best = [], {}
    for task in tasks:
        y = train_df["source"].map(TASKS[task]).to_numpy()
        for C in grid:
            f1 = f1_score(y[~tr], make_clf(C).fit(X_tr, y[tr]).predict(X_va), average="macro")
            rows.append({"model": name, "task": task, "C": C, "val_macro_f1": f1})
            logger.info(f"  {name:<16} {task:<12} C={C:<3} val macro-F1 {f1:.3f}")
        best[task] = max((r for r in rows if r["task"] == task), key=lambda r: r["val_macro_f1"])["C"]
    for r in rows:
        r["chosen"] = r["C"] == best[r["task"]]

    feat = make_feat().fit(train_df["text"])
    X = feat.transform(train_df["text"])
    clfs = {task: make_clf(best[task]).fit(X, train_df["source"].map(TASKS[task]).to_numpy())
            for task in tasks}
    return feat, clfs, rows
