"""The whole study as a NeurIPS conference poster (140 cm × 90 cm, landscape), drawn from the saved results.

Global context: ``site.build_site`` calls :func:`poster` next to the one-image overview, so
``python -m phylogeo.verification --render-only`` redraws ``reports/figures/poster.png`` (shown in the README) and
``reports/figures/poster.pdf`` (vector text at print size). The sheet size follows the NeurIPS 2026 main-conference
instructions, "140 cm (W) × 90 cm (H) Landscape format" (https://neurips.cc/Conferences/2026/PosterInstructions).
Every number, verdict and example is read from ``results/`` or ``data/``; the fixed text is the question, the method
description, design constants and the references, which are read from ``reports/references.bib``.

Layout: four columns that flow top to bottom (:class:`Column` refuses to overflow), with the concrete input/output
table spanning the two middle columns. Drawn with matplotlib in the palette of the interactive figures.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from matplotlib.ticker import MaxNLocator

from phylogeo.config import REPO_ROOT, RESULTS_DIR
from phylogeo.viz.figures import AXIS, BLUE, GRAY, GRID, ICON, INK, INK2, MUTED, RAMP, STATUS
from phylogeo.viz.overview import draw_forest, draw_triple, example_triple, verdict_lines

W_CM, H_CM = 140, 90  # NeurIPS 2026 main-conference poster, landscape
W_IN, H_IN = W_CM / 2.54, H_CM / 2.54  # matplotlib sizes figures in inches
DATE = "5 December 2026"
REPO = "github.com/BurnyCoder/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability"
SITE = "burnycoder.github.io/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability"
REPS = ("qwen35_2b", "qwen35_2b_random", "char3", "glove")  # output-table columns, as in the README's compact table
CITE = ("goodfire", "opentree", "qwen", "pythia")  # reports/references.bib keys, numbered [1]..[4] in this order
TITLE, SUB, HEAD, BODY, SMALL = 100, 40, 42, 26, 22  # font sizes in points
CLOSE = "#dcf2dc"  # light tint of the positive status green behind a ✓ cell
WORD = {"positive": "met", "negative": "not met", "open": "unevaluable"}
LABEL = {"positive": "holds", "negative": "not established", "open": "unresolved"}
TINT = {"positive": STATUS["positive"], "negative": STATUS["negative"], "open": STATUS["mixed"]}
ICONS = {"positive": ICON["positive"], "negative": ICON["negative"], "open": ICON["mixed"]}


def width_pt(text: str, fs: float, weight: str = "normal") -> float:
    """Rendered width of ``text`` in points, measured from the font outlines (matplotlib ``TextToPath``)."""
    from matplotlib.font_manager import FontProperties
    from matplotlib.textpath import TextToPath

    return TextToPath().get_text_width_height_descent(text, FontProperties(size=fs, weight=weight), ismath=False)[0]


def wrap(text: str, fs: float, max_pt: float) -> list[str]:
    """Greedy word wrap by measured width, so lines fill the column without running past it."""
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if line and width_pt(trial, fs) > max_pt:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + [line] if line else lines


def reference(key: str) -> str:
    """'Surname et al. (year). Title. URL' for one entry of the manuscript bibliography."""
    bib = (REPO_ROOT / "reports" / "references.bib").read_text(encoding="utf-8")
    entry = re.search(r"@\w+\{" + key + r",(.*?)\n\}", bib, re.S).group(1)
    raw = {k.lower(): v for k, v in re.findall(r"^\s*(\w+)\s*=\s*\{(.*)\},?\s*$", entry, re.M)}
    field = {k: v.strip("{}") for k, v in raw.items()}
    authors = field["author"].split(" and ")
    if raw["author"].startswith("{"):  # a braced author is an organisation, e.g. {Qwen Team}
        first = field["author"]
    else:  # "Surname, Given" or "Given Surname"
        first = authors[0].split(",")[0] if "," in authors[0] else authors[0].split()[-1]
    return f"{first}{' et al.' if len(authors) > 1 else ''} ({field['year']}). {field['title']}. {field['url']}"


def neighbour_rows() -> list[list[tuple[str, bool]]]:
    """One row per archived query: (name, is-close) cells for the query, the reference tree's nearest species and the
    first neighbour under each of ``REPS``; is-close marks a first neighbour among the tree's three nearest."""
    from phylogeo.verification.statistics import MAIN

    examples = json.loads((RESULTS_DIR / MAIN / "examples/neighbors.json").read_text(encoding="utf-8"))
    rows = []
    for q in examples["queries"]:
        nb = q["neighbors"]
        rows.append([(q["name"], False), (nb["tree"][0], False), *((nb[r][0], nb[r][0] in nb["tree"][:3]) for r in REPS)])
    return rows


