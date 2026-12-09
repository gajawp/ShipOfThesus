"""
app.py
The "Decay" dashboard for the Ship of Theseus audit.

Tab 1 (Style drift) is live: pick a document and a paraphraser and the app measures that one
document's T0 -> T3 chain on demand -- word-level diff, wording vs. meaning kept, the five
stylometric features, and the ten RQ1 feature families on the retention scale. Tabs 2-5 read the
pre-computed result tables in experiments/ and explain what each answers.

Run from the repository root:
    .venv/bin/python -m streamlit run streamlit_app/app.py
"""

import os
import sys

import numpy as np
import pandas as pd
import streamlit as st
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from streamlit_app.components import (DISPLAY, available_domains, chain_texts, diff_html,
                                      family_retention, kept_share, load_domain,
                                      paraphrasers_in, results, sbert_available, sbert_to_t0,
                                      spacy_available, style_features, surface_metrics,
                                      word_overlap)
from src.utils.config import GENERATIONS, SOURCES

st.set_page_config(page_title="Ship of Theseus - Decay Dashboard", page_icon="🚢",
                   layout="wide")

# Validated categorical palette (see dataviz validator: all checks pass, light mode).
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
TEXT = "#191919"
MUTED = "#666666"
GRID = "#e4e4e4"
# Generations are ordinal, so they get one hue light -> dark, not categorical hues.
GEN_RAMP = ["#cfe0f6", "#8fb8e8", "#4a8ad6", "#15509e"]

plt.rcParams.update({"axes.edgecolor": GRID, "axes.labelcolor": MUTED, "text.color": TEXT,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.grid": True,
                     "grid.color": GRID, "grid.linewidth": 0.7, "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": "white", "axes.facecolor": "white"})

R = results()


def fig_axes(w=7.0, h=3.2):
    fig, ax = plt.subplots(figsize=(w, h))
    return fig, ax


def show(fig):
    fig.tight_layout()
    st.pyplot(fig, width="stretch")
    plt.close(fig)


def missing(what, how):
    st.info(f"**{what}** has not been computed yet. Run `{how}` from the repository root.")


# ─────────────────────────────────────────────────────────────────
# Sidebar: document picker
# ─────────────────────────────────────────────────────────────────
st.sidebar.title("🚢 Ship of Theseus")
st.sidebar.caption("Measuring style decay and semantic retention under iterative LLM paraphrasing")

domains = available_domains()
if not domains:
    st.error("No processed corpus found. Run `python -m src.data.preprocess` first "
             "(see data/raw/README.md for the download).")
    st.stop()

dataset = st.sidebar.selectbox("Domain", [d for d, _ in domains],
                               format_func=lambda d: f"{dict(domains)[d]}  ({d})")
chains = load_domain(dataset)

sources = [s for s in SOURCES if s in set(chains["source"])]
source = st.sidebar.selectbox("Who wrote the original (T0)?", sources,
                              index=sources.index("Human") if "Human" in sources else 0)
subset = chains[chains["source"] == source].reset_index(drop=True)

paraphrasers = paraphrasers_in(subset)
paraphraser = st.sidebar.selectbox("Paraphraser", paraphrasers,
                                   format_func=lambda p: DISPLAY.get(p, p))

complete = subset[subset[[f"{paraphraser}_{g}" for g in GENERATIONS[1:]]].notna().all(axis=1)]
complete = complete[complete["T0"].str.split().str.len() >= 30].reset_index(drop=True)
if complete.empty:
    st.error("No complete T0–T3 chain for this combination.")
    st.stop()

complete["words"] = complete["T0"].str.split().str.len()

# A domain/source/paraphraser combination can offer hundreds of chains, so the picker is
# narrowed by length first and can be rolled at random — handy when demonstrating live, and
# honest, because the document is then not one we chose to flatter the result.
lo, hi = int(complete.words.min()), int(complete.words.max())
if lo < hi:
    floor = st.sidebar.slider("Minimum length (words)", lo, hi, min(lo, 120) if hi > 120 else lo,
                              help="Short texts give noisy per-document estimates.")
    pool = complete[complete.words >= floor].reset_index(drop=True)
