"""
tsne_umap.py
"Identity trajectory" figures: where do Human texts sit in stylistic space at T0, and where do they
sit after one to three paraphrase rounds, relative to the LLM-written originals ("machine region")?

Style space = the cached per-text style profiles from run_rq1 (function words, punctuation, POS,
dependency labels, tree depth, lexical richness, sentence shape, readability; text length
excluded), z-scored and capped at |z| = 5. The machine reference is a small sample of un-paraphrased LLM texts from the
train files (1,000 per domain, balanced across sources), parsed with the same profile code and
cached. Intervals are 95% bootstrap over documents (whole chains) and over the machine reference.

Quantitative companions (identity_trajectory_metrics.csv):
  dispersion       mean distance of a text to its generation's centroid (diversity of the cloud)
  d_human          distance of the generation's centroid to the Human T0 centroid
  d_machine        distance of the generation's centroid to the machine-reference centroid
  machine_share    share of texts whose nearest centroid is the machine one (Human T0 vs machine)
  silhouette_T0    silhouette of this generation vs. Human T0 (1 = fully separable)
All distances are Euclidean in the full z-scored style space (not the 2-D projection).

Usage (repository root):  python -m src.visualization.tsne_umap
"""

import os

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
from sklearn.metrics import silhouette_score

from src.data.load_data import load_chains, load_train
from src.features.profiles import text_profiles
from src.run_rq1 import text_table
from src.utils.config import RQ1_DIR, TSNE_FIG_DIR, SEED

SHOWN = ["chatgpt", "palm", "dipper"]
GEN_COLOR = {"T0": "#2a78d6", "T1": "#f0a030", "T2": "#e0603a", "T3": "#a01c1c"}
MACHINE_COLOR = "#52514e"
N_MACHINE_PER_DOMAIN = 1000          # the Human sample has 100 per domain: both are domain-balanced
N_BOOT = 1000
Z_CLIP = 5.0                        # rare words have near-zero Human variance: cap |z| so a few spikes
                                    # (z up to 400) cannot dominate distances or the PCA
MACHINE_CACHE = os.path.join(RQ1_DIR, "machine_reference_profiles_v2.parquet")


def _style_columns(profiles):
    return [c for c in profiles.columns if c != "n_words"]


def _sample_domain(g, n):
    """n texts from one domain, as even across the six LLM sources as availability allows."""
    per = n // g.source.nunique()
    take = pd.concat([x.sample(min(per, len(x)), random_state=SEED) for _, x in g.groupby("source")])
    rest = g.drop(take.index)
    return pd.concat([take, rest.sample(n - len(take), random_state=SEED)])


def machine_reference(refresh=False):
    """Profiles of un-paraphrased LLM texts (train split): N_MACHINE_PER_DOMAIN per domain."""
    if os.path.exists(MACHINE_CACHE) and not refresh:
        return pd.read_parquet(MACHINE_CACHE)
    train = load_train()
    train = train[(train.source != "Human") & (train.split == "train")]
    sample = pd.concat([_sample_domain(g, N_MACHINE_PER_DOMAIN) for _, g in train.groupby("domain")])
    prof = text_profiles(sample["text"].tolist())
    prof["source"] = sample["source"].values
    prof["domain"] = sample["domain"].values
    prof.to_parquet(MACHINE_CACHE, index=False)
    return prof


def _load():
    chains = load_chains(analysis_sample=True)
    texts_df = text_table(chains)
    profiles = pd.read_parquet(os.path.join(RQ1_DIR, "text_profiles.parquet"))
    assert len(texts_df) == len(profiles), "cache does not match the analysis sample"
    machine = machine_reference()
    cols = _style_columns(profiles)
    X = pd.concat([profiles[cols], machine[cols]], ignore_index=True).values
    ref = X[:len(profiles)][(texts_df.generation == "T0").values]     # Human T0 sets the scale
    mu, sd = ref.mean(0), ref.std(0)
    sd[sd == 0] = 1.0
    Z = np.clip((X - mu) / sd, -Z_CLIP, Z_CLIP)
    return texts_df, Z[:len(profiles)], Z[len(profiles):]