class Column:
    """A region that flows top to bottom; each method draws, moves the cursor down and refuses to overflow."""

    def __init__(self, fig, x: float, w: float, top: float, bottom: float):
        self.fig, self.x, self.w, self.y, self.bottom = fig, x, w, top, bottom
        self.w_pt = w * W_IN * 72

    def down(self, points: float) -> None:
        self.y -= points / 72 / H_IN
        if self.y < self.bottom - 1e-9:
            raise ValueError(f"poster column at x={self.x:.3f} overflows; shorten its content")

    def heading(self, text: str) -> None:
        from matplotlib.lines import Line2D

        self.down(HEAD * 1.1)
        self.fig.text(self.x, self.y, text, fontsize=HEAD, weight="bold", color=INK)
        self.down(HEAD * 0.32)
        self.fig.add_artist(Line2D([self.x, self.x + self.w], [self.y, self.y], color=BLUE, lw=4))
        self.down(HEAD * 0.15)

    def text(self, text: str, fs: float = BODY, color: str = INK, bullet: str | None = None,
             bullet_color: str = BLUE, gap: float = 0.45) -> None:
        indent = fs * 1.25 if bullet else 0
        for i, line in enumerate(wrap(text, fs, self.w_pt - indent)):
            self.down(fs * 1.3)
            if bullet and i == 0:
                self.fig.text(self.x, self.y, bullet, fontsize=fs, color=bullet_color, weight="bold")
            self.fig.text(self.x + indent / 72 / W_IN, self.y, line, fontsize=fs, color=color)
        self.down(fs * gap)

    def axes(self, height_pt: float, left: float = 0, bottom: float = 0, right: float = 0, top: float = 0):
        """An axes ``height_pt`` tall; the paddings (points) leave room for tick labels inside the column."""
        self.down(height_pt)
        return self.fig.add_axes([self.x + left / 72 / W_IN, self.y + bottom / 72 / H_IN,
                                  self.w - (left + right) / 72 / W_IN, (height_pt - bottom - top) / 72 / H_IN])

    def image(self, path: Path) -> None:
        import matplotlib.pyplot as plt

        img = plt.imread(path)
        ax = self.axes(self.w_pt * img.shape[0] / img.shape[1])
        ax.imshow(img)
        ax.axis("off")
        self.down(BODY * 0.4)

    def table(self, headers: list[str], rows: list[list], fs: float = SMALL) -> None:
        """Cells are strings or (text, background, colour) tuples; widths follow the widest cell of each column."""
        from matplotlib.patches import Rectangle

        cells = [[c if isinstance(c, tuple) else (c, None, INK) for c in row] for row in rows]
        widths = [max(width_pt(h, fs, "bold"), *(width_pt(r[i][0], fs) for r in cells)) + fs for i, h in
                  enumerate(headers)]
        if sum(widths) > self.w_pt:
            raise ValueError(f"poster table at x={self.x:.3f} is wider than its column")
        scale = self.w_pt / sum(widths)
        xs = [self.x + sum(widths[:i]) * scale / 72 / W_IN for i in range(len(widths) + 1)]
        row_h = fs * 1.6
        self.down(row_h)
        for x, h in zip(xs, headers):
            self.fig.text(x + fs * 0.3 / 72 / W_IN, self.y + fs * 0.35 / 72 / H_IN, h, fontsize=fs, weight="bold",
                          color=INK)
        self.fig.add_artist(Rectangle((self.x, self.y), self.w, 2.5 / 72 / H_IN, color=INK2, lw=0))
        for n, row in enumerate(cells):
            self.down(row_h)
            if n % 2:  # zebra rows keep long rows readable
                self.fig.add_artist(Rectangle((self.x, self.y), self.w, row_h / 72 / H_IN, color="#f4f4f1", lw=0))
            for i, (text, bg, fg) in enumerate(row):
                if bg:
                    self.fig.add_artist(Rectangle((xs[i], self.y), xs[i + 1] - xs[i], row_h / 72 / H_IN, color=bg,
                                                  lw=0))
                self.fig.text(xs[i] + fs * 0.3 / 72 / W_IN, self.y + fs * 0.45 / 72 / H_IN, text, fontsize=fs,
                              color=fg)
        self.down(fs * 0.6)