else:
    pool = complete
if pool.empty:
    pool = complete

state_key = f"doc::{dataset}::{source}::{paraphraser}::{len(pool)}"
if st.sidebar.button("🎲  Roll a random document", width="stretch"):
    st.session_state[state_key] = int(np.random.default_rng().integers(len(pool)))
start = min(st.session_state.get(state_key, 0), len(pool) - 1)

idx = st.sidebar.selectbox(f"Document  ({len(pool):,} of {len(complete):,})", pool.index,
                           index=start,
                           format_func=lambda i: f"{pool.at[i, 'key']}  "
                                                 f"({pool.at[i, 'words']} words)")
st.sidebar.caption("Type in the box to jump to a document key, or roll one at random.")
row = pool.loc[idx]
texts = chain_texts(row, paraphraser)

st.sidebar.divider()
st.sidebar.caption(
    "Tab 1 measures this one document live. The other tabs show the corpus-level results "
    "from `experiments/`.")

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["Style drift (live)", "RQ1 · Style vs. content", "RQ2 · Point of no return",
     "RQ3 · Paraphraser fingerprint", "The paradox"])


# ─────────────────────────────────────────────────────────────────
# Tab 1 - live style drift for one document
# ─────────────────────────────────────────────────────────────────
with tab1:
    st.subheader(f"{row['key']} · {source} original, paraphrased by {DISPLAY.get(paraphraser)}")

    surf = surface_metrics(texts)
    sb = sbert_to_t0(texts) if sbert_available() is True else {}

    cols = st.columns(4)
    for col, g in zip(cols, GENERATIONS):
        s = surf[surf.generation == g].iloc[0]
        with col:
            st.markdown(f"**{g}**" + ("  ·  original" if g == "T0" else ""))
            st.metric("Wording kept (word overlap)", f"{s.word_overlap:.0%}",
                      delta=None if g == "T0" else
                      f"{s.word_overlap - surf.iloc[0].word_overlap:+.0%}")
            if sb:
                st.metric("Meaning kept (SBERT)", f"{sb.get(g, float('nan')):.2f}")
            st.caption(f"{int(s.words)} words")

    if sbert_available() is not True:
        st.caption("SBERT is not available, so meaning is not measured here "
                   "(`pip install sentence-transformers`).")

    st.markdown("#### Wording kept vs. meaning kept")
    fig, ax = fig_axes(7.0, 2.8)
    x = range(len(GENERATIONS))
    ax.plot(x, surf.word_overlap, marker="o", ms=8, lw=2, color=SERIES[0], label="Wording kept")
    ax.annotate("Wording kept", (3, surf.word_overlap.iloc[-1]), textcoords="offset points",
                xytext=(6, 0), color=SERIES[0], fontsize=8.5, va="center")
    if sb:
        vals = [sb.get(g, np.nan) for g in GENERATIONS]
        ax.plot(x, vals, marker="o", ms=8, lw=2, color=SERIES[1], label="Meaning kept (SBERT)")
        ax.annotate("Meaning kept", (3, vals[-1]), textcoords="offset points", xytext=(6, 0),
                    color=SERIES[1], fontsize=8.5, va="center")
    ax.set_xticks(list(x), GENERATIONS)
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Share kept, relative to T0")
    ax.legend(frameon=False, loc="lower left", fontsize=8.5)
    ax.margins(x=0.12)
    show(fig)

    st.markdown("#### Read the planks being replaced")
    left, right = st.columns(2)
    compare = st.radio("Compare T0 with", GENERATIONS[1:], horizontal=True, index=2,
                       key="diff_gen")
    with left:
        st.markdown(f"**T0 — the original.** Red = words this document lost by {compare}.")
        st.markdown(diff_html(texts["T0"], texts[compare], mode="reference"),
                    unsafe_allow_html=True)
    with right:
        st.markdown(f"**{compare} — after "
                    f"{GENERATIONS.index(compare)} round(s) of {DISPLAY.get(paraphraser)}.** "
                    f"Green = words that were not in T0.")
        st.markdown(diff_html(texts["T0"], texts[compare], mode="hypothesis"),
                    unsafe_allow_html=True)
    st.caption(f"Word types shared with T0: {word_overlap(texts['T0'], texts[compare]):.0%}  ·  "
               f"words carried over in sequence: {kept_share(texts['T0'], texts[compare]):.0%}")

    st.markdown("#### Stylometric features along the chain")
    feats = style_features(texts)
    fcols = [c for c in feats.columns if c != "generation"]
    fig, axes = plt.subplots(1, len(fcols), figsize=(11.5, 2.5))
    for ax, name in zip(axes, fcols):
        ax.plot(range(len(feats)), feats[name], marker="o", ms=6, lw=2, color=SERIES[0])
        ax.set_xticks(range(len(feats)), feats.generation)
        ax.set_title(name, fontsize=8.5, color=TEXT)
        ax.tick_params(labelsize=7.5)
    show(fig)
    with st.expander("Table view — stylometric features"):
        st.dataframe(feats.set_index("generation").round(3), width="stretch")

    st.markdown("#### Which feature families does this document lose first?")
    st.caption("Retention is on the RQ1 scale: 1 = unchanged, 0 = as far from T0 as an unrelated "
               "document of the same domain, below 0 = further still. Computed live for this "
               "document against 5 unrelated same-domain documents.")
    if spacy_available() is not True:
        st.info("The spaCy parser is not available, so the feature families are not computed "
                "here. Install it with `python -m spacy download en_core_web_sm`.")
    elif st.button("Measure the feature families for this document", type="primary"):
        # idx indexes the length-filtered pool, not `complete`, so exclude this document by key.
        others = complete[complete["key"] != row["key"]]["T0"]
        partners = (others.sample(5, random_state=0).tolist() if len(others) > 5
                    else others.tolist())
        fam = family_retention(texts, partners)
        order = (fam[fam.generation == "T3"].sort_values("retention").family.tolist()
                 if "T3" in set(fam.generation) else sorted(fam.family.unique()))
        fig, ax = fig_axes(7.4, 0.42 * len(order) + 1.2)
        height = 0.26
        for k, g in enumerate(GENERATIONS[1:]):
            part = fam[fam.generation == g].set_index("family").reindex(order)
            ax.barh(np.arange(len(order)) + (1 - k) * height, part.retention, height * 0.92,
                    color=GEN_RAMP[k + 1], label=g, zorder=3)
        ax.axvline(0, color=MUTED, lw=1)
        ax.axvline(1, color=GRID, lw=1, ls=":")
        ax.set_yticks(range(len(order)), order)
        ax.set_xlabel("Retention  (1 = unchanged, 0 = an unrelated document)")
        ax.legend(title="Generation", frameon=False, fontsize=8.5, title_fontsize=8.5)
        ax.grid(axis="y", visible=False)
        show(fig)
        st.dataframe(fam.pivot(index="family", columns="generation", values="retention")
                     .reindex(order).round(3), width="stretch")
        st.caption("One document is noisy — the corpus-level answer is in the RQ1 tab.")


