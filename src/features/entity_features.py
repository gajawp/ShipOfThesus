"""
entity_features.py
Named entities as *content* planks, across the whole T0 -> T3 chain.

SBERT says meaning is largely preserved, but it is a soft, distributional measure: a paraphrase
that swaps "1991" for "the early nineties" still scores high. Exact-match named entities are the
strict test -- either the specific fact survives verbatim or it does not.

For each generation Tk of a document we compare its entity *set* with T0's:
    recall    = |E(T0) & E(Tk)| / |E(T0)|      how much of the original specificity survives
    precision = |E(T0) & E(Tk)| / |E(Tk)|      how much of Tk's specificity came from T0
    f1        = harmonic mean
Entities are lower-cased and stripped of leading articles before matching; numeric and date
entities keep their digits, so "24 july 1991" vs "july 24, 1991" counts as a miss -- entity loss
is therefore an upper bound (noted in the paper's limitations).

Usage (repository root):  python -m src.features.entity_features     # ~10 min
Outputs: experiments/stylometry_results/entity_retention.csv
"""

import os
import re

import numpy as np
import pandas as pd
import spacy

from src.data.load_data import load_chains
from src.utils.config import (EXCLUDED_PARAPHRASERS, GENERATIONS, PARAPHRASERS, STYLOMETRY_DIR)

# entity types that carry specific content (skip the vague ones: CARDINAL, ORDINAL, QUANTITY)
KEEP_TYPES = {"PERSON", "ORG", "GPE", "LOC", "DATE", "TIME", "MONEY", "PERCENT", "EVENT",
              "WORK_OF_ART", "LAW", "PRODUCT", "NORP", "FAC", "LANGUAGE"}
_ARTICLE = re.compile(r"^(the|a|an)\s+")
_SPACE = re.compile(r"\s+")
_NLP = None


def get_ner():
    """spaCy pipeline with NER only (no parser, no tagger -- much faster)."""
    global _NLP
    if _NLP is None:
        _NLP = spacy.load("en_core_web_sm", disable=["parser", "tagger", "lemmatizer",
                                                     "attribute_ruler"])
    return _NLP


def normalise(text):
    return _ARTICLE.sub("", _SPACE.sub(" ", text.lower().strip(" .,:;\"'()")))


def entity_sets(texts, batch_size=64):
    """One set of normalised entity strings per text."""
    out = []
    for doc in get_ner().pipe(texts, batch_size=batch_size):
        out.append({normalise(e.text) for e in doc.ents
                    if e.label_ in KEEP_TYPES and normalise(e.text)})
    return out


def compare(reference, hypothesis):
    """recall, precision, f1 of one hypothesis entity set against its reference set."""
    if not reference:
        return np.nan, np.nan, np.nan
    hit = len(reference & hypothesis)
    recall = hit / len(reference)
    precision = hit / len(hypothesis) if hypothesis else np.nan
    f1 = (2 * recall * precision / (recall + precision)
          if precision and (recall + precision) > 0 else 0.0)
    return recall, precision, f1


def run(n_per_domain=100):
    chains = load_chains(analysis_sample=True)
    print(f"{len(chains)} documents ({chains.domain.nunique()} domains)")
    ref = entity_sets(chains["T0"].tolist())
    n_with = sum(1 for s in ref if s)
    print(f"{n_with}/{len(ref)} originals contain at least one entity")

    paraphrasers = [p for p in PARAPHRASERS if p not in EXCLUDED_PARAPHRASERS
                    and f"{p}_T1" in chains.columns]
    rows = []
    for p in paraphrasers:
        for g in GENERATIONS[1:]:
            col = f"{p}_{g}"
            texts = chains[col].fillna("").tolist()
            hyp = entity_sets(texts)
            stats = np.array([compare(r, h) for r, h in zip(ref, hyp)], dtype=float)
            n_ref = np.array([len(s) for s in ref], dtype=float)
            n_hyp = np.array([len(s) for s in hyp], dtype=float)
            rows.append(dict(
                paraphraser=p, generation=g, n=int(n_with),
                recall=float(np.nanmean(stats[:, 0])),
                precision=float(np.nanmean(stats[:, 1])),
                f1=float(np.nanmean(stats[:, 2])),
                # micro-averaged recall: pooled over all entities, not per document
                recall_micro=float(sum(len(r & h) for r, h in zip(ref, hyp)) / max(n_ref.sum(), 1)),
                entities_per_doc_T0=float(n_ref.mean()),
                entities_per_doc=float(n_hyp.mean()),
            ))
            print(f"  {p:<16} {g}  recall {rows[-1]['recall']:.3f}  "
                  f"precision {rows[-1]['precision']:.3f}", flush=True)

    out = pd.DataFrame(rows)
    os.makedirs(STYLOMETRY_DIR, exist_ok=True)
    path = os.path.join(STYLOMETRY_DIR, "entity_retention.csv")
    out.to_csv(path, index=False)
    print(f"\nwrote {path}")
    print(out.pivot(index="paraphraser", columns="generation", values="recall").round(3)
          .to_string())
    return out


if __name__ == "__main__":
    run()
