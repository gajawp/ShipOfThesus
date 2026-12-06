"""
components.py
Loading, measurement and rendering helpers for the decay dashboard (app.py).

Everything heavy is cached by Streamlit:
  * the processed corpus and the result tables  -> st.cache_data (serialisable)
  * the SBERT model and the spaCy pipeline      -> st.cache_resource (loaded once)
Both heavy models are optional: if they are missing the dashboard still runs and the panels
that need them explain what to install.
"""

import difflib
import html
import os
import sys

import numpy as np
import pandas as pd
import streamlit as st

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from src.utils.config import (ATTRIBUTION_DIR, BASELINE_DIR, DOMAINS, EXCLUDED_PARAPHRASERS,
                              GENERATION_DIRS, GENERATIONS, RQ1_DIR, STYLOMETRY_DIR)

DISPLAY = {"chatgpt": "ChatGPT", "palm": "PaLM2", "dipper": "DIPPER", "dipper(low)": "DIPPER-low",
           "dipper(high)": "DIPPER-high", "pegasus(full)": "Pegasus-full",
           "pegasus(slight)": "Pegasus-slight", "wordnet": "WordNet (rule-based)"}

# colour-blind-safe; one hue per generation, darkening with distance from the original
GEN_COLOURS = {"T0": "#4C78A8", "T1": "#72B7B2", "T2": "#E4A33A", "T3": "#D1615D"}

ADD_BG = "#dcf2e3"      # words present in the paraphrase but not in T0
DEL_BG = "#fadbd8"      # words of T0 that the paraphrase dropped


# ── Data ─────────────────────────────────────────────────────────

@st.cache_data(show_spinner=False)
def available_domains():
    """Datasets whose processed Parquet files are present."""
    out = []
    for dataset, domain in DOMAINS.items():
        if os.path.exists(os.path.join(GENERATION_DIRS["T0"], f"{dataset}.parquet")):
            out.append((dataset, domain))
    return out


@st.cache_data(show_spinner="Loading corpus ...")
def load_domain(dataset):
    """One row per document of this dataset: key, source, domain, T0, <paraphraser>_T1..T3."""
    t0 = pd.read_parquet(os.path.join(GENERATION_DIRS["T0"], f"{dataset}.parquet"))
    wide = t0.rename(columns={"text": "T0"})[["key", "source", "domain", "T0"]]
    for g in GENERATIONS[1:]:
        gen = pd.read_parquet(os.path.join(GENERATION_DIRS[g], f"{dataset}.parquet"))
        gen = gen.pivot(index=["domain", "source", "key"], columns="paraphraser", values="text")
        gen.columns = [f"{p}_{g}" for p in gen.columns]
        wide = wide.merge(gen.reset_index(), on=["domain", "source", "key"], how="left")
    return wide


def paraphrasers_in(chains):
    """Paraphrasers with complete T1-T3 columns in this table, degenerate ones excluded."""
    out = []
    for col in chains.columns:
        if col.endswith("_T1"):
            p = col[:-3]
            if p in EXCLUDED_PARAPHRASERS:
                continue
            if all(f"{p}_{g}" in chains.columns for g in GENERATIONS[1:]):
                out.append(p)
    return sorted(out, key=lambda p: list(DISPLAY).index(p) if p in DISPLAY else 99)


def chain_texts(row, paraphraser):
    """{"T0": ..., "T1": ..., "T2": ..., "T3": ...} for one document and paraphraser."""
    texts = {"T0": row["T0"]}
    for g in GENERATIONS[1:]:
        texts[g] = row.get(f"{paraphraser}_{g}")
    return texts


@st.cache_data(show_spinner=False)
def load_csv(path):
    return pd.read_csv(path) if os.path.exists(path) else None


def results():
    """The pre-computed result tables the overview tabs read (None when not yet produced)."""
    pid = os.path.join(ATTRIBUTION_DIR, "paraphraser_id")
    return {
        "baseline": load_csv(os.path.join(BASELINE_DIR, "paraphraser_comparison.csv")),
        "features": load_csv(os.path.join(STYLOMETRY_DIR, "feature_comparison.csv")),
        "retention": load_csv(os.path.join(RQ1_DIR, "retention.csv")),
        "ranking": load_csv(os.path.join(RQ1_DIR, "decay_ranking.csv")),
        "decay": load_csv(os.path.join(ATTRIBUTION_DIR, "decay.csv")),
        "ponr": load_csv(os.path.join(ATTRIBUTION_DIR, "point_of_no_return.csv")),
        "retention_ci": load_csv(os.path.join(ATTRIBUTION_DIR, "retention_ci.csv")),
        "by_source": load_csv(os.path.join(ATTRIBUTION_DIR, "retention_by_source.csv")),
        "self_paraphrase": load_csv(os.path.join(ATTRIBUTION_DIR, "self_paraphrase.csv")),
        "open_set": load_csv(os.path.join(ATTRIBUTION_DIR, "open_set.csv")),
        "pid_features": load_csv(os.path.join(pid, "accuracy_by_features.csv")),
        "pid_generation": load_csv(os.path.join(pid, "accuracy_by_generation.csv")),
        "pid_confusion": load_csv(os.path.join(pid, "confusion.csv")),
        "pid_per_class": load_csv(os.path.join(pid, "per_class.csv")),
        "pid_cross_domain": load_csv(os.path.join(pid, "cross_domain.csv")),
        "trajectory": load_csv(os.path.join(ROOT, "figures", "tsne_plots",
                                            "identity_trajectory_metrics.csv")),
    }


# ── Optional heavy models ────────────────────────────────────────

@st.cache_resource(show_spinner="Loading SBERT (first use only) ...")
def sbert_available():
    try:
        from src.similarity.sbert_similarity import get_sbert
        get_sbert()
        return True
    except Exception as exc:                                     # noqa: BLE001
        return str(exc)