# ─────────────────────────────────────────────────────────────────
# Tab 2 - RQ1
# ─────────────────────────────────────────────────────────────────
with tab2:
    st.subheader("RQ1 · Which planks are replaced first?")
    st.caption("Stylistic features vs. semantic content across T1–T3, over 700 human-written "
               "documents (100 per domain).")

    base, ret = R["baseline"], R["retention"]
    if base is None:
        missing("The baseline table", "python -m src.run_baseline --all")
    else:
        st.markdown("#### Wording is discarded far faster than meaning")
        ps = [p for p in base.paraphraser.unique() if p in DISPLAY][:8]
        fig, ax = fig_axes(7.4, 3.4)
        for i, p in enumerate(ps):
            q = base[base.paraphraser == p].set_index("generation").reindex(GENERATIONS)
            ax.plot(q.bleu, q.sbert_cosine, marker="o", ms=6, lw=1.8, color=SERIES[i % len(SERIES)],
                    label=DISPLAY.get(p, p), zorder=3)
            ax.annotate(DISPLAY.get(p, p), (q.bleu.iloc[-1], q.sbert_cosine.iloc[-1]),
                        textcoords="offset points", xytext=(5, -3), fontsize=7.5, color=MUTED)
        lim = np.linspace(0, 1, 2)
        ax.plot(lim, lim, ls=":", color=MUTED, lw=1)
        ax.set_xlabel("Wording kept (BLEU-4)")
        ax.set_ylabel("Meaning kept (SBERT)")
        ax.set_ylim(0.6, 1.02)
        ax.legend(frameon=False, fontsize=8, ncol=2, loc="lower right")
        show(fig)
        st.caption("Every path stays far above the dotted identity line: at equal wording loss, "
                   "much more meaning survives. Points run T0 (top right) → T3.")
        with st.expander("Table view — similarity by paraphraser and generation"):
            st.dataframe(base.round(3), width="stretch", hide_index=True)

    if ret is None:
        missing("The RQ1 retention table", "python -m src.run_rq1")
    else:
        st.markdown("#### Retention by feature family")
        p = st.selectbox("Paraphraser", [x for x in ret.paraphraser.unique() if x in DISPLAY],
                         format_func=lambda x: DISPLAY.get(x, x), key="rq1_p")
        q = ret[ret.paraphraser == p]
        order = q[q.generation == "T3"].sort_values("retention").family.tolist()
        fig, ax = fig_axes(7.4, 0.42 * len(order) + 1.2)
        height = 0.26
        for k, g in enumerate(GENERATIONS[1:]):
            part = q[q.generation == g].set_index("family").reindex(order)
            ax.barh(np.arange(len(order)) + (1 - k) * height, part.retention, height * 0.92,
                    color=GEN_RAMP[k + 1], label=g, zorder=3,
                    xerr=[part.retention - part.ci_low, part.ci_high - part.retention],
                    error_kw=dict(lw=0.8, ecolor=MUTED))
        ax.axvline(0, color=MUTED, lw=1)
        ax.set_yticks(range(len(order)), order)
        ax.set_xlabel("Retention at each generation (95% bootstrap CI)")
        ax.legend(title="Generation", frameon=False, fontsize=8.5, title_fontsize=8.5)
        ax.grid(axis="y", visible=False)
        show(fig)
        st.caption("Meaning (SBERT) is the most retained family for every LLM paraphraser, while "
                   "every style family falls close to — or past — the unrelated-document line.")
        with st.expander("Table view — retention"):
            st.dataframe(q.pivot(index="family", columns="generation", values="retention")
                         .reindex(order).round(3), width="stretch")


