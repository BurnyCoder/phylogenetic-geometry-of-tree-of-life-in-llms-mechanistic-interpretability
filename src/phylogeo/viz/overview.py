"""The whole study in one 16:9 image (for a social-media post and the top of the README).

Global context: ``site.build_site`` calls :func:`overview_png`, so ``python -m phylogeo.verification --render-only``
redraws it from the saved results. Every number and verdict is read from ``results/`` (the independent replay in
``results/scientific-verification/`` and the archived examples); the only fixed text is the question, the method
description and the panel titles. Drawn with matplotlib (Agg backend) in the palette of the interactive figures.
"""

from __future__ import annotations

from pathlib import Path

from phylogeo.config import RESULTS_DIR
from phylogeo.viz.figures import BLUE, GRAY, INK, INK2, MUTED, ORANGE, STATUS


def example_triple(names: tuple[str, str, str] = ("lion", "cheetah", "wolf")) -> tuple[tuple[str, str], str]:
    """(sister pair, outgroup) of a three-species example, read from the frozen reference tree: the pair whose
    last common ancestor is deepest. Used only to draw the schematic of panel 1."""
    from itertools import combinations

    from phylogeo.phases import load_species

    df, tree = load_species()
    idx = {n: int(df.index[df["common_name"] == n][0]) for n in names}
    pair = max(combinations(names, 2), key=lambda p: tree.depth[tree.lca[idx[p[0]], idx[p[1]]]])
    return pair, next(n for n in names if n not in pair)


def verdict_lines() -> list[tuple[str, str]]:
    """(status, short statement) pairs for panel 4, each computed from the replayed statistics."""
    from phylogeo.verification.publication import NAMES, assemble, num, status_of
    from phylogeo.verification.statistics import CONTROLS, MAIN

    g, _, o, decisions = assemble()
    ledger = {row[0]: row[4] for row in decisions["hypotheses"]}
    family, order = g["family"], g["order"]
    others = [k for k in family if k != MAIN]
    probe = o["exploratory"]["probe"]
    worst = lambda keys: "negative" if any(status_of(ledger[k]) == "negative" for k in keys) else "positive"
    fragile = [NAMES[k] for k in CONTROLS if order[k]["difference_ci"][0] <= 0]
    return [
        ("positive" if decisions["H1"] else "negative",
         f"Closest relatives placed closest within groups: {num(g['models'][MAIN]['crossfit'])} cross-fitted vs "
         "chance 0.333 (H1)"),
        ("positive" if all(family[k]["difference_ci"][0] > 0 for k in others) else "negative",
         f"Ahead of all {len(others)} required controls when resampling families"),
        ("negative" if fragile else "positive",
         "Margin over the untrained networks survives resampling whole orders"),
        (worst(["S1", "S2"]), "Overall tree distance (S1) and fine splits within orders (S2)"),
        (worst(["S3", "S4"]), "Wins where spelling or word co-occurrence points the wrong way (S3, S4)"),
        ("negative" if probe["class_blob"]["test_test_pearson"][0] >= probe["model"]["test_test_pearson"][0]
         else "positive", "A linear probe separates fine phylogeny from broad groups"),
        (status_of(ledger["C-swap"]), "Causal subspace swap changes answers as predicted (C-swap)"),
    ]


def draw_triple(ax, names: tuple[tuple[str, str], str], fs: float, lw: float = 2, y_tip: float = 0.40,
                y_pair: float = 0.62, y_root: float = 0.80) -> None:
    """Rooted-triple schematic in axes coordinates: the sister pair joins at ``y_pair``, the outgroup at ``y_root``.
    Shared by the overview and the poster (``viz/poster.py``)."""
    (a, b), c = names
    tips = {a: 0.18, b: 0.42, c: 0.80}
    for name, x in tips.items():
        ax.text(x, y_tip, name, ha="center", va="top", fontsize=fs, color=INK)
    line, top = dict(color=INK2, lw=lw), y_tip + 0.05
    ax.plot([tips[a], tips[a], tips[b], tips[b]], [top, y_pair, y_pair, top], **line)  # sister pair
    mid = (tips[a] + tips[b]) / 2
    ax.plot([mid, mid, tips[c], tips[c]], [y_pair, y_root, y_root, top], **line)  # outgroup joins higher up


def draw_forest(ax, family: dict, fs: float, ms: float = 9, lw: float = 3) -> None:
    """Triplet accuracy (dot) and family-block 95% CI (bar) of the model and every required control, with the chance
    line; blue = this model, gray = untrained networks, orange = name statistics (the interactive figures' palette)."""
    from phylogeo.verification.publication import NAMES, num
    from phylogeo.verification.statistics import CONTROLS, MAIN

    keys = list(family)[::-1]
    for y, k in enumerate(keys):
        col = BLUE if k == MAIN else GRAY if k in CONTROLS else ORANGE
        lo, hi = family[k]["ci"]
        ax.plot([lo, hi], [y, y], color=col, lw=lw, solid_capstyle="round")
        ax.plot(family[k]["ta"], y, "o", color=col, ms=ms, mec="white", mew=ms / 7.5)
        ax.text(hi + 0.006, y, num(family[k]["ta"]), va="center", fontsize=fs * 0.91, color=INK2)
    ax.set_ylim(-0.6, len(keys) - 0.2)
    ax.axvline(1 / 3, color=MUTED, ls="--", lw=lw * 0.4)
    ax.text(1 / 3, len(keys) - 0.45, " chance 1/3", fontsize=fs * 0.87, color=MUTED, va="center")
    ax.set_yticks(range(len(keys)), [NAMES[k] for k in keys], fontsize=fs)
    ax.set_xlabel("triplet accuracy within groups (dot) with family-block 95% CI", fontsize=fs * 0.96)
    ax.tick_params(axis="x", labelsize=fs * 0.87)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)