def style(ax) -> None:
    """Recessive axes: solid hairline grid and spines one shade off the surface, ink-coloured tick labels."""
    ax.grid(axis="x", color=GRID, lw=1.5)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color(AXIS)
    ax.tick_params(colors=INK2, labelsize=SMALL, length=0)


def layer_chart(ax, g: dict) -> None:
    """Within-group TA at every hidden state for the model and both untrained networks, with the H1 layer marked."""
    from phylogeo.verification.publication import NAMES
    from phylogeo.verification.statistics import MAIN

    lines = {MAIN: (BLUE, "-", 5), "qwen35_2b_random": (GRAY, "-", 3.5), "pythia410m_step0": (GRAY, ":", 4)}
    for key, (colour, ls, lw) in lines.items():
        y = g["models"][key]["by_layer"]
        ax.plot(range(len(y)), y, color=colour, ls=ls, lw=lw, label=NAMES[key])
    layer, y = g["models"][MAIN]["layer"], g["models"][MAIN]["by_layer"]
    ax.plot(layer, y[layer], "o", color=BLUE, ms=18, mec="white", mew=3, zorder=3)
    ax.annotate(f"layer {layer}", (layer, y[layer]), xytext=(22, 4), textcoords="offset points", fontsize=SMALL,
                color=INK2, va="center")
    ax.axhline(1 / 3, color=MUTED, ls="--", lw=2)
    ax.text(len(y) - 1, 1 / 3, "chance 1/3", ha="right", va="bottom", fontsize=SMALL * 0.9, color=MUTED)
    ax.set_ylim(top=max(max(g["models"][k]["by_layer"]) for k in lines) + 0.012)
    style(ax)
    ax.grid(axis="y", color=GRID, lw=1.5)
    ax.set_xlabel("hidden state (0 = token embeddings)", fontsize=SMALL, color=INK2)
    ax.set_ylabel("within-group TA", fontsize=SMALL, color=INK2)
    ax.legend(frameon=False, fontsize=SMALL, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3, labelcolor=INK2,
              handlelength=1.6, columnspacing=1.2)


def ablation_chart(ax, stage4: dict) -> None:
    """Fixed-layer TA of each readout change (point estimates; the archive has no intervals for them)."""
    from phylogeo.verification.publication import num

    variants = {k: v["ta_within_modal"] for k, v in stage4["variants"].items() if not k.startswith("scientific")}
    names = list(variants)[::-1]
    for y, name in enumerate(names):
        ax.plot(variants[name], y, "o", color=BLUE if name.startswith("main") else GRAY, ms=16, mec="white", mew=2.5)
        ax.text(variants[name] + 0.005, y, num(variants[name]), va="center", fontsize=SMALL * 0.95, color=INK2)
    ax.axvline(1 / 3, color=MUTED, ls="--", lw=2)
    ax.set_xlim(1 / 3 - 0.01, max(variants.values()) + 0.035)
    ax.set_ylim(-0.6, len(names) - 0.4)
    ax.set_yticks(range(len(names)), names)
    style(ax)
    ax.xaxis.set_major_locator(MaxNLocator(5))
    ax.set_xlabel(f"within-group TA at layer {stage4['modal_layer']}; dashed line: chance 1/3", fontsize=SMALL,
                  color=INK2)