# ─────────────────────────────────────────────────────────────────
# Tab 3 - RQ2
# ─────────────────────────────────────────────────────────────────
with tab3:
    st.subheader("RQ2 · At which generation is the author lost?")
    decay, ponr = R["decay"], R["ponr"]
    if decay is None:
        missing("The RQ2 tables", "python -m src.run_rq2")
    else:
        model = st.selectbox("Attribution model", sorted(decay.model.unique()), key="rq2_m")
        src = decay[(decay.task == "source7") & (decay.model == model)]
        src = src[src.paraphraser.isin([p for p in DISPLAY if p in set(src.paraphraser)])]

        st.markdown("#### Attribution retention along the chain")
        fig, ax = fig_axes(7.4, 3.4)
        for i, p in enumerate(sorted(src.paraphraser.unique(),
                                     key=lambda x: list(DISPLAY).index(x))):
            q = src[src.paraphraser == p].set_index("generation").reindex(GENERATIONS)
            ax.plot(range(4), q.attribution_retention, marker="o", ms=6, lw=1.8,
                    color=SERIES[i % len(SERIES)], label=DISPLAY.get(p, p), zorder=3)
        ax.axhline(0.5, ls="--", color=MUTED, lw=1)
        ax.text(0.02, 0.52, "point of no return: half the signal gone", fontsize=7.5, color=MUTED)
        ax.set_xticks(range(4), GENERATIONS)
        ax.set_ylim(0, 1.05)
        ax.set_ylabel("Attribution retention\n(1 = as attributable as T0, 0 = chance)")
        ax.legend(frameon=False, fontsize=8, ncol=2)
        show(fig)

        if ponr is not None:
            st.markdown("#### Where each paraphraser crosses the line")
            t = ponr[(ponr.task == "source7") & (ponr.model == model)]
            t = t[t.paraphraser.isin(DISPLAY)][["paraphraser", "point_of_no_return", "A_T1",
                                                "A_T2", "A_T3", "share_of_loss_at_T1"]]
            t = t.assign(paraphraser=t.paraphraser.map(DISPLAY))
            st.dataframe(t.round(3), width="stretch", hide_index=True)
            st.caption("`share_of_loss_at_T1` — the fraction of the whole three-round loss that "
                       "has already happened after a single pass.")

        sp = R["self_paraphrase"]
        if sp is not None:
            st.markdown("#### Is identity erased, or overwritten?")
            q = sp[sp.model == model]
            fig, ax = fig_axes(7.4, 3.0)
            for i, (p, part) in enumerate(q.groupby("paraphraser")):
                part = part.set_index("generation").reindex(GENERATIONS)
                ax.plot(range(4), part.recall_own, marker="o", ms=7, lw=2.2,
                        color=SERIES[i], label=f"{DISPLAY.get(p, p)} → its own source "
                                               f"({part.own_source.dropna().iloc[0]})")
                ax.plot(range(4), part.recall_others, marker="o", ms=6, lw=1.6, ls="--",
                        color=SERIES[i], alpha=0.75,
                        label=f"{DISPLAY.get(p, p)} → all other sources")
            ax.axhline(1 / 7, ls=":", color=MUTED, lw=1)
            ax.text(0.02, 1 / 7 + 0.02, "chance", fontsize=7.5, color=MUTED)
            ax.set_xticks(range(4), GENERATIONS)
            ax.set_ylim(0, 1.0)
            ax.set_ylabel("Recall of the true source")
            ax.legend(frameon=False, fontsize=7.5, loc="center left")
            show(fig)
            st.caption("Solid = texts whose original author is the paraphraser's own model. "
                       "Those stay (or become more) attributable while every other author "
                       "collapses — the signature is **replaced**, not merely erased.")
            with st.expander("Table view — self-paraphrase"):
                st.dataframe(q.round(3), width="stretch", hide_index=True)

        os_ = R["open_set"]
        if os_ is not None:
            st.markdown("#### Is the pull to OpenAI just a forced choice?")
            st.caption("The closed-set model must name one of seven sources. Here it may answer "
                       "\"unknown\" when its confidence falls below a threshold calibrated to "
                       "reject 10% of un-paraphrased validation texts.")
            st.dataframe(os_[["paraphraser", "generation", "rejection_rate", "accuracy_accepted",
                              "openai_share_closed", "openai_share_accepted"]].round(3),
                         width="stretch", hide_index=True)