def overview_png(path: Path) -> Path:
    """Four panels: the test, the pipeline, the primary comparison with its intervals, and the verdicts."""
    import json

    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    from phylogeo.prompts import TEMPLATES
    from phylogeo.verification.publication import NAMES
    from phylogeo.verification.statistics import CONTROLS, MAIN, OUT, read_json

    g = read_json(OUT / "geometry.json")
    family, layer = g["family"], g["models"][MAIN]["layer"]
    n_species = g["frozen"]["species"]["n_rows"]
    examples = json.loads((RESULTS_DIR / MAIN / "examples/neighbors.json").read_text(encoding="utf-8"))
    lion = next(q for q in examples["queries"] if q["name"] == "lion")["neighbors"]
    triple = example_triple()
    (a, b), c = triple

    fig = plt.figure(figsize=(16, 9), dpi=120, facecolor="white")
    fig.text(0.03, 0.94, "Do language models arrange animals along the tree of life?", fontsize=25, weight="bold",
             color=INK, va="center")
    fig.text(0.03, 0.895, f"Hidden states of Qwen3.5-2B for {n_species} English animal names, compared with the Open "
             "Tree of Life  ·  Libor “Burny” Burian, Hypercurious Lab", fontsize=13, color=INK2, va="center")

    def panel(rect, title):
        ax = fig.add_axes(rect)
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis("off")
        ax.text(0, 1, title, fontsize=15, weight="bold", color=INK, va="top")
        return ax

    # 1. The test: a rooted triple drawn from the reference tree.
    ax = panel([0.03, 0.50, 0.36, 0.34], "1  The test")
    draw_triple(ax, triple, fs=13)
    ax.text(0.0, 0.20, f"Three animals from one broad group. Correct when the two closest relatives\n"
            f"({a}, {b}) are nearest in the model's hidden space. Chance is 1/3.", fontsize=11.5, color=INK2, va="top")

    # 2. The pipeline.
    ax = panel([0.03, 0.05, 0.36, 0.41], "2  The pipeline")
    steps = [f"Name in {len(TEMPLATES)} sentence frames, e.g. “{TEMPLATES[6].format(name='lion')}”",
             f"Qwen3.5-2B residual stream, last name token, layer {layer}",
             "Centre per frame, average frames, cosine distance",
             "Score triples against the Open Tree topology; compare with controls"]
    for i, text in enumerate(steps):
        y = 0.80 - i * 0.215
        ax.add_patch(FancyBboxPatch((0.015, y - 0.075), 0.965, 0.15, boxstyle="round,pad=0.01", fc="#e8f0fb",
                                    ec="#9fb7d6", lw=1))
        ax.text(0.035, y, text, fontsize=11.5, color=INK, va="center")
        if i:
            ax.add_patch(FancyArrowPatch((0.49, y + 0.14), (0.49, y + 0.078), arrowstyle="-|>", mutation_scale=12,
                                         color=MUTED, lw=1.2))

    # 3. Primary comparison: triplet accuracy with family-block intervals.
    draw_forest(fig.add_axes([0.58, 0.46, 0.39, 0.30]), family, fs=11.5)
    fig.text(0.42, 0.84, f"3  Result at layer {layer}", fontsize=15, weight="bold", color=INK, va="top")
    fig.text(0.42, 0.805, "blue: this model · gray: untrained networks · orange: name statistics", fontsize=10.5,
             color=INK2, va="top")

    # 4. Verdicts and one concrete output.
    ax = panel([0.42, 0.04, 0.55, 0.33], "4  What holds and what is not established")
    label = {"positive": "holds", "negative": "not established", "open": "unresolved"}
    colour = {"positive": STATUS["positive"], "negative": STATUS["negative"], "open": STATUS["mixed"]}
    for i, (status, text) in enumerate(verdict_lines()):
        y = 0.84 - i * 0.105
        ax.scatter([0.012], [y], s=90, color=colour[status], zorder=3)
        ax.text(0.035, y, f"{label[status]}:", fontsize=11, weight="bold", color=colour[status], va="center")
        ax.text(0.215, y, text, fontsize=11, color=INK, va="center")
    ax.text(0.0, 0.0, f"Example output, nearest species to lion · tree: {lion['tree'][0]} · {NAMES[MAIN]}: "
            f"{lion[MAIN][0]} · {NAMES[CONTROLS[0]]}: {lion[CONTROLS[0]][0]}", fontsize=11, color=INK2, va="bottom")
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=120, facecolor="white")
    plt.close(fig)
    return path