def pipeline_diagram(ax, width_pt: float, n: int, n_frames: int) -> None:
    """The analysis as boxes and arrows at poster scale: the model branch, the control branch and the reference tree
    all feed the triplet score. Box colours follow ``paper.architecture_png`` (data, model, stage, control)."""
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    ax.axis("off")
    data, model, stage, ctl = "#eeeeec", "#e8f0fb", "#fdecd9", "#f4f4f2"
    left, right, h = (0.0, 0.56), (0.64, 0.36), 0.15
    rows = [0.83, 0.63, 0.43, 0.23, 0.03]  # bottom edge of each left-hand box
    boxes = {  # name: (x, y, w, h, colour, text)
        "names": (left[0], rows[0], left[1], h, data, f"{n} English animal names (Wikidata), at most 3 per family"),
        "frames": (left[0], rows[1], left[1], h, model, f"Each name in {n_frames} sentence frames, chat format"),
        "model": (left[0], rows[2], left[1], h, model, "Qwen3.5-2B: hidden state at the last name token, every layer"),
        "vectors": (left[0], rows[3], left[1], h, model, "Centre per frame, average frames, cosine distances"),
        "score": (left[0], rows[4], left[1], h, stage, "Triplet accuracy within groups; permutation tests, "
                  "bootstrap CIs"),
        "controls": (right[0], 0.48, right[1], 0.30, ctl, "Controls: untrained networks (random Qwen, Pythia step 0) "
                     "and name statistics (spelling, length, popularity)"),
        "tree": (right[0], 0.08, right[1], 0.26, data, "Open Tree of Life topology with NCBI ranks (ground truth)"),
    }
    for x, y, w, bh, colour, text in boxes.values():
        ax.add_patch(FancyBboxPatch((x, y), w, bh, boxstyle="round,pad=0,rounding_size=0.015", fc=colour, ec="0.4",
                                    lw=2, transform=ax.transAxes, mutation_aspect=0.5))
        ax.text(x + w / 2, y + bh / 2, "\n".join(wrap(text, SMALL, w * width_pt * 0.9)), ha="center", va="center",
                fontsize=SMALL, color=INK, linespacing=1.25, transform=ax.transAxes)

    def arrow(a, b):
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=34, lw=3, color="0.3",
                                     transform=ax.transAxes, shrinkA=0, shrinkB=0))

    for top, bottom in zip(rows, rows[1:]):  # the model branch, top to bottom
        arrow((left[1] / 2, top), (left[1] / 2, bottom + h))
    arrow((left[1], rows[0] + h / 2), (right[0] + right[1] / 2, 0.78))  # names feed the controls too
    arrow((right[0], 0.48), (left[1], rows[4] + h * 0.8))  # control distances to the score
    arrow((right[0], 0.21), (left[1], rows[4] + h * 0.35))  # the reference topology to the score