@st.cache_resource(show_spinner="Loading the spaCy parser (first use only) ...")
def spacy_available():
    try:
        from src.features.syntactic_features import parse
        list(parse(["a short sentence for warm-up."], 1))
        return True
    except Exception as exc:                                     # noqa: BLE001
        return str(exc)


@st.cache_data(show_spinner="Measuring meaning (SBERT) ...")
def sbert_to_t0(texts):
    """Cosine similarity of every generation to T0, using the chunked encoder."""
    from src.similarity.sbert_similarity import encode_texts
    gens = [g for g in GENERATIONS if texts.get(g)]
    emb = encode_texts([texts[g] for g in gens])
    ref = emb[0]
    cos = emb @ ref / (np.linalg.norm(emb, axis=1) * np.linalg.norm(ref) + 1e-12)
    return dict(zip(gens, cos.astype(float)))


@st.cache_data(show_spinner="Profiling the feature families (spaCy) ...")
def family_retention(texts, partner_texts):
    """
    Per-family distance from T0 for one document, on the same scale as RQ1:
        retention = 1 - d(T0, Tk) / d(T0, unrelated documents of the same domain)
    1 = unchanged, 0 = as far from T0 as a different author, < 0 = further still.
    `partner_texts` are the unrelated same-domain documents.
    """
    from src.features.profiles import FAMILIES, family_distance, text_profiles

    gens = [g for g in GENERATIONS if texts.get(g)]
    own = [texts[g] for g in gens]
    all_texts = own + list(partner_texts)
    prof = text_profiles(all_texts)
    n = len(own)

    emb = None
    if sbert_available() is True:
        from src.similarity.sbert_similarity import encode_texts
        emb = encode_texts(all_texts)

    scale = prof.std(numeric_only=True).replace(0, 1.0).to_dict()
    base = prof.iloc[[0] * (len(all_texts) - 1)].reset_index(drop=True)
    rest = prof.iloc[1:].reset_index(drop=True)
    base_text = [all_texts[0]] * (len(all_texts) - 1)
    rest_text = all_texts[1:]

    rows = []
    for family in FAMILIES:
        if family == "Meaning (SBERT)" and emb is None:
            continue
        kw = dict(texts_a=base_text, texts_b=rest_text, scale=scale)
        if emb is not None:
            kw.update(emb_a=np.repeat(emb[:1], len(rest_text), axis=0), emb_b=emb[1:])
        d = family_distance(family, base, rest, **kw)
        unrelated = float(np.mean(d[n - 1:])) if len(d) > n - 1 else np.nan
        for i, g in enumerate(gens[1:]):
            ret = 1 - d[i] / unrelated if unrelated and np.isfinite(unrelated) else np.nan
            rows.append(dict(family=family, generation=g, distance=float(d[i]),
                             unrelated_distance=unrelated, retention=float(ret)))
    return pd.DataFrame(rows)


# ── Measurement without heavy models ─────────────────────────────

def word_overlap(a, b):
    """Jaccard overlap of the word types of two texts (the RQ1 'Word choice' family)."""
    x, y = set(a.lower().split()), set(b.lower().split())
    return len(x & y) / max(len(x | y), 1)


def surface_metrics(texts):
    """Wording kept relative to T0, without loading any model."""
    rows = []
    for g in GENERATIONS:
        if not texts.get(g):
            continue
        words = texts[g].split()
        rows.append(dict(generation=g, words=len(words),
                         word_overlap=word_overlap(texts["T0"], texts[g]) if g != "T0" else 1.0))
    return pd.DataFrame(rows)


def style_features(texts):
    """The five stylometric features per generation (same definitions as src/features)."""
    from src.features.stylometric_features import (avg_sentence_length, punctuation_density)
    from src.features.lexical_features import avg_word_length, function_word_ratio, ttr

    fns = {"Type-token ratio": ttr, "Function-word ratio": function_word_ratio,
           "Mean sentence length": avg_sentence_length,
           "Punctuation per 100 words": punctuation_density,
           "Mean word length": avg_word_length}
    rows = []
    for g in GENERATIONS:
        if not texts.get(g):
            continue
        row = {"generation": g}
        row.update({name: float(fn(texts[g])) for name, fn in fns.items()})
        rows.append(row)
    return pd.DataFrame(rows)


# ── Rendering ────────────────────────────────────────────────────

def diff_html(reference, hypothesis, mode="hypothesis"):
    """
    Word-level diff as HTML. mode="hypothesis" highlights what the paraphrase introduced;
    mode="reference" highlights what the original lost.
    """
    ref, hyp = reference.split(), hypothesis.split()
    sm = difflib.SequenceMatcher(a=ref, b=hyp, autojunk=False)
    out = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if mode == "hypothesis":
            chunk, changed = hyp[j1:j2], tag in ("replace", "insert")
            bg = ADD_BG
        else:
            chunk, changed = ref[i1:i2], tag in ("replace", "delete")
            bg = DEL_BG
        if not chunk:
            continue
        text = html.escape(" ".join(chunk))
        out.append(f"<span style='background:{bg};border-radius:3px'>{text}</span>"
                   if changed else text)
    return ("<div style='line-height:1.65;font-size:0.92rem;white-space:pre-wrap'>"
            + " ".join(out) + "</div>")


def kept_share(reference, hypothesis):
    """Share of the paraphrase's words that are carried over from the original, positionally."""
    ref, hyp = reference.split(), hypothesis.split()
    sm = difflib.SequenceMatcher(a=ref, b=hyp, autojunk=False)
    same = sum(block.size for block in sm.get_matching_blocks())
    return same / max(len(hyp), 1)