def _group(texts_df, p, g):
    return ((texts_df.generation == g) & ((texts_df.paraphraser == "original") if g == "T0"
                                          else (texts_df.paraphraser == p))).values


def _stats(Zg, Zh, Zm):
    """dispersion, distance to the Human / machine centroid, share nearer the machine centroid."""
    c, c_h, c_m = Zg.mean(0), Zh.mean(0), Zm.mean(0)
    near_m = (np.linalg.norm(Zg - c_m, axis=1) < np.linalg.norm(Zg - c_h, axis=1)).mean()
    return np.array([np.linalg.norm(Zg - c, axis=1).mean(), np.linalg.norm(c - c_h),
                     np.linalg.norm(c - c_m), near_m])


def trajectory_metrics(texts_df, Z, Zm, n_boot=N_BOOT):
    """Point estimates plus 95% bootstrap intervals (documents resampled with their whole chain,
    and the machine reference resampled too)."""
    t0 = _group(texts_df, None, "T0")
    order = {(d, k): i for i, (d, k) in enumerate(zip(texts_df.domain[t0], texts_df.key[t0]))}

    def aligned(m):          # rows of one group in the T0 document order, so documents pair up
        idx = [order[(d, k)] for d, k in zip(texts_df.domain[m], texts_df.key[m])]
        out = np.empty_like(Z[m]); out[idx] = Z[m]
        return out

    Zh = Z[t0][np.argsort([order[(d, k)] for d, k in zip(texts_df.domain[t0], texts_df.key[t0])])]
    groups = {(p, g): aligned(_group(texts_df, p, g)) for p in SHOWN for g in ["T0", "T1", "T2", "T3"]}
    rng = np.random.default_rng(SEED)
    boots = {k: [] for k in groups}
    for _ in range(n_boot):
        di = rng.integers(0, len(Zh), len(Zh))
        mi = rng.integers(0, len(Zm), len(Zm))
        for k, Zg in groups.items():
            boots[k].append(_stats(Zg[di], Zh[di], Zm[mi]))
    rows = []
    for (p, g), Zg in groups.items():
        est, b = _stats(Zg, Zh, Zm), np.array(boots[(p, g)])
        sil = np.nan if g == "T0" else silhouette_score(np.vstack([Zh, Zg]),
                                                        [0] * len(Zh) + [1] * len(Zg))
        row = dict(paraphraser=p, generation=g, n=len(Zg))
        for j, name in enumerate(["dispersion", "d_human", "d_machine", "machine_share"]):
            row[name] = est[j]
            row[name + "_lo"], row[name + "_hi"] = np.percentile(b[:, j], [2.5, 97.5])
        row["silhouette_T0"] = sil
        rows.append(row)
    return pd.DataFrame(rows)


def _scatter(ax, xy, texts_df, p, n_h, title):
    """Human T0 + machine reference + one paraphraser's T1-T3, in a shared 2-D projection."""
    h = xy[:n_h]
    mach = xy[n_h:]
    ax.scatter(*mach.T, s=9, c=MACHINE_COLOR, alpha=.35, label="LLM originals (machine)", lw=0)
    sel = {}
    for g in ["T0", "T1", "T2", "T3"]:
        m = ((texts_df.generation == g) & ((texts_df.paraphraser == "original") if g == "T0"
                                           else (texts_df.paraphraser == p))).values
        sel[g] = xy[:n_h][m]
    for g in ["T0", "T3"]:
        ax.scatter(*sel[g].T, s=9, c=GEN_COLOR[g], alpha=.45, label=f"Human {g}", lw=0)
    cents = np.array([sel[g].mean(0) for g in ["T0", "T1", "T2", "T3"]])
    ax.plot(*cents.T, c="k", lw=1.6, zorder=5)
    for g, c in zip(["T0", "T1", "T2", "T3"], cents):
        ax.scatter(*c, s=70, c=GEN_COLOR[g], edgecolor="k", zorder=6)
        ax.annotate(g, c, xytext=(5, 5), textcoords="offset points", fontsize=9, weight="bold",
                    zorder=7)
    ax.set_title(title)
    ax.set_xticks([]); ax.set_yticks([])