def poster(png: Path, pdf: Path) -> tuple[Path, Path]:
    """Draw the poster from the saved results and save it as a PNG (for the README) and a print-size PDF."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import pandas as pd
    from matplotlib.patches import Rectangle

    from phylogeo.prompts import TEMPLATES
    from phylogeo.verification.publication import NAMES, assemble, num, status_of
    from phylogeo.verification.statistics import CONTROLS, MAIN, read_json

    g, _, _, decisions = assemble()
    family, order = g["family"], g["order"]
    layer, n = g["models"][MAIN]["layer"], g["frozen"]["species"]["n_rows"]
    species = pd.read_csv(REPO_ROOT / "data" / "species.csv")
    eco = pd.read_csv(REPO_ROOT / "data" / "heldout_eco.csv")
    n_conflict = len(pd.read_csv(REPO_ROOT / "data" / "conflict_triplets.csv"))
    stage4 = read_json(RESULTS_DIR / MAIN / "stage4/results.json")
    examples = json.loads((RESULTS_DIR / MAIN / "examples/neighbors.json").read_text(encoding="utf-8"))
    ledger = {row[0]: row for row in decisions["hypotheses"]}
    (a, b), c = triple = example_triple()

    fig = plt.figure(figsize=(W_IN, H_IN), facecolor="white")
    # Header band: title, question, author and where to find everything.
    fig.add_artist(Rectangle((0, 0.872), 1, 0.128, transform=fig.transFigure, color=RAMP[0], lw=0))
    fig.text(0.015, 0.952, "Phylogenetic geometry of the tree of life in LLMs", fontsize=TITLE, weight="bold",
             color="white", va="center")
    fig.text(0.015, 0.909, f"Do the hidden states of Qwen3.5-2B for {n} English animal names follow the Open Tree "
             "of Life?", fontsize=SUB, color="white", va="center")
    fig.text(0.015, 0.886, f"Libor “Burny” Burian · Hypercurious Lab · {DATE}", fontsize=SMALL * 1.2,
             color=RAMP[4], va="center")
    fig.text(0.985, 0.909, f"Code, data, paper: {REPO}", fontsize=SMALL, color="white", ha="right", va="center")
    fig.text(0.985, 0.886, f"Interactive figures: {SITE}", fontsize=SMALL, color="white", ha="right", va="center")
    fig.text(0.985, 0.007, "Every number, verdict and example on this poster is generated from the saved results by "
             "src/phylogeo/viz/poster.py", fontsize=SMALL * 0.8, color=MUTED, ha="right")

    top, bottom, gap = 0.86, 0.02, 0.014
    xs, ws = [0.015], [0.21, 0.23, 0.23, 0.258]
    for w in ws[:-1]:
        xs.append(xs[-1] + w + gap)
    col1, col2, col3, col4 = (Column(fig, x, w, top, bottom) for x, w in zip(xs, ws))

    # Column 1: question, test, data, model, statistics.
    col1.heading("1  Question and motivation")
    col1.text("Goodfire found that shortest-path distances between nearby Evo 2 representations of bacterial genomes "
              "track evolutionary distances on the reference tree [1]. We ask whether a language model trained on "
              "text places animal species along the tree of life.")
    col1.text("English names carry clues of their own: “housefly” and “stable fly” share letters, and birds can "
              "cluster together while their relationships inside the bird group are wrong. The test therefore "
              "compares relatives inside one broad group and adds controls for spelling, name length and "
              "popularity.")
    col1.heading("2  The test")
    ax = col1.axes(BODY * 9)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    draw_triple(ax, triple, fs=BODY * 1.1, lw=5, y_tip=0.22, y_pair=0.6, y_root=0.95)
    col1.text(f"Take three animals from one broad group. The answer counts as correct when the pair with the most "
              f"recent common ancestor ({a} and {b}) is closest in the model's hidden space. Within-group "
              "rooted-triplet accuracy (TA) averages this over sampled triples, at most 200 per tree node, with "
              "nodes weighted equally. Chance is 1/3.")
    col1.heading("3  Data")
    col1.text(f"{n} animal species from Wikidata, at most 3 per family, in {species['stratum'].nunique()} broad "
              "groups; the list is frozen with hashes.", bullet="•")
    col1.text("Reference: the induced subtree of the Open Tree of Life [2] with NCBI ranks.", bullet="•")
    col1.text(f"{n_conflict} hand-curated conflict triples, and a held-out set of {len(eco)} mammals and birds "
              "with EltonTraits foraging data.", bullet="•")
    col1.heading("4  Model and readout")
    col1.text("Qwen3.5-2B, post-trained release at a pinned revision [3].", bullet="•")
    col1.text(f"Each name in {len(TEMPLATES)} sentence frames, e.g. “{TEMPLATES[6].format(name='lion')}”",
              bullet="•")
    col1.text("Hidden state at the last token of the name, at every layer; each frame centred over species, frames "
              "averaged, cosine distance.", bullet="•")
    col1.heading("5  Controls and statistics")
    col1.text("Untrained networks: Qwen3.5-2B with random weights and Pythia-410m at training step 0 [4].",
              bullet="•")
    col1.text("Name statistics: character trigrams, input token embeddings, name length in tokens and Wikipedia "
              "popularity.", bullet="•")
    col1.text("Max-T permutation test over layers, species shuffled within groups; layer chosen by family-blocked "
              "cross-fitting.", bullet="•")
    col1.text("95% intervals from bootstrap resampling of families and, stricter, of whole orders; Holm correction "
              "within each family of secondary tests.", bullet="•")

    # Column 2: pipeline and the layer profile.
    col2.heading("6  Pipeline")
    pipeline_diagram(col2.axes(BODY * 20), col2.w_pt, n, len(TEMPLATES))
    col2.text("The same vectors feed the later stages: a flat probe (2), subspace interventions (3), readout "
              "ablations (4), other models (5) and sensitivity checks (6).", fs=SMALL, color=INK2)
    col2.heading("7  Accuracy across layers")
    layer_chart(col2.axes(BODY * 17, left=BODY * 3.6, bottom=BODY * 2.6, right=BODY * 0.5, top=BODY * 1.8), g)
    col2.text(f"Within-group TA at every hidden state. Layer {layer} is the layer chosen for H1 by cross-fitting.",
              fs=SMALL, color=INK2)

    # Column 3: the primary comparison and one group up close.
    col3.heading("8  Main result")
    col3.text("Dot: TA; bar: family-block 95% CI. Blue: this model · gray: untrained networks · orange: name "
              "statistics.", fs=SMALL, color=INK2, gap=0.2)
    draw_forest(col3.axes(BODY * 15, left=BODY * 8.4, bottom=BODY * 2.6, right=BODY * 1.6), family, fs=SMALL,
                ms=18, lw=6)
    others = [k for k in family if k != MAIN]
    fragile = [NAMES[k] for k in CONTROLS if order[k]["difference_ci"][0] <= 0]
    margin = (f"The paired margin over all {len(others)} controls is above zero with family blocks"
              if all(family[k]["difference_ci"][0] > 0 for k in others) else
              "The paired margin is not above zero for every control with family blocks")
    col3.text(f"H1: cross-fitted TA {num(g['models'][MAIN]['crossfit'])} against chance 0.333 (p "
              f"{ledger['H1'][3]}). {margin}"
              + (f"; with whole orders as blocks, the intervals against {' and '.join(fragile)} include zero."
                 if fragile else "; it stays above zero with whole orders as blocks."))
    col3.heading("9  One group up close: birds")
    col3.image(REPO_ROOT / "reports" / "figures" / "viz" / "view_birds.png")
    col3.text("Two-dimensional views of the birds, left to right: a Brownian draw on the reference tree (ground "
              f"truth), Qwen3.5-2B at layer {layer} and random weights, coloured by order (legend in the figure).",
              fs=SMALL, color=INK2)

    # Columns 2-3 below: concrete inputs and outputs, every archived query.
    span = Column(fig, col2.x, col3.x + col3.w - col2.x, min(col2.y, col3.y), bottom)
    span.heading("10  Concrete inputs and outputs")
    span.text(f"Input: every name in each of the {len(TEMPLATES)} frames. Output: the nearest other species of each "
              "query (the most-linked species of its broad group) under each representation. The reference tree "
              "column is the ground truth; ✓ marks a first neighbour that is one of the query's three closest "
              "relatives in the tree.", fs=SMALL)
    span.table(["Query", "Reference tree (ground truth)", *(NAMES[r] for r in REPS)],
               [[(f"✓ {t}" if close else t, CLOSE if close else None, INK) for t, close in row]
                for row in neighbour_rows()])
    rates = examples["same_order_rate_5nn"]
    span.text("Share of each species' 5 nearest neighbours in its own order, over all species: "
              + " · ".join(f"{NAMES.get(k, 'reference tree')} {num(v)}" for k, v in rates.items()), fs=SMALL,
              color=INK2)

    # Column 4: registered tests, ablations, verdicts, references.
    col4.heading("11  Registered tests")
    col4.table(["Test", "Quantity", "Value", "p", "Criterion"],
               [[k, label, value, p, (f"{ICONS[s]} {WORD[s]}", None, TINT[s])]
                for k, label, value, p, assessment in decisions["hypotheses"] for s in [status_of(assessment)]],
               fs=SMALL * 0.9)
    col4.text("H1 uses the layer maximum. Secondary and habitat rows report Holm-adjusted p-values.", fs=SMALL,
              color=INK2)
    col4.heading("12  Readout ablations")
    ablation_chart(col4.axes(BODY * 12, left=BODY * 17.5, bottom=BODY * 2.6, right=BODY * 0.3), stage4)
    binomial = stage4["variants"]["scientific binomials (genus-split triplets)"]
    col4.text(f"Point estimates without intervals. On {binomial['n_head_disjoint']:,} genus-split triples with "
              f"distinct head nouns, common names score {num(binomial['head_disjoint_common_names_modal'])} and "
              f"scientific binomials {num(binomial['head_disjoint_binomial_modal'])}.", fs=SMALL, color=INK2)
    col4.heading("13  What holds")
    for status, text in verdict_lines():
        col4.text(f"{LABEL[status]}: {text}", bullet=ICONS[status], bullet_color=TINT[status], gap=0.25)
    col4.heading("14  Limitations and next steps")
    col4.text("The evidence is correlational geometry plus interventions on a coarse-class readout; no mechanism for "
              "within-group ancestry is identified.", fs=SMALL, bullet="•")
    col4.text("The agreement depends on English common names, and resampling whole orders leaves the margin over the "
              "untrained networks undecided.", fs=SMALL, bullet="•")
    col4.text("Next: an order-level or hierarchical bootstrap as the primary uncertainty estimate, a "
              "co-occurrence-neutral analysis from Pile n-gram counts, and steering along the probe subspace.",
              fs=SMALL, bullet="•")
    col4.heading("References")
    for i, key in enumerate(CITE, 1):
        col4.text(f"[{i}] {reference(key)}", fs=SMALL * 0.85, color=INK2, gap=0.15)

    png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(png, dpi=60, facecolor="white")
    with matplotlib.rc_context({"pdf.fonttype": 42}):  # embed TrueType fonts, not Type 3, for print shops
        # CreationDate=None omits the timestamp (matplotlib backend_pdf: "Values of None will omit the key"), so a
        # re-render with unchanged results writes identical bytes. https://matplotlib.org/stable/api/backend_pdf_api.html
        fig.savefig(pdf, facecolor="white", metadata={"CreationDate": None})
    plt.close(fig)
    return png, pdf
