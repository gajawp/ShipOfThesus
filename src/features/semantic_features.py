"""
semantic_features.py
Document embeddings (SBERT) for every T0-T3 text of a chain table, cached to disk.

Similarity *scores* against T0 live in src/similarity/sbert_similarity.py; this module produces
the raw vectors that the identity-trajectory figures (src/visualization/tsne_umap.py) and the RQ1
"Meaning" family (src/features/profiles.py) consume, so that a chain is embedded once and reused.

Embeddings use the chunked encoder, so documents longer than the model's 256-word-piece window are
covered in full rather than truncated.

Usage (repository root):
    python -m src.features.semantic_features              # Human chains, all paraphrasers
    python -m src.features.semantic_features --paraphraser chatgpt
"""

import argparse
import os

import numpy as np

from src.similarity.sbert_similarity import SBERT_METHOD, encode_texts
from src.utils.config import GENERATIONS, RQ1_DIR


def embed_generations(chains, paraphraser, batch_size=64):
    """
    Embed T0 and T1-T3 of `paraphraser` for every row of `chains`.

    Parameters
    ----------
    chains : pd.DataFrame   as returned by src.data.load_data.load_chains
                            (columns T0 and "<paraphraser>_T1..T3")
    paraphraser : str

    Returns
    -------
    dict  {"T0": ndarray (n, d), "T1": ..., "T2": ..., "T3": ...}; rows align with `chains`.
    """
    out = {}
    for generation in GENERATIONS:
        column = "T0" if generation == "T0" else f"{paraphraser}_{generation}"
        if column not in chains.columns:
            raise KeyError(f"{column} not in the chain table")
        texts = chains[column].fillna("").tolist()
        out[generation] = encode_texts(texts, batch_size=batch_size)
    return out


def cache_path(paraphraser):
    return os.path.join(RQ1_DIR, f"sbert_{paraphraser}.npz")


def load_or_embed(chains, paraphraser, refresh=False, batch_size=64):
    """Embeddings for one paraphraser, cached as an .npz next to the other RQ1 caches.

    The cache records the encoding method and the number of rows; a mismatch forces a refresh, so
    a change to the chunking strategy can never be read back as if it were the old one."""
    path = cache_path(paraphraser)
    if os.path.exists(path) and not refresh:
        cached = np.load(path, allow_pickle=False)
        if (str(cached["method"]) == SBERT_METHOD
                and int(cached["n_rows"]) == len(chains)):
            return {g: cached[g] for g in GENERATIONS}
    embeddings = embed_generations(chains, paraphraser, batch_size)
    os.makedirs(RQ1_DIR, exist_ok=True)
    np.savez_compressed(path, method=np.array(SBERT_METHOD), n_rows=np.array(len(chains)),
                        **embeddings)
    return embeddings


def main():
    from src.data.load_data import load_chains
    from src.utils.config import EXCLUDED_PARAPHRASERS, PARAPHRASERS

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paraphraser", default=None, help="One paraphraser (default: all)")
    parser.add_argument("--refresh", action="store_true", help="Ignore the cache")
    args = parser.parse_args()

    chains = load_chains(analysis_sample=True)
    targets = ([args.paraphraser] if args.paraphraser
               else [p for p in PARAPHRASERS if p not in EXCLUDED_PARAPHRASERS])
    for p in targets:
        emb = load_or_embed(chains, p, refresh=args.refresh)
        print(f"{p:<16} " + "  ".join(f"{g} {emb[g].shape}" for g in GENERATIONS))


if __name__ == "__main__":
    main()