def plot_identity_trajectories(refresh=False):
    os.makedirs(TSNE_FIG_DIR, exist_ok=True)
    texts_df, Z, Zm = _load()
    metrics = trajectory_metrics(texts_df, Z, Zm)
    metrics.to_csv(os.path.join(TSNE_FIG_DIR, "identity_trajectory_metrics.csv"), index=False)

    # shared projections: fit on Human T0 + machine reference only, so paraphrases are *placed*
    # into the human/machine map rather than shaping it
    t0 = (texts_df.generation == "T0").values
    shown = np.isin(texts_df.paraphraser, SHOWN) | t0
    n_h = len(Z)
    pca = PCA(2, random_state=SEED).fit(np.vstack([Z[t0], Zm]))
    xy_pca = pca.transform(np.vstack([Z, Zm]))

    idx = np.where(shown)[0]
    stack = np.vstack([Z[idx], Zm])
    tsne = TSNE(2, perplexity=40, init="pca", random_state=SEED).fit_transform(stack)
    xy_tsne = np.full((len(Z) + len(Zm), 2), np.nan)
    xy_tsne[idx] = tsne[:len(idx)]
    xy_tsne[len(Z):] = tsne[len(idx):]

    for name, xy, extra in [("pca", xy_pca, f"PCA ({pca.explained_variance_ratio_.sum():.0%} var.)"),
                            ("tsne", xy_tsne, "t-SNE")]:
        fig, axes = plt.subplots(1, len(SHOWN), figsize=(5 * len(SHOWN), 4.6), sharex=True,
                                 sharey=True)
        for ax, p in zip(axes, SHOWN):
            row = metrics[(metrics.paraphraser == p) & (metrics.generation == "T3")].iloc[0]
            _scatter(ax, xy, texts_df, p, n_h,
                     f"{p}: T0→T3  ·  {row.machine_share:.0%} nearer machine")
        axes[0].legend(loc="lower left", fontsize=8, frameon=False)
        fig.suptitle(f"Identity trajectory of 700 Human documents, {extra}", y=1.0)
        fig.tight_layout()
        path = os.path.join(TSNE_FIG_DIR, f"identity_trajectory_{name}.png")
        fig.savefig(path, dpi=160, bbox_inches="tight")
        plt.close(fig)
        print("saved", path)

    # compression: dispersion by generation
    fig, ax = plt.subplots(figsize=(5.2, 3.8))
    for p in SHOWN:
        d = metrics[metrics.paraphraser == p]
        ax.errorbar(d.generation, d.dispersion, yerr=[d.dispersion - d.dispersion_lo,
                    d.dispersion_hi - d.dispersion], marker="o", capsize=3, label=p)
    ref_disp = np.linalg.norm(Zm - Zm.mean(0), axis=1).mean()
    ax.axhline(ref_disp, c=MACHINE_COLOR, ls="--", lw=1, label="LLM originals")
    ax.set_ylabel("mean distance to generation centroid\n(z-scored style space)")
    ax.set_title("Diversity of the Human cloud by generation (95% CI)")
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    path = os.path.join(TSNE_FIG_DIR, "identity_dispersion.png")
    fig.savefig(path, dpi=160)
    plt.close(fig)
    print("saved", path)
    return metrics


if __name__ == "__main__":
    print(plot_identity_trajectories().round(3).to_string())