# ─────────────────────────────────────────────────────────────────
# Tab 4 - RQ3
# ─────────────────────────────────────────────────────────────────
with tab4:
    st.subheader("RQ3 · Does the paraphraser leave a fingerprint?")
    conf, per_class = R["pid_confusion"], R["pid_per_class"]
    if conf is None:
        missing("The RQ3 tables", "python -m src.attribution.paraphraser_id")
    else:
        conf = conf.set_index(conf.columns[0])
        labels = list(conf.columns)
        names = [DISPLAY.get(l, l) for l in labels]
        st.markdown("#### Naming the paraphraser from style features alone")
        fig, ax = plt.subplots(figsize=(5.6, 4.8))
        m = conf.loc[labels, labels].to_numpy(float)
        im = ax.imshow(m, cmap="Blues", vmin=0, vmax=1)
        ax.set_xticks(range(len(labels)), names, rotation=40, ha="right")
        ax.set_yticks(range(len(labels)), names)
        for i in range(len(labels)):
            for j in range(len(labels)):
                ax.text(j, i, f"{m[i, j]:.2f}", ha="center", va="center", fontsize=8,
                        color="white" if m[i, j] > 0.5 else TEXT)
        ax.set_xlabel("Predicted"); ax.set_ylabel("True")
        ax.grid(visible=False)
        fig.colorbar(im, ax=ax, shrink=0.8, label="Share of the true class")
        show(fig)

        c1, c2 = st.columns(2)
        with c1:
            if per_class is not None:
                st.markdown("**Recall per paraphraser**")
                st.dataframe(per_class.assign(paraphraser=per_class.paraphraser.map(DISPLAY))
                             .round(3), width="stretch", hide_index=True)
        with c2:
            gen = R["pid_generation"]
            if gen is not None:
                st.markdown("**Does the signature strengthen with each round?**")
                fig, ax = fig_axes(3.4, 2.4)
                ax.bar(gen.generation, gen.accuracy, color=GEN_RAMP[1:], zorder=3, width=0.6)
                for i, v in enumerate(gen.accuracy):
                    ax.text(i, v + 0.012, f"{v:.0%}", ha="center", fontsize=8.5, color=TEXT)
                ax.axhline(1 / 6, ls=":", color=MUTED, lw=1)
                ax.set_ylim(0, 0.72)
                ax.set_ylabel("Accuracy")
                ax.grid(axis="x", visible=False)
                show(fig)

        feats = R["pid_features"]
        if feats is not None:
            st.markdown("#### Which features carry the fingerprint?")
            best = (feats.sort_values("accuracy").groupby("features", sort=False).tail(1)
                    .sort_values("accuracy"))
            fig, ax = fig_axes(7.0, 2.8)
            ax.barh(best.features, best.accuracy, color=SERIES[0], zorder=3, height=0.6)
            for y, (v, n) in enumerate(zip(best.accuracy, best.n_features)):
                ax.text(v + 0.008, y, f"{v:.0%}  ({n} features)", va="center", fontsize=8,
                        color=TEXT)
            ax.axvline(1 / 6, ls=":", color=MUTED, lw=1)
            ax.set_xlim(0, 0.78)
            ax.set_xlabel("Test accuracy (dotted = chance, 1/6)")
            ax.grid(axis="y", visible=False)
            show(fig)

        cd = R["pid_cross_domain"]
        if cd is not None:
            st.markdown("#### Does the fingerprint survive an unseen domain?")
            st.caption("Leave-one-domain-out: trained on six domains, tested on the seventh, so "
                       "the model cannot be reading a domain cue.")
            fig, ax = fig_axes(7.0, 2.8)
            models_ = sorted(cd.model.unique())
            doms = sorted(cd.held_out_domain.unique())
            width = 0.8 / len(models_)
            for i, m in enumerate(models_):
                q = cd[cd.model == m].set_index("held_out_domain").reindex(doms)
                ax.bar(np.arange(len(doms)) + i * width, q.accuracy, width * 0.9,
                       color=SERIES[i], label=m, zorder=3)
            ax.axhline(1 / 6, ls=":", color=MUTED, lw=1)
            ax.text(-0.4, 1 / 6 + 0.012, "chance", fontsize=7.5, color=MUTED)
            ax.set_xticks(np.arange(len(doms)) + width / 2, doms)
            ax.set_ylabel("Accuracy on the held-out domain")
            ax.legend(frameon=False, fontsize=8.5)
            ax.grid(axis="x", visible=False)
            show(fig)
            with st.expander("Table view — cross-domain transfer"):
                st.dataframe(cd.round(3), width="stretch", hide_index=True)


# ─────────────────────────────────────────────────────────────────
# Tab 5 - synthesis
# ─────────────────────────────────────────────────────────────────
with tab5:
    st.subheader("The paradox of authorial identity")
    st.markdown("""
If every linguistic plank is replaced by a machine but the meaning stays, who is the author?
The three research questions give an empirical answer rather than a philosophical one.
""")
    c1, c2, c3 = st.columns(3)
    c1.metric("Meaning kept after 3 ChatGPT rounds", "0.89 SBERT", "−11% from T0")
    c2.metric("Wording kept after 3 ChatGPT rounds", "0.14 BLEU-4", "−86% from T0")
    c3.metric("Attribution signal left after 1 round", "22%", "−78% from T0",
              delta_color="inverse")

    st.markdown("""
**1. The hull survives; the planks do not.** Meaning is the single most retained feature family
for every LLM paraphraser, while all ten style families fall to the level of an unrelated
author — most of it in the *first* pass.

**2. The author is lost early.** For ChatGPT and DIPPER, attribution models lose more than half
their above-chance signal at T1. Only paraphrasers that leave most sentences untouched keep the
author recognisable to T3.

**3. The replacement has its own identity.** The texts do not scatter at random: they are pulled
towards the paraphraser's own model, the paraphraser can be named from style alone well above
chance — including in a domain the classifier never saw — and the signature *strengthens* with
each round.

So the answer is not that authorship simply dissolves. One author is swapped for another: the
original author's style is the set of planks being replaced, and the paraphraser's style is the
new wood. What the ship keeps is its cargo — the meaning — not its identity.
""")
    tr = R["trajectory"]
    if tr is not None:
        st.markdown("#### The text does not move into the machine region — it forms a third one")
        p = st.selectbox("Paraphraser", [x for x in tr.paraphraser.unique() if x in DISPLAY],
                         format_func=lambda x: DISPLAY.get(x, x), key="syn_p")
        q = tr[tr.paraphraser == p].set_index("generation").reindex(GENERATIONS)
        fig, ax = fig_axes(7.0, 3.0)
        ax.plot(range(4), q.d_human, marker="o", ms=7, lw=2, color=SERIES[0],
                label="Distance from the human-written originals")
        ax.fill_between(range(4), q.d_human_lo, q.d_human_hi, color=SERIES[0], alpha=0.15)
        ax.plot(range(4), q.d_machine, marker="o", ms=7, lw=2, color=SERIES[1],
                label="Distance from the LLM-written originals")
        ax.fill_between(range(4), q.d_machine_lo, q.d_machine_hi, color=SERIES[1], alpha=0.15)
        ax.set_xticks(range(4), GENERATIONS)
        ax.set_ylabel("Distance between centroids\n(z-scored style space)")
        ax.legend(frameon=False, fontsize=8.5)
        show(fig)
        st.caption("Paraphrasing moves text away from human writing **and** away from "
                   "un-paraphrased machine writing: it is its own region of style space.")
        with st.expander("Table view — identity trajectory"):
            st.dataframe(q.round(3), width="stretch")

    st.divider()
    st.caption("Team 5 · Northeastern University · Ship of Theseus corpus (Tripto et al., "
               "ACL 2024). Code and results: see the repository README.")
