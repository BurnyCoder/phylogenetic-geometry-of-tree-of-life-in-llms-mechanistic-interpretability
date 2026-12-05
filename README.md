# Phylogenetic geometry of the tree of life in LLMs

**Do large language models arrange animal species along the tree of life?** We study the hidden states Qwen3.5-2B produces for 400 English animal species names, including lion, house sparrow, and monarch butterfly. Given three animals from the same broad group, does the model place the pair with the most recent common ancestor closest together? We also explore whether the representations form a branching tree, clusters, a gradient, or a curved manifold. [Qwen3.5-2B](https://huggingface.co/Qwen/Qwen3.5-2B) · [Species list](data/species.csv) · [Open Tree reference](data/species_tree.nwk)

English names carry clues of their own. “Housefly” and “stable fly” share the letters *fly* even though their last words differ. Birds can cluster together even when the model gets their relationships within birds wrong. The study therefore compares relatives within the same broad group and checks spelling, token count, Wikipedia sitelinks, and word co-occurrence as alternative explanations. [Frozen names](data/species.csv) · [Control definitions](src/phylogeo/baselines.py) · [Registration](reports/preregistration.md)

Goodfire’s work motivated two parts of the design.

- **Evo 2 phylogeny manifold.** Goodfire built a graph linking nearby Evo 2 representations of bacterial genomes. Shortest-path distances on this graph correlated with evolutionary distances measured by branch lengths on the reference tree. We adapt that test to English animal names, using the number of edges between species on our tree. [Goodfire’s Evo 2 study](https://www.goodfire.com/research/phylogeny-manifold) · [Our graph-distance experiment](reports/experiments/03-geometry-probes-stage2/experiment.md)
- **Neural geometry.** Engels et al. found that days of the week form a circle in some language-model activations, an example featured in Goodfire’s neural-geometry series. We plot weekdays as a visual check. Related work examines distances along representation manifolds and the geometry of lexical hierarchies. [Goodfire’s neural-geometry series](https://www.goodfire.com/research/neural-geometry) · [Engels et al.](https://arxiv.org/abs/2405.14860) · [Weekday plot](results/qwen35_2b/stage1a/calib_days_layer12_pc12.png) · [Modell et al.](https://arxiv.org/abs/2505.18235) · [Park et al.](https://arxiv.org/abs/2406.01506)

We preregistered the within-group test against untrained networks and a spelling baseline. After viewing exploratory plots, we revised the species panel and added controls for name length in tokens and species popularity as measured by Wikipedia sitelinks. Qwen identified the closest relatives above chance on the final panel. Its advantage over both untrained networks depends on whether uncertainty is estimated across families or whole orders. The intervention records leave the registered test of newly switched answers unresolved. [Preregistration and amendments](reports/preregistration.md) · [Independent audit](reports/reviews/2026-11-26-scientific-audit.md) · [Paper](reports/paper.pdf) · [Results and sources](results/scientific-verification) · [Interactive figures](https://burnycoder.github.io/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability/)

**Contents:** [At a glance](#at-a-glance) · [One picture](#the-study-in-one-picture) · [Poster](#the-study-as-a-conference-poster) · [Architecture](#architecture) · [Visual summary](#visual-summary) · [Comparisons](#side-by-side-comparisons) · [Inputs and outputs](#concrete-inputs-and-outputs) · [In plain words](#in-plain-words) · [For experts](#for-experts) · [Method](#method) · [Runs](#runs) · [How to run](#how-to-run) · [To-do](#to-do)

<a id="highlights"></a>

## At a glance

Every number and verdict in this list is generated from the saved results.

<!-- HIGHLIGHTS:START -->
**✅ Positive**

- **H1** (inside a broad group, are the two closest relatives of three animals placed closest?) 0.473 cross-fitted, p 0.000999: Criterion met with family blocks. Chance is 0.333.
- **S1** (across all pairs, does representation distance grow with tree distance?) 0.362 at layer 6, p 0.0050: Criterion met.
- **S2** (inside an order, are family- and genus-level splits resolved?) 0.544 at layer 6, p 0.0050: Criterion met.
- **M1** (on held-out species, does a late axis separate marine from ground-foraging mammals?) 6 marine / 61 ground, p 4.81e-07: Criterion met.
- **B1** (does the same axis track water foraging in held-out birds?) ρ = -0.385, p 0.000635: Criterion met.
- **Margin over the required controls.** At layer 6, TA 0.475 (family-block 95% CI [0.427, 0.535]); the smallest paired margin is 0.073 against Pythia-410m step 0 (family-block 95% CI [0.008, 0.146]).

**❌ Negative or not established**

- **S3** (does the model win on triples where spelling points to a wrong pair?) 0.382 at layer 6, p 0.2438: Criterion unmet.
- **S4** (does it win where GloVe word co-occurrence points to a wrong pair?) 0.372 at layer 6, p 0.2438: Criterion unmet.
- **S5** (does distance track divergence time beyond tree position?) 0.042 at layer 6, p 0.1409: Criterion unmet.
- **C-abl** (does ablating the probe subspace lower the correct class word?) 0.083 nats, p 0.2400: Criterion unmet (Holm upper bound).
- **B2** (does it track aerial foraging in birds?) ρ = -0.157, p 1.0000: Criterion unmet.
- **Not robust to resampling whole orders.** Paired order-block 95% CIs include zero against Random Qwen [-0.014, 0.122] and Pythia-410m step 0 [-0.020, 0.124].
- **Flat-subspace probe (Goodfire-style).** Held-out r 0.749 on the real activations and 0.833 on a class-centroid-plus-noise input, so the probe alone cannot tell fine phylogeny from broad groups.
- **Depends on the English common names.** On the same 10,950 genus-split triples, scientific binomials score 0.320 and common names 0.476 (fixed layer, descriptive).

**◐ Unresolved**

- **C-swap** (does swapping in another species' subspace make the model name the donor's class?) 7–11 / 200: Paired comparison unevaluable.
- **M2** (does it separate aerial from ground-foraging mammals?) 0 aerial: Unevaluable.

Positive and negative are read off each test's registered criterion; hypothesis p-values are as in the ledger below (Holm-adjusted for secondary and habitat rows). [Audit and evidence](https://github.com/BurnyCoder/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability/blob/main/reports/reviews/2026-11-26-scientific-audit.md) [Frozen-data calculation](https://github.com/BurnyCoder/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability/blob/main/results/scientific-verification/geometry.json)
<!-- HIGHLIGHTS:END -->

- **Novelty.** A within-group rooted-triplet test of English animal names against an induced phylogenetic topology. It adds spelling and popularity controls, held-out-family probe measurements, a held-out test of a discovery-axis prediction and interventions on coarse-class answers. Earlier work used masked mammal descriptions or organism names across kingdoms. [Details](#what-is-new)
- **Features.** One command regenerates every table, figure, the website, the release cards and the paper from saved results. Interactive figures are on GitHub Pages, with a nearest-neighbour explorer for all 400 species. Probe training streams to a live dashboard, and activations and probe weights are on Hugging Face. [Details](#features-and-technologies)
- **Technologies.** Python 3.12 with uv, PyTorch and Transformers, SciPy, scikit-bio, DendroPy, Plotly with Kaleido, matplotlib, Typst and trackio. [Details](#features-and-technologies)

## The study in one picture

<p align="center"><img src="reports/figures/overview.png" alt="The study in one image: the triplet test, the pipeline, triplet accuracy of the model and six controls with family-block intervals, and which claims hold" width="100%"></p>

*Generated by `src/phylogeo/viz/overview.py` during the render command from `results/`; every number and verdict is read from the saved results. Sized 16:9 for sharing.* The left half shows the test and the pipeline. The right half shows the primary comparison at the H1 layer and which claims hold. “Not established” marks a criterion that was not met; it does not show the opposite claim.

## The study as a conference poster

<p align="center"><a href="reports/figures/poster.pdf"><img src="reports/figures/poster.png" alt="The whole study as a NeurIPS landscape poster: question, triplet test, data, model, controls and statistics; pipeline and accuracy across layers; the main comparison with family-block intervals and a bird close-up; concrete inputs and outputs against the reference tree; the registered tests, readout ablations, what holds, limitations and references" width="100%"></a></p>

*Generated by `src/phylogeo/viz/poster.py` during the render command; every number, verdict and example is read from `results/` and `data/`, and the references from `reports/references.bib`. Click the image for the vector [PDF](reports/figures/poster.pdf) at print size, 140 cm × 90 cm landscape, the NeurIPS 2026 main-conference format ([poster instructions](https://neurips.cc/Conferences/2026/PosterInstructions)).* The poster reads in four columns: the question and method on the left, the pipeline and the main result in the middle above the concrete outputs for every rule-chosen query, and the registered tests, ablations, verdicts and limitations on the right. A ✓ in the output table marks a first neighbour that is one of the query's three closest relatives in the reference tree.

## Architecture

![architecture](reports/figures/architecture.png)

The same pipeline as a graph, with every control and later stage:

```mermaid
flowchart LR
  A[Wikidata: 400 animal species<br/>common names, NCBI ids] --> B[Open Tree of Life<br/>induced subtree + NCBI ranks]
  A --> C[8 prompt templates<br/>chat format]
  C --> D[Qwen3.5-2B<br/>embedding + 24 blocks<br/>last name token]
  D --> E[per-template centering,<br/>template average]
  E --> F1[Stage 1a: top-3 PCA<br/>+ tree overlay]
  E --> F2[Stage 1b: triplet accuracy,<br/>Mantel, conflict triplets]
  E --> F3[Stage 2: geodesic, delta-hyperbolicity,<br/>neighbor-joining, flat probe]
  E --> F4[Stage 3: behavior,<br/>ablate / swap probe subspace]
  E --> F5[Stage 4: ablations]
  E --> F6[Stage 6: sensitivity]
  B --> F1 & F2 & F3 & F4
  G[Controls: random-init Qwen, Pythia step0,<br/>char-3-grams, token count, popularity,<br/>GloVe, class/rank oracles, simulations] --> F2 & F3
  H[Stage 5: Qwen3.5-0.8B, Qwen3-1.7B,<br/>Pythia 70M-2.8B + 12 checkpoints] --> F2
```

## Visual summary

Ground truth (the reference tree), positive results and negative results, each labelled with its verdict. Blue = this model, gray = untrained networks, orange = name statistics, aqua = ground-truth references. The first three figures (a static view of birds, then two animations) show tree order inside groups and colour taxonomic orders instead (key in each legend or row header). Click *How this figure is made* under a figure for its full pipeline.

<!-- BIRDS3D:START -->
<p align="center"><a href="https://burnycoder.github.io/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability/#fig-view_birds"><img src="reports/figures/viz/view_birds.png" alt="Birds at layer 6. Each panel shows the optimized view for its condition (Brownian reference, trained or random weights)." width="100%"></a><br><b>Birds at layer 6. Each panel shows the optimized view for its condition (Brownian reference, trained or random weights).</b><br>⚪ example: tree fit in the best view: Brownian reference 0.03 · trained 0.30 · random weights 0.90 (1 = random species)</p>

*Generated by `python -m phylogeo.run --phases viz_data,site` from `results/`; post hoc, descriptive.*

<details><summary>How this figure is made</summary>

The 3-D within-group view of birds (70 species, 45 decision nodes), seen from one camera angle per panel and drawn flat. Pipeline: Qwen3.5-2B residual stream after layer 6 (the output of block 6 of 24; the H1 layer), at the last token of each species name in 8 prompts. Within each prompt the mean over all 400 species is subtracted, then the prompts are averaged. Each vector is scaled to unit length, centred on the birds and projected onto the birds' top 3 principal components. Angle rule, identical for every panel: of 2,000 evenly spread viewing directions, the one where the fitted reference tree is shortest relative to a random assignment of the species (exact expectation, no shuffles). The picture is therefore not the PC1–PC2 plane but the most tree-like view of each 3-D cloud. Random weights get their best angle too, so the comparison is not cherry-picked, but it is a display choice, not a test: the 'this view' numbers are optimistic, and the 3-D and all-dimension numbers are the fair ones. Lines: the reference tree fitted into the points, as in phylomorphospace plots (leaves at the species, ancestor nodes where the total squared edge length is smallest), coloured inside one order; branch points are fitted positions, not species. Left: an ideal tree code, one draw of Brownian motion along the reference tree in 2048 dimensions with unit edge lengths (topology only), through the same unit-length, centring, PCA and angle steps (it has no prompts). Even this code keeps only part of the tree after projection: triplet accuracy 0.867 in all 2048 dimensions, 0.643 in 3-D and 0.555 in this view. Middle: Qwen3.5-2B; right: the same architecture with freshly initialized weights, same tokenizer and pipeline. Colours: the three largest orders, gray: other orders. Names are shown where they fit (hover on the site for every name). Titles: triplet accuracy (chance 1/3) and tree fit (1 = random species) in this view, in 3-D and (accuracy) in all 2048 dimensions.

</details>

<!-- BIRDS3D:END -->

<!-- WITHIN3D:START -->
<p align="center"><b>Tree order inside groups, in 3-D: trained vs random weights, with the tree fitted in</b> (animated here; interactive on the site)<br>🟡 mixed: beats random weights in 2/4 groups in 3-D (birds, mammals), in 0/4 in all dimensions (per-group CIs)</p>

<p align="center"><a href="https://burnycoder.github.io/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability/#fig-within3d"><img src="reports/figures/viz/within3d_layers.gif" alt="Tree order inside groups, in 3-D: trained vs random weights, with the tree fitted in: Through the layers: both networks sweep layers 0 → 24 (the Brownian reference has no layers); each title shows that layer's numbers" width="100%"></a><br><b>Through the layers: both networks sweep layers 0 → 24 (the Brownian reference has no layers); each title shows that layer's numbers</b></p>

<p align="center"><a href="https://burnycoder.github.io/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability/#fig-within3d"><img src="reports/figures/viz/within3d.gif" alt="Tree order inside groups, in 3-D: trained vs random weights, with the tree fitted in: At the H1 layer (6), rotating; the table below is at this layer" width="100%"></a><br><b>At the H1 layer (6), rotating; the table below is at this layer</b></p>

*Generated by `python -m phylogeo.run --phases viz_data,site` from `results/`; post hoc, descriptive.*

<details><summary>How this figure is made</summary>

In the layer sweep, each layer has its own projection; consecutive layers are rotated onto each other (orthogonal Procrustes, display only) and positions are interpolated between layers, so the clouds move smoothly instead of flipping axes. Groups: every group with at least 20 decision nodes in the H1 test (one row each in the static view). Left: a Brownian reference draw (Brownian motion on the reference tree), middle: Qwen3.5-2B at layer 6 (the H1 layer), right: the same network with random weights. Every panel goes through one pipeline: species vectors scaled to unit length (the geometry the cosine-based H1 test scores), centred on the group, top three principal components. Colours: the group's three largest orders; gray: all other orders. Lines: the reference tree fitted into the points (phylomorphospace: internal nodes where the total squared branch length is smallest, i.e. Brownian-motion ancestral states); branches inside one coloured order wear its colour. Titles give the triplet accuracy of the 3-D picture and of all 2048 dimensions (chance 1/3), and the tree fit: squared length of the fitted tree over its mean across 999 shuffles of the species (1 = no better than a random assignment). The tree fit uses every species, including names that share a head noun ("… beetle"), so shared words can lower it even in the random-weight network; the triplet accuracies exclude such names, as H1 does. Three dimensions keep only part of the order, even for the Brownian reference draw. Internal-node placement follows squared-change parsimony ([Maddison 1991](https://search.r-project.org/CRAN/refmans/castor/html/asr_squared_change_parsimony.html)) as in phylomorphospace plots ([Sidlauskas 2008](https://doi.org/10.1111/j.1558-5646.2008.00519.x); phytools `phylomorphospace3d`, [Revell 2012](https://doi.org/10.1111/j.2041-210X.2011.00169.x)).

</details>

| group (decision nodes) | triplet accuracy, 3-D view: trained / random weights [difference, 95% CI] | all 2048 dimensions: trained / random weights [difference, 95% CI] | tree fit, lower = better: Brownian reference / trained / random weights |
|---|---|---|---|
| birds (45) | 0.451 / 0.344 [+0.057, +0.223] | 0.504 / 0.387 [-0.034, +0.252] | 0.03 / 0.41 / 0.94 |
| mammals (43) | 0.418 / 0.281 [+0.031, +0.266] | 0.533 / 0.398 [-0.025, +0.291] | 0.03 / 0.33 / 0.48 |
| ray-finned fish (29) | 0.488 / 0.292 [-0.001, +0.357] | 0.467 / 0.336 [-0.176, +0.281] | 0.05 / 0.66 / 0.98 |
| insects (20) | 0.296 / 0.283 [-0.111, +0.211] | 0.343 / 0.410 [-0.174, +0.193] | 0.05 / 0.46 / 0.60 |

CIs: paired family-block bootstrap (1000 draws) of trained minus random weights, on the H1 triplets of each group. The difference excludes zero in 2 of 4 groups in the 3-D view and in 0 of 4 in all 2048 dimensions. Group by group, the picture therefore shows the separation more sharply than the full space does; the confirmatory evidence is the registered H1 test, which pools all groups (key-results table below).
<!-- WITHIN3D:END -->

<!-- FIGURES:START -->
*Generated by `python -m phylogeo.run --phases viz_data,site` from `results/`; click a figure for the interactive version on the [project site](https://burnycoder.github.io/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability/) (hover, zoom, toggle series).*

<p align="center"><a href="https://burnycoder.github.io/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability/#fig-pca3d"><img src="reports/figures/viz/pca3d.gif" alt="Top-3 principal components in 3-D, animated through all layers: trained vs random init" width="100%"></a><br><b>Top-3 principal components in 3-D, animated through all layers: trained vs random init</b> (animated here; interactive 3-D player on the site)<br>🟡 mixed: trained: H1a checks pass in 23/25 layers, already at near-lexical layer 2, so they do not discriminate; by eye: class arms, no nested branching</p>

<table>
<tr><td width="50%" valign="top"><a href="https://burnycoder.github.io/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability/#fig-taxonomy"><img src="reports/figures/viz/taxonomy.png" alt="Ground truth: the 400 species on the tree of life"></a><br><b>Ground truth: the 400 species on the tree of life</b><br>🔷 ground truth: reference</td><td width="50%" valign="top"><a href="https://burnycoder.github.io/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability/#fig-heatmaps"><img src="reports/figures/viz/heatmaps.png" alt="Expected vs observed: who is close to whom"></a><br><b>Expected vs observed: who is close to whom</b><br>🔷 ground truth: ground truth vs observed</td></tr>
<tr><td width="50%" valign="top"><a href="https://burnycoder.github.io/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability/#fig-pca_expected"><img src="reports/figures/viz/pca_expected.png" alt="Expected vs observed shape in the top two principal components"></a><br><b>Expected vs observed shape in the top two principal components</b><br>🟡 mixed: class arms, no visible nested tree</td><td width="50%" valign="top"><a href="https://burnycoder.github.io/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability/#fig-h1"><img src="reports/figures/viz/h1.png" alt="Primary test of tree agreement within groups"></a><br><b>Primary test of tree agreement within groups</b><br>✅ positive: Family-block criterion met, max-T p 0.001</td></tr>
<tr><td width="50%" valign="top"><a href="https://burnycoder.github.io/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability/#fig-within3d"><img src="reports/figures/viz/within3d_layers.gif" alt="Tree order inside groups, in 3-D: trained vs random weights, with the tree fitted in"></a><br><b>Tree order inside groups, in 3-D: trained vs random weights, with the tree fitted in</b><br>🟡 mixed: beats random weights in 2/4 groups in 3-D (birds, mammals), in 0/4 in all dimensions (per-group CIs)</td><td width="50%" valign="top"><a href="https://burnycoder.github.io/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability/#fig-layers"><img src="reports/figures/viz/layers.png" alt="Across layers: when does tree order appear?"></a><br><b>Across layers: when does tree order appear?</b><br>✅ positive: peaks at layer 6 of 24 (25% depth)</td></tr>
<tr><td width="50%" valign="top"><a href="https://burnycoder.github.io/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability/#fig-strata"><img src="reports/figures/viz/strata.png" alt="Which groups carry the signal?"></a><br><b>Which groups carry the signal?</b><br>🟡 mixed: clear in birds, mammals; below chance in arachnids (3 nodes)</td><td width="50%" valign="top"><a href="https://burnycoder.github.io/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability/#fig-depth"><img src="reports/figures/viz/depth.png" alt="Where on the tree is the model right? Accuracy by depth of the split"></a><br><b>Where on the tree is the model right? Accuracy by depth of the split</b><br>🟡 mixed: largest gain between classes, smaller inside orders</td></tr>
<tr><td width="50%" valign="top"><a href="https://burnycoder.github.io/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability/#fig-neighbor_levels"><img src="reports/figures/viz/neighbor_levels.png" alt="Nearest neighbours: how closely related are they?"></a><br><b>Nearest neighbours: how closely related are they?</b><br>✅ positive: far more same-order neighbours than untrained</td><td width="50%" valign="top"><a href="https://burnycoder.github.io/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability/#fig-neighbor_examples"><img src="reports/figures/viz/neighbor_examples.png" alt="Output examples: the 5 nearest species"></a><br><b>Output examples: the 5 nearest species</b><br>⚪ example: rule-chosen queries (one per stratum)</td></tr>
<tr><td width="50%" valign="top"><a href="https://burnycoder.github.io/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability/#fig-secondary"><img src="reports/figures/viz/secondary.png" alt="Within-order and lexical subsets"></a><br><b>Within-order and lexical subsets</b><br>🟡 mixed: Conditional comparisons</td><td width="50%" valign="top"><a href="https://burnycoder.github.io/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability/#fig-conflict"><img src="reports/figures/viz/conflict.png" alt="Tree choices on hand-picked conflict items"></a><br><b>Tree choices on hand-picked conflict items</b><br>⚪ example: 11 tree, 0 tied, 25 other</td></tr>
<tr><td width="50%" valign="top"><a href="https://burnycoder.github.io/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability/#fig-probe"><img src="reports/figures/viz/probe.png" alt="Goodfire-style 10-d flat probe: tree or coarse groups?"></a><br><b>Goodfire-style 10-d flat probe: tree or coarse groups?</b><br>❌ negative: class-only input has higher mean r</td><td width="50%" valign="top"><a href="https://burnycoder.github.io/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability/#fig-treeness"><img src="reports/figures/viz/treeness.png" alt="Is the geometry tree-like (hyperbolic)?"></a><br><b>Is the geometry tree-like (hyperbolic)?</b><br>❌ negative: between clusters and noise</td></tr>
<tr><td width="50%" valign="top"><a href="https://burnycoder.github.io/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability/#fig-causal"><img src="reports/figures/viz/causal.png" alt="Ablation and donor-class predictions"></a><br><b>Ablation and donor-class predictions</b><br>🟡 mixed: Registered switch comparison unevaluable</td><td width="50%" valign="top"><a href="https://burnycoder.github.io/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability/#fig-habitat"><img src="reports/figures/viz/habitat.png" alt="Foraging traits on held-out species"></a><br><b>Foraging traits on held-out species</b><br>🟡 mixed: Aquatic associations in mammals and birds</td></tr>
<tr><td width="50%" valign="top"><a href="https://burnycoder.github.io/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability/#fig-scale"><img src="reports/figures/viz/scale.png" alt="Model size and checkpoint trajectories"></a><br><b>Model size and checkpoint trajectories</b><br>⚪ example: Descriptive comparisons</td><td width="50%" valign="top"><a href="https://burnycoder.github.io/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability/#fig-sensitivity"><img src="reports/figures/viz/sensitivity.png" alt="Sensitivity: seeds, templates, species subsamples"></a><br><b>Sensitivity: seeds, templates, species subsamples</b><br>⚪ example: Archived perturbations</td></tr>
</table>
<!-- FIGURES:END -->

## Side-by-side comparisons

### Hypotheses and findings

Triplet accuracy is the average, across eligible tree nodes, of how often the sister pair has the smallest representation distance. The four named controls and two added nuisance controls are compared using paired family-block intervals. The independent reanalysis records both the historical implementation and the written tie rule. Several decisions postdated exploratory observations. [Controls and sensitivity](reports/reviews/2026-11-26-scientific-audit.md#primary-geometry-and-control-comparisons) · [Registration history](reports/preregistration.md#deviations)

<!-- KEY-RESULTS:START -->
| ID | Hypothesis | Estimate | Test p | Assessment |
|---|---|---|---|---|
| H1 | Within-group rooted triples | 0.473 cross-fitted | 0.000999 | Criterion met with family blocks |
| S1 | Global edge-count association | 0.362 at layer 6 | 0.0050 | Criterion met |
| S2 | Family/genus resolution within order | 0.544 at layer 6 | 0.0050 | Criterion met |
| S3 | Unique wrong spelling choice | 0.382 at layer 6 | 0.2438 | Criterion unmet |
| S4 | Unique wrong GloVe choice | 0.372 at layer 6 | 0.2438 | Criterion unmet |
| S5 | Age given rank and MRCA depth | 0.042 at layer 6 | 0.1409 | Criterion unmet |
| C-abl | Candidate log-probability drop | 0.083 nats | 0.2400 | Criterion unmet (Holm upper bound) |
| C-swap | New donor-class answers | 7–11 / 200 | — | Paired comparison unevaluable |
| M1 | Marine versus ground mammals | 6 marine / 61 ground | 4.81e-07 | Criterion met |
| M2 | Aerial versus ground mammals | 0 aerial | — | Unevaluable |
| B1 | Bird water foraging | ρ = -0.385 | 0.000635 | Criterion met |
| B2 | Bird aerial foraging | ρ = -0.157 | 1.0000 | Criterion unmet |

H1 uses the layer maximum. Secondary and habitat rows report Holm-adjusted p-values. Secondary effects are displayed at the H1 layer; their tests cover all layers. C-swap is bounded by the observed marginals. [Audit, evidence and interpretation](https://github.com/BurnyCoder/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability/blob/main/reports/reviews/2026-11-26-scientific-audit.md)
<!-- KEY-RESULTS:END -->

### Method versus controls and baselines

The table compares triplet accuracy (TA) at each network’s selected layer. The paired columns give 95% intervals for trained Qwen minus each control, resampling whole families or orders. The last column reads the two intervals in words: *better* when an interval lies above zero, *inconclusive* when it contains zero (which does not mean equal). [Statistical replay](results/scientific-verification/geometry.json)

<!-- CONTROL-COMPARISONS:START -->
| Representation | Role | TA | Family 95% CI | Paired Δ, families | Paired Δ, orders | In plain words |
|---|---|---|---|---|---|---|
| Qwen3.5-2B | method (trained) | 0.475 | [0.427, 0.535] | — | — | reference row |
| Random Qwen | control (untrained network) | 0.382 | [0.345, 0.445] | [0.014, 0.163] | [-0.014, 0.122] | better with family blocks; inconclusive with order blocks |
| Pythia-410m step 0 | control (untrained network) | 0.402 | [0.354, 0.460] | [0.008, 0.146] | [-0.020, 0.124] | better with family blocks; inconclusive with order blocks |
| Character trigrams | baseline (spelling) | 0.332 | [0.296, 0.368] | [0.085, 0.216] | [0.059, 0.192] | better at both block levels |
| Input embeddings | baseline (input token embedding) | 0.354 | [0.293, 0.396] | [0.074, 0.203] | [0.042, 0.189] | better at both block levels |
| Name token count | baseline (name length) | 0.378 | [0.320, 0.405] | [0.054, 0.180] | [0.021, 0.151] | better at both block levels |
| Log sitelinks | baseline (popularity) | 0.365 | [0.300, 0.398] | [0.066, 0.198] | [0.038, 0.146] | better at both block levels |
<!-- CONTROL-COMPARISONS:END -->

<a id="comparing-the-model-with-baselines-and-controls-in-plain-words"></a>

**In plain words.** The six required controls leave a positive primary margin with family blocks. With orders as blocks, intervals against both untrained networks cross zero. The trained model satisfies the registered tests for overall tree distance and fine splits within orders. The lexical-discordant and GloVe-discordant tests fall short after multiplicity correction. This panel cannot identify how much co-occurrence or ecology contributed to the association. [Independent calculations](results/scientific-verification/geometry.json) · [Hypothesis decisions](results/scientific-verification/decisions.json)

### Ablations

Each row changes one choice of the readout and keeps everything else. These archived scores are point estimates without intervals, so the direction column is descriptive. Keeping the last name token and per-frame centring matters more than standardising dimensions or dropping the chat format, and replacing common names with scientific binomials matters most. [Ablation experiment](reports/experiments/05-ablations-stage4/experiment.md)

<!-- ABLATIONS:START -->
Changes to the common-name readout on the stage-1b panel. The fixed comparison uses layer 6. The peak column selects the maximum over the same panel and is descriptive.

| Readout or preprocessing | Fixed-layer TA | Peak TA | Peak layer | Δ vs main, fixed layer | In plain words |
|---|---|---|---|---|---|
| main (last token, per-template centering) | 0.475 | 0.475 | 6 | +0.000 | reference row |
| raw cosine (no centering) | 0.424 | 0.446 | 9 | -0.051 | lower than the main readout (point estimate) |
| z-scored dimensions | 0.480 | 0.480 | 6 | +0.005 | higher than the main readout (point estimate) |
| stratum-centered | 0.483 | 0.483 | 6 | +0.008 | higher than the main readout (point estimate) |
| mean over name tokens | 0.399 | 0.425 | 4 | -0.076 | lower than the main readout (point estimate) |
| raw text (no chat template) | 0.482 | 0.482 | 6 | +0.007 | higher than the main readout (point estimate) |

On a separate set of 10,950 genus-split triples with distinct common-name head nouns, common names scored 0.476 and binomials 0.320 at the same layer. [Matched contrasts](https://github.com/BurnyCoder/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability/blob/main/results/qwen35_2b/stage4/results.json)
<!-- ABLATIONS:END -->

### Supporting figures

| Top-3 PCA, layer 21 (one panel per group, highlighted against all species) | Within-group triplet accuracy by layer, vs controls |
|---|---|
| ![spotlight](results/qwen35_2b/stage1a/spotlight_layer21_pc12.png) | ![ta](results/qwen35_2b/stage1b/ta_within_by_layer.png) |
| **Flat-subspace probe, held-out families** | **Days of the week (calibration: a circle)** |
| ![probe](reports/figures/viz/probe.png) | ![days](results/qwen35_2b/stage1a/calib_days_layer12_pc12.png) |

An interactive 3D version of the PCA view, with a layer slider and hover names, is at [`results/qwen35_2b/stage1a/pca3d.html`](results/qwen35_2b/stage1a/pca3d.html). The website also has an **animated 3-D player** (the GIF in the visual summary). It shows the trained model **next to its random-init twin**, both driven by one layer clock through all 25 layers. Positions are interpolated between consecutive layers, which are aligned by orthogonal Procrustes. The two cameras are linked, the panels share one box per layer, and outlier names outside the box are counted in the title. There is also a tree overlay, and the right panel can show the expected shape of a true tree code instead.

## Concrete inputs and outputs

What goes into the model, what comes out, and how it compares with the ground truth, for the method, its untrained control, the name-statistic baselines and the readout ablations.

<!-- EXAMPLES:START -->
**Input.** Every species name goes into each of these 8 sentence frames (one user turn of the chat template for Qwen; raw text for Pythia). The scientific-name ablation drops the article, e.g. `Here is a fact about {name}.` [Prompt code](https://github.com/BurnyCoder/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability/blob/main/src/phylogeo/prompts.py)

1. `The {name} is an animal.`
2. `Here is a fact about the {name}.`
3. `Scientists studied the {name} in the wild.`
4. `This animal is called the {name}.`
5. `Tell me about the {name}.`
6. `A photo of the {name}.`
7. `My favorite animal is the {name}.`
8. `We read a book about the {name}.`

**Output.** For a neural network the readout is the hidden state at the last token of the name, centred per frame and averaged over frames, at that network's selected layer (layer 6 for Qwen3.5-2B). Character trigrams and GloVe word vectors are computed from the name text alone. Below, each query (the most-linked species of its broad group, chosen by that rule rather than by hand) is listed with its nearest other species. The *Reference tree* column is the ground truth (deepest shared ancestor, then edge count). [Recorded neighbours](https://github.com/BurnyCoder/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability/blob/main/results/qwen35_2b/examples/neighbors.json)

| Query | Reference tree | Qwen3.5-2B | Random Qwen | Character trigrams | GloVe |
|---|---|---|---|---|---|
| axolotl | fire salamander | budgerigar | capybara | hylotrupes | aardwolf |
| diving bell spider | Redback spider | great raft spider | Mediterranean recluse spider | great diving beetle | great diving beetle |
| common ostrich | greylag goose | northern giraffe | North American beaver | common roach | common quail |
| great white shark | Shortfin mako shark | tiger shark | tiger shark | great white pelican | great white pelican |
| Portuguese man o' war | Nomura's jellyfish | lion's mane jellyfish | Mediterranean mussel | European mantis | Spanish slug |
| coconut crab | red king crab | Japanese spider crab | velvet crab | velvet crab | pea crab |
| crown-of-thorns starfish | orange knobby star | common starfish | western capercaillie | common starfish | common starfish |
| housefly | stable fly | stable fly | Atlantic cod | house mouse | silverfish |
| lion | snow leopard | wolf | bonobo | lion's mane jellyfish | lion's mane jellyfish |
| common octopus | giant Pacific octopus | giant Pacific octopus | mimic octopus | mimic octopus | common cuttlefish |
| sea lamprey | pouched lamprey | European river lamprey | Mediterranean mussel | brook lamprey | loggerhead sea turtle |
| goldfish | Crucian carp | zebrafish | garfish | garfish | Crucian carp |
| Komodo dragon | Asian water monitor | Gila monster | greylag goose | emperor dragonfly | lion |

**Ablations (post hoc, descriptive).** First neighbour of the same queries when one choice of the readout changes, at the same layer 6. The binomial column uses the same species in the same order, shown by common name. [Ablation neighbours](https://github.com/BurnyCoder/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability/blob/main/results/qwen35_2b/examples/ablation_neighbors.json)

| Query | Reference tree | main (last token, per-template centering) | raw cosine (no centering) | mean over name tokens | raw text (no chat template) | scientific binomials |
|---|---|---|---|---|---|---|
| axolotl | fire salamander | budgerigar | fire salamander | olm | budgerigar | zebra shark |
| diving bell spider | Redback spider | great raft spider | great raft spider | great diving beetle | great raft spider | common periwinkle |
| common ostrich | greylag goose | northern giraffe | northern giraffe | common quail | northern giraffe | Bactrian camel |
| great white shark | Shortfin mako shark | tiger shark | tiger shark | great white pelican | tiger shark | bull shark |
| Portuguese man o' war | Nomura's jellyfish | lion's mane jellyfish | lion's mane jellyfish | crown-of-thorns starfish | lion's mane jellyfish | water buffalo |
| coconut crab | red king crab | Japanese spider crab | Japanese spider crab | pea crab | Japanese spider crab | beautiful demoiselle |
| crown-of-thorns starfish | orange knobby star | common starfish | common starfish | common starfish | common starfish | brook lamprey |
| housefly | stable fly | stable fly | oriental cockroach | house mouse | stable fly | German cockroach |
| lion | snow leopard | wolf | wolf | tiger shark | wolf | mountain zebra |
| common octopus | giant Pacific octopus | giant Pacific octopus | giant Pacific octopus | common cuttlefish | giant Pacific octopus | European squid |
| sea lamprey | pouched lamprey | European river lamprey | European river lamprey | European river lamprey | European river lamprey | blow lugworm |
| goldfish | Crucian carp | zebrafish | zebrafish | silverfish | siamese fighting fish | three-spined stickleback |
| Komodo dragon | Asian water monitor | Gila monster | Gila monster | Gila monster | Gila monster | Indonesian coelacanth |

Share of each species' 5 nearest neighbours that belong to its own taxonomic order, over all species (descriptive, no interval):

| Qwen3.5-2B | Random Qwen | Pythia-410m step 0 | Trained Pythia-410m | Character trigrams | GloVe | Reference tree |
|---|---|---|---|---|---|---|
| 0.442 | 0.123 | 0.225 | 0.339 | 0.194 | 0.274 | 0.670 |

<details><summary>Full neighbour table: three nearest species per query under every representation</summary>

Qwen3.5-2B and comparators. The query in each broad group has the most Wikidata sitelinks. Each cell lists its three nearest other species. Neural representations use their own selected layers. The reference orders neighbors by deepest common ancestor, breaking ties by edge count and then frozen row order. [Recorded neighbors](https://github.com/BurnyCoder/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability/blob/main/results/qwen35_2b/examples/neighbors.json)

| Query | Reference tree | Qwen3.5-2B | Random Qwen | Pythia-410m step 0 | Trained Pythia-410m | Character trigrams | GloVe |
|---|---|---|---|---|---|---|---|
| axolotl | fire salamander, smooth newt, alpine newt | budgerigar, fire salamander, Indonesian coelacanth | capybara, Christmas Island red crab, western capercaillie | little owl, snowy owl, thylacine | budgerigar, quokka, meerkat | hylotrupes, colossal squid, Colorado potato beetle | aardwolf, cockchafer, olm |
| diving bell spider | Redback spider, Darwin's bark spider, giant house spider | great raft spider, raft spider, Darwin's bark spider | Mediterranean recluse spider, great raft spider, Redback spider | raft spider, zebra spider, great raft spider | great raft spider, raft spider, Darwin's bark spider | great diving beetle, raft spider, zebra spider | great diving beetle, Sydney funnel-web spider, great raft spider |
| common ostrich | greylag goose, western capercaillie, greater flamingo | northern giraffe, common moorhen, greater flamingo | North American beaver, goliath birdeater, European hare | Indian peafowl, Eurasian eagle-owl, mahi-mahi | common quail, common moorhen, osprey | common roach, common kestrel, common octopus | common quail, common kestrel, common raven |
| great white shark | Shortfin mako shark, porbeagle, basking shark | tiger shark, blue shark, frilled shark | tiger shark, goblin shark, blue shark | blue shark, tiger shark, zebra shark | blue shark, frilled shark, Greenland shark | great white pelican, white stork, whale shark | great white pelican, blue shark, bull shark |
| Portuguese man o' war | Nomura's jellyfish, lion's mane jellyfish, blue jellyfish | lion's mane jellyfish, blue jellyfish, Nomura's jellyfish | Mediterranean mussel, osprey, deathstalker | common warthog, European seabass, common redshank | ruffe, Eurasian hobby, orange knobby star | European mantis, Hermann's tortoise, Chinese mitten crab | Spanish slug, African bush elephant, house cricket |
| coconut crab | red king crab, Japanese spider crab, heikegani | Japanese spider crab, red king crab, Christmas Island red crab | velvet crab, pea crab, Chinese alligator | velvet crab, red king crab, pea crab | pea crab, velvet crab, red king crab | velvet crab, pea crab, crab louse | pea crab, mangrove horseshoe crab, crab louse |
| crown-of-thorns starfish | orange knobby star, common sunstar, leather star | common starfish, sunflower sea star, lion's mane jellyfish | western capercaillie, sand lizard, great diving beetle | common starfish, goldfish, garfish | common starfish, lion's mane jellyfish, blue jellyfish | common starfish, garfish, silverfish | common starfish, orange knobby star, red king crab |
| housefly | stable fly, six-spot burnet, codling moth | stable fly, oriental cockroach, German cockroach | Atlantic cod, desert locust, mugger crocodile | emperor dragonfly, black mamba, house cricket | stable fly, emperor dragonfly, mealworm | house mouse, house sparrow, house cricket | silverfish, ruffe, cockchafer |
| lion | snow leopard, cheetah, meerkat | wolf, cheetah, polar bear | bonobo, Eurasian woodcock, American cockroach | mountain zebra, European sea sturgeon, sterlet | wolf, Asian elephant, golden eagle | lion's mane jellyfish, emperor scorpion, grey heron | lion's mane jellyfish, leopard seal, golden eagle |
| common octopus | giant Pacific octopus, mimic octopus, vampire squid | giant Pacific octopus, mimic octopus, European squid | mimic octopus, loggerhead sea turtle, great crested grebe | mimic octopus, giant Pacific octopus, mallard | mimic octopus, giant Pacific octopus, platypus | mimic octopus, common ostrich, common toad | common cuttlefish, mimic octopus, common starfish |
| sea lamprey | pouched lamprey, brook lamprey, European river lamprey | European river lamprey, brook lamprey, pouched lamprey | Mediterranean mussel, European river lamprey, northern krill | European river lamprey, pouched lamprey, brook lamprey | European river lamprey, brook lamprey, pouched lamprey | brook lamprey, pouched lamprey, European river lamprey | loggerhead sea turtle, brook lamprey, hawksbill sea turtle |
| goldfish | Crucian carp, common carp, grass carp | zebrafish, siamese fighting fish, garfish | garfish, milkfish, ocean sunfish | milkfish, garfish, silverfish | silverfish, milkfish, marbled crayfish | garfish, European goldfinch, milkfish | Crucian carp, milkfish, chimpanzee |
| Komodo dragon | Asian water monitor, common slow worm, Gila monster | Gila monster, frilled lizard, marine iguana | greylag goose, Antarctic krill, chimpanzee | merlangius, great white pelican, Hercules beetle | Gila monster, aesculapian snake, lion | emperor dragonfly, lion, koala | lion, viviparous lizard, frilled lizard |

</details>

<details><summary>All hand-picked conflict items: phylogeny versus folk or lexical similarity</summary>

| Representation | Tree closer | Tied | Other closer | Missing |
|---|---|---|---|---|
| Qwen3.5-2B | 11 | 0 | 25 | 0 |
| Random Qwen | 13 | 0 | 23 | 0 |
| Pythia-410m step 0 | 13 | 0 | 23 | 0 |
| Trained Pythia-410m | 10 | 0 | 26 | 0 |
| Character trigrams | 9 | 13 | 14 | 0 |
| GloVe | 14 | 0 | 22 | 0 |

| Item | Anchor | Tree-closer animal | Alternative | Conflict type | Qwen3.5-2B | Random Qwen | Pythia-410m step 0 | Trained Pythia-410m | Character trigrams | GloVe |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | blue whale | hippopotamus | whale shark | ecology+lexical | Other | Other | Tree | Other | Other | Other |
| 2 | Nile crocodile | house sparrow | green iguana | folk reptile | Other | Other | Tree | Other | Tie | Other |
| 3 | Atlantic bluefin tuna | human | great white shark | folk fish | Other | Other | Other | Other | Tie | Other |
| 4 | common starfish | human | common octopus | folk sea creature+lexical | Other | Tree | Other | Other | Other | Other |
| 5 | Atlantic horseshoe crab | goliath birdeater | blue crab | lexical crab | Other | Other | Other | Other | Other | Other |
| 6 | little brown bat | cattle | house mouse | folk flying mouse | Other | Tree | Tree | Other | Tree | Other |
| 7 | rock hyrax | African bush elephant | guinea pig | folk rodent-like | Tree | Other | Tree | Tree | Tie | Tree |
| 8 | thylacine | red kangaroo | gray wolf | convergence | Other | Other | Other | Tree | Tie | Tree |
| 9 | European eel | human | sea lamprey | folk eel-like | Other | Tree | Other | Other | Tree | Other |
| 10 | western honey bee | American lobster | goliath birdeater | folk bugs | Tree | Tree | Tree | Tree | Tree | Tree |
| 11 | sugar glider | red kangaroo | southern flying squirrel | convergence | Other | Tree | Other | Tree | Tree | Other |
| 12 | aardvark | African bush elephant | giant anteater | convergence | Other | Tree | Other | Other | Tie | Other |
| 13 | Chinese pangolin | cat | giant anteater | convergence | Other | Other | Other | Other | Tie | Other |
| 14 | European hedgehog | common shrew | North American porcupine | convergence spines | Tree | Other | Other | Tree | Other | Other |
| 15 | West Indian manatee | African bush elephant | walrus | ecology | Tree | Tree | Tree | Other | Tree | Tree |
| 16 | coelacanth | human | Atlantic bluefin tuna | folk fish | Other | Tree | Tree | Tree | Other | Other |
| 17 | Australian lungfish | human | Atlantic salmon | folk fish | Other | Tree | Tree | Other | Tree | Tree |
| 18 | Komodo dragon | king cobra | Nile crocodile | folk lizard-like | Other | Other | Tree | Other | Tie | Tree |
| 19 | acorn barnacle | edible crab | common limpet | folk shell | Other | Other | Other | Other | Tree | Tree |
| 20 | common woodlouse | American lobster | seven-spot ladybird | folk bug | Other | Tree | Tree | Other | Tie | Other |
| 21 | elephant shrew | African bush elephant | common shrew | lexical shrew | Other | Other | Other | Other | Tree | Other |
| 22 | red panda | raccoon | giant panda | lexical panda | Other | Other | Other | Other | Other | Other |
| 23 | koala | red kangaroo | brown bear | folk koala bear | Tree | Other | Tree | Tree | Tie | Tree |
| 24 | killer whale | bottlenose dolphin | blue whale | lexical whale | Other | Other | Other | Other | Other | Other |
| 25 | Indian flying fox | little brown bat | red fox | lexical fox | Tree | Tree | Other | Other | Other | Other |
| 26 | California sea lion | harbor seal | lion | lexical lion | Tree | Other | Other | Other | Other | Other |
| 27 | common starfish | purple sea urchin | Atlantic cod | lexical fish | Tree | Other | Tree | Tree | Other | Tree |
| 28 | moon jellyfish | sea anemone | Atlantic cod | lexical fish | Tree | Other | Other | Tree | Tie | Tree |
| 29 | silverfish | western honey bee | goldfish | lexical fish | Other | Other | Other | Other | Other | Other |
| 30 | guinea pig | house mouse | pig | lexical pig | Other | Other | Other | Other | Other | Other |
| 31 | seahorse | Atlantic cod | horse | lexical horse | Other | Tree | Other | Other | Other | Tree |
| 32 | electric eel | channel catfish | European eel | lexical eel | Other | Other | Other | Other | Other | Other |
| 33 | spotted hyena | cat | dog | folk dog-like | Tree | Tree | Other | Other | Tie | Other |
| 34 | fossa | meerkat | cat | folk cat-like | Tree | Other | Tree | Tree | Tie | Tree |
| 35 | pronghorn | giraffe | impala | folk antelope | Other | Other | Other | Other | Tie | Tree |
| 36 | bottlenose dolphin | cattle | great white shark | ecology | Other | Other | Other | Other | Tree | Tree |

</details>
<!-- EXAMPLES:END -->

<p align="center"><a href="https://burnycoder.github.io/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability/#fig-neighbor_examples"><img src="reports/figures/viz/neighbor_examples.png" alt="The 5 nearest species of each query under the reference tree, Qwen3.5-2B and its random-weight twin, coloured by the closest shared rank" width="100%"></a><br><b>The same queries with five neighbours each, coloured by the closest rank shared with the query</b> (interactive, with all 400 species, on the site)</p>

## In plain words

A language model turns every word it reads into a long list of numbers, a point in a space with thousands of directions. We gave Qwen3.5-2B the English names of 400 animals in eight everyday sentences and recorded the point for each name. Then we asked one simple question many times. Take three animals from the same broad group, for example lion, cheetah and wolf. Biology says lion and cheetah are the closest relatives, because both are cats. Does the model put lion and cheetah closer to each other than either is to wolf? Guessing gets one such question in three right.

The model gets more of them right than guessing does. It also beats stand-ins that know nothing about biology: the shared letters of the names, their length, how famous each animal is, and the same networks before any training. How sure we can be that it beats the untrained networks depends on how uncertainty is counted. Treating each animal family as an independent unit says it does. Treating whole orders, such as all carnivores, as the unit leaves the difference undecided. Replacing English names with scientific (Latin) names brings accuracy down to about chance at the same layer. The experiments that edit the model's internals could not show that the model uses this structure when it answers questions. In short, inside familiar groups the model's geometry partly mirrors the tree of life, but how and why remain open.

## For experts

- **Estimand.** Within-group rooted-triplet accuracy (TA_within) of cosine distances between Qwen3.5-2B residual-stream vectors at the last name token. Vectors are mean-centred per template over species, then averaged over 8 templates. The reference is the induced Open Tree topology. Triples lie in one named stratum (excluding the catch-all “other”) with three distinct final name words; at most 200 are sampled per decision node and nodes are weighted equally. Chance is 1/3.
- **Inference.** A max-T permutation test over all 25 hidden-state indices permutes species within strata. Family-blocked cross-fitting selects the layer, with family-block bootstrap CIs and paired CIs against six required controls: random-init Qwen3.5-2B, Pythia-410m step 0, character 3-grams, input embeddings, token count and log sitelinks. S1–S5 form one Holm family. A 10-d flat probe subspace is ablated and interchanged (C-abl, C-swap). A separate habitat family tests a discovery axis on 159 held-out species.
- **Reading.** H1 meets its family-block criterion. With order blocks, the paired intervals against both untrained networks include zero. S3 and S4 (spelling- and co-occurrence-discordant triples) are unmet after Holm. The flat probe does not beat a class-centroid-plus-noise input on all-pair correlation. C-swap is unevaluable because aligned pre/post predictions were not retained. The evidence is correlational geometry plus interventions on a coarse-class readout. No mechanism for within-group ancestry is identified. Numbers: [At a glance](#at-a-glance) and the [comparison tables](#side-by-side-comparisons).

## Where the agreement comes from

- **Groups and spelling.** Birds and mammals have the largest numbers of eligible branching points and show the clearest within-group agreement. In a separate exploratory check, the trained model still has a positive paired margin over both untrained networks when none of the names share a three-character string. On triples where spelling or GloVe actively favors a wrong answer, the corrected tests are inconclusive. [Group and baseline tables](results/qwen35_2b/SUMMARY.md#stage-1b) · [Spelling-subset replay](results/scientific-verification/geometry.json)
- **Shape and ecology.** The leading principal components show broad groups. A late component separates aquatic from ground-foraging mammals and is associated with water foraging in held-out birds. Shared ancestry and water-related names remain possible explanations. The low-dimensional plots and graph-distance comparisons do not establish a nested tree-shaped manifold. [Visual record](reports/experiments/01-pca-shape/experiment.md) · [Held-out habitat study](reports/experiments/06-habitat-addendum/experiment.md)
- **Names and probes.** At the same layer and on the same triples, scientific binomials yield lower accuracy than English common names. A supervised probe predicts tree distance across families, but a probe given only coarse group information plus noise scores higher across all pairs. Within groups, raw distances preserve more ordering than the probe on the same held-out pairs. [Name ablations](reports/experiments/05-ablations-stage4/experiment.md) · [Probe comparisons](reports/experiments/03-geometry-probes-stage2/experiment.md)
- **Shape and scale.** Across the tested probe dimensions, the Euclidean probe had a higher mean held-out correlation than the Poincaré probe at every dimension they shared. In the Pythia training series, within-group accuracy dipped early and rose later. Some checkpoint labels yielded identical distances. [Probe-dimension sweep](results/qwen35_2b/SUMMARY.md#stage-4) · [Checkpoint measurements](results/RESULTS.md#stage-5--more-models-scale-and-training-dynamics)

<a id="what-is-new"></a>

## What this study contributes

Two earlier projects asked closely related questions. Cutinha found a slightly negative overall correlation between masked mammal descriptions and the mammal tree, with a positive association when common-name head nouns were left visible. García Durán compared organism-name representations across five kingdoms with a taxonomic reference. This study asks which relatives a model places together *within* familiar animal groups. [PhyloText Mammals](https://github.com/jadencutinha/phylotext-mammals/tree/354e3bf53d76bdafd7573815f61501b4a0c46503) · [Organism representation study](https://github.com/alexgarciaduran/llm_internal_representations/tree/86c3f3737e79bb4b5cd2b6a229ba6f062151831d) · [Behavioral taxonomy comparison](https://arxiv.org/abs/2406.11131)

The study tests names against an induced phylogenetic topology. It includes a comparison inside the same coarse group, spelling and popularity controls, held-out-family probe measurements, and a separate test of a discovery-axis prediction on new species. The study also tests interventions on coarse-class answers. [Literature](reports/literature-review.md) · [Independent claim and source register](reports/reviews/2026-11-26-claim-sources.md)

## Method

The pipeline is drawn under [Architecture](#architecture).

### Data
- **Species.** 400 animals across 13 coarse groups (strata), selected by a fixed rule from Wikidata via the [QLever endpoint](https://qlever.dev/wikidata):
  - the English Wikipedia title is the common name;
  - each has an NCBI taxon id and an Open Tree match;
  - at most 3 per family;
  - polysemous names such as "jaguar" are excluded.

  The list is frozen with sha256 hashes in [`data/FREEZE.json`](data/FREEZE.json).
- **Reference tree.** The induced subtree of the [Open Tree of Life](https://tree.opentreeoflife.org/) (CC0), with ranks from the [NCBI Taxonomy](https://www.ncbi.nlm.nih.gov/taxonomy). Divergence times come from [TimeTree 5](https://timetree.org/); they are used only for S5, cached locally and not redistributed.
- **Conflict triplets.** 36 hand-curated triplets where phylogeny and folk categories disagree ([`data/conflict_triplets.csv`](data/conflict_triplets.csv)).
- **Held-out habitat set.** 79 mammals and 80 birds, with foraging strata from [EltonTraits 1.0](https://esapubs.org/archive/ecol/E095/178/).

### Representations
- **Model.** [Qwen3.5-2B](https://huggingface.co/Qwen/Qwen3.5-2B), the post-trained release, pinned revision. It is a hybrid of Gated-DeltaNet and full-attention layers (24 layers, d = 2048), run in bf16 on one 8 GB GPU with batch size 1.
- **Prompts.** 8 templates in the chat format, e.g. "My favorite animal is the {name}."
- **Readout.** The residual stream at the last token of the name, at every layer.
- **Normalization.** Each template is mean-centered over species, then the templates are averaged. Distance is cosine.

### Evaluation
- **Primary metric (H1): TA_within.**
  - Rooted-triplet accuracy on triplets (a, b | c) whose three species belong to the same named stratum and have distinct final name words. The registered rule excludes the catch-all “other” stratum and gives zero weight to nodes without an eligible triple.
  - At most 200 triplets per tree node, with equal weight per eligible decision node. Chance is 1/3.
  - Tested with a max-T permutation over layers (species shuffled within strata), family-blocked cross-fitting for layer choice, and a family-block bootstrap CI.
  - H1 also requires positive paired lower confidence bounds against every required control.
- **Secondary hypotheses (Holm-corrected).** S1 Mantel, S2 order-level TA, S3 lexical-discordant TA, S4 co-occurrence-discordant TA, S5 divergence time vs topology.
- **Causal hypotheses (Holm family of 2).** Ablation and interchange of the probe subspace (stage 3).
- The habitat addendum specifies a separate family of directional tests. Other descriptive work and recorded amendments are identified in [`reports/preregistration.md`](reports/preregistration.md#deviations).

## Runs

Every configuration in `configs/`, read from the files themselves. Runs differ in model, weights (trained release, training checkpoint or random initialization), prompt format and the name sets extracted.

<!-- RUN-MATRIX:START -->
| Run | Purpose | Model | Revision | Weights | Prompt format | Name sets |
|---|---|---|---|---|---|---|
| `pilot` | Pilot / dev run (declared in the preregistration): debug the full pipeline on Pythia-410m. | EleutherAI/pythia-410m | default branch | trained release | raw text | species, days, months, conflict |
| `power` | Power simulation on the frozen tree (preregistration 4.5). | — | — | — | — | — |
| `pythia14b` | Stage 5 (more models): Pythia scale series, final checkpoint, raw text + BOS. | EleutherAI/pythia-1.4b | default branch | trained release | raw text | species |
| `pythia14b_step0` | Stage 5 (training dynamics): Pythia-1.4B checkpoint at step 0 (log-spaced). | EleutherAI/pythia-1.4b | step0 | step-0 checkpoint (untrained) | raw text | species |
| `pythia14b_step1` | Stage 5 (training dynamics): Pythia-1.4B checkpoint at step 1 (log-spaced). | EleutherAI/pythia-1.4b | step1 | training checkpoint, step 1 | raw text | species |
| `pythia14b_step1000` | Stage 5 (training dynamics): Pythia-1.4B checkpoint at step 1000 (log-spaced). | EleutherAI/pythia-1.4b | step1000 | training checkpoint, step 1000 | raw text | species |
| `pythia14b_step143000` | Stage 5 (training dynamics): Pythia-1.4B checkpoint at step 143000 (log-spaced). | EleutherAI/pythia-1.4b | step143000 | training checkpoint, step 143000 | raw text | species |
| `pythia14b_step16000` | Stage 5 (training dynamics): Pythia-1.4B checkpoint at step 16000 (log-spaced). | EleutherAI/pythia-1.4b | step16000 | training checkpoint, step 16000 | raw text | species |
| `pythia14b_step3000` | Stage 5 (training dynamics): Pythia-1.4B checkpoint at step 3000 (log-spaced). | EleutherAI/pythia-1.4b | step3000 | training checkpoint, step 3000 | raw text | species |
| `pythia14b_step33000` | Stage 5 (training dynamics): Pythia-1.4B checkpoint at step 33000 (log-spaced). | EleutherAI/pythia-1.4b | step33000 | training checkpoint, step 33000 | raw text | species |
| `pythia14b_step512` | Stage 5 (training dynamics): Pythia-1.4B checkpoint at step 512 (log-spaced). | EleutherAI/pythia-1.4b | step512 | training checkpoint, step 512 | raw text | species |
| `pythia14b_step64` | Stage 5 (training dynamics): Pythia-1.4B checkpoint at step 64 (log-spaced). | EleutherAI/pythia-1.4b | step64 | training checkpoint, step 64 | raw text | species |
| `pythia14b_step66000` | Stage 5 (training dynamics): Pythia-1.4B checkpoint at step 66000 (log-spaced). | EleutherAI/pythia-1.4b | step66000 | training checkpoint, step 66000 | raw text | species |
| `pythia14b_step8` | Stage 5 (training dynamics): Pythia-1.4B checkpoint at step 8 (log-spaced). | EleutherAI/pythia-1.4b | step8 | training checkpoint, step 8 | raw text | species |
| `pythia14b_step8000` | Stage 5 (training dynamics): Pythia-1.4B checkpoint at step 8000 (log-spaced). | EleutherAI/pythia-1.4b | step8000 | training checkpoint, step 8000 | raw text | species |
| `pythia160m` | Stage 5 (more models): Pythia scale series, final checkpoint, raw text + BOS. | EleutherAI/pythia-160m | default branch | trained release | raw text | species |
| `pythia1b` | Stage 5 (more models): Pythia scale series, final checkpoint, raw text + BOS. | EleutherAI/pythia-1b | default branch | trained release | raw text | species |
| `pythia28b` | Stage 5 (more models): Pythia scale series, final checkpoint, raw text + BOS. | EleutherAI/pythia-2.8b | default branch | trained release | raw text | species |
| `pythia410m` | Second trained model / control: Pythia-410m final checkpoint (raw text + BOS). | EleutherAI/pythia-410m | default branch | trained release | raw text | species, conflict |
| `pythia410m_step0` | Second untrained control: Pythia-410m step0 (random init checkpoint). | EleutherAI/pythia-410m | step0 | step-0 checkpoint (untrained) | raw text | species, conflict |
| `pythia70m` | Stage 5 (more models): Pythia scale series, final checkpoint, raw text + BOS. | EleutherAI/pythia-70m | default branch | trained release | raw text | species |
| `qwen35_08b` | Stage 5 (more models): smaller sibling of the primary model (post-trained, chat template). | Qwen/Qwen3.5-0.8B | 2fc06364 | trained release | chat template | species, conflict |
| `qwen35_2b` | Primary model (stage 1a, 1b): Qwen3.5-2B post-trained release, chat template, bf16 on GPU. | Qwen/Qwen3.5-2B | 15852e8c | trained release | chat template | species, days, months, conflict, species_polysemous |
| `qwen35_2b_random` | Untrained control: Qwen3.5-2B architecture with random weights (seed 0). | Qwen/Qwen3.5-2B | 15852e8c | random init (seeded) | chat template | species, days, months, conflict |
| `qwen35_2b_raw` | Stage 4 ablation: Qwen3.5-2B with raw text prompts (no chat template). | Qwen/Qwen3.5-2B | 15852e8c | trained release | raw text | species |
| `qwen3_17b` | Stage 5 (more models): standard full-attention Qwen architecture (post-trained, chat template). | Qwen/Qwen3-1.7B | 70d244cc | trained release | chat template | species, conflict |

Every run is inference only (no LLM weights are trained); the only trained components are the small stage-2 and stage-4 probes. Name sets are those listed in each config; the binomial ablation and the habitat addendum add `species_sci` and `heldout_eco` to `qwen35_2b` with `--name-sets` (see How to run). Planned order, GPU budget and what each stage computes: [planned runs](reports/planned-runs.md). Generated from `configs/*.yaml`.
<!-- RUN-MATRIX:END -->

## How to run

To reproduce the published tables, figures, release cards and paper from the saved evidence, install the locked environment, Pandoc, Chrome for Kaleido, and run the following command. This path uses no training or inference. For raw statistical replay, cache locations and required original files, see the [pipeline guide](docs/pipeline.md#reproducing-the-independent-audit).

```powershell
uv sync --frozen
uv run --frozen python -m phylogeo.verification --render-only
```

### Original experiment workflow


The original extraction and training workflow used Python 3.12, [uv](https://docs.astral.sh/uv/), and an NVIDIA GPU with 8 GB or more (CUDA 13 wheels support Blackwell sm_120).

```powershell
uv sync --frozen
```

```powershell
Copy-Item .env.example .env
```

Edit `.env` so that `HF_HOME` and `DATA_DIR` point to a drive with enough space: about 15 GB for the main analyses, plus about 50 GB of model checkpoints for stage 5.

```powershell
uv run pytest
```

The species set and trees are already frozen in `data/`. The rebuild below re-queries Wikidata and Open Tree, and changes the hashes if those sources changed:

```powershell
uv run python -m phylogeo.run --phases species
```

Extract activations for the main model and the controls. This needs the GPU and takes about 10 minutes per model:

```powershell
uv run python -m phylogeo.run --config configs/qwen35_2b.yaml --phases extract
```

```powershell
uv run python -m phylogeo.run --config configs/qwen35_2b_random.yaml --phases extract
```

```powershell
uv run python -m phylogeo.run --config configs/pythia410m_step0.yaml --phases extract
```

```powershell
uv run python -m phylogeo.run --config configs/pythia410m.yaml --phases extract
```

Run all analyses for the main model. Stages 3 and 4 use the GPU:

```powershell
uv run python -m phylogeo.run --config configs/qwen35_2b.yaml --phases dates,pca,power,analyze,conflict,stage2,stage3,stage4,eco,stage6
```

Stage 4 needs two extra extractions first: `--phases extract --name-sets species_sci`, and `configs/qwen35_2b_raw.yaml`. The habitat addendum needs `--phases extract --name-sets heldout_eco`.

The post-hoc ablation output examples in [Concrete inputs and outputs](#concrete-inputs-and-outputs) reuse those stage-4 activations (CPU, about two minutes):

```powershell
uv run python -m phylogeo.run --config configs/qwen35_2b.yaml --phases ablation_examples
```

Stage 5 runs `extract` and `scale` for each config in `configs/` (Qwen3.5-0.8B, Qwen3-1.7B, Pythia 70m–2.8b, Pythia-1.4B checkpoints), then:

```powershell
uv run python -m phylogeo.run --phases scale_summary
```

Regenerate every table, the website and the paper from `results/`:

```powershell
uv run --frozen python -m phylogeo.verification --render-only
```

`viz_data` is the only step here that reads the activations (CPU, about a minute); it writes the compact files in `results/qwen35_2b/viz/` that the interactive figures use. PNG export uses [kaleido](https://github.com/plotly/Kaleido), which needs a local Chrome.

### What happens when you run it
1. **`species`** queries Wikidata, matches names to Open Tree and NCBI, applies the selection rules, and freezes `data/species.csv` and `data/species_tree.nwk`.
2. **`extract`** renders 8 prompts per species and runs one forward pass per prompt. It stores the last-name-token and mean-name-token residual stream of every layer as float32 arrays in `DATA_DIR/activations/<run>/<name_set>/`. Extraction progress and selected prompt examples are logged to `logs/`.
3. **`pca`** produces stage-1a plots (2D, 3D, spotlight, zoom, calibration) and the H1a checks.
4. **`analyze`** samples rooted triplets from the tree and computes TA, Mantel and the controls with permutation tests and bootstrap CIs (stage 1b). **`conflict`** scores the conflict triplets.
5. **`stage2`** to **`stage6`** run the analyses described above. Each writes `results/<run>/<stage>/results.json` and figures. **`examples`** and **`ablation_examples`** list the nearest species of the rule-chosen queries in `results/<run>/examples/`.
6. **`report`** turns all JSON into `results/RESULTS.md`, `results/<run>/SUMMARY.md`, the headline block of `reports/summary.md`, and the generated blocks of this README: at a glance, hypotheses, comparisons with controls and baselines, ablations, inputs and outputs, and the run matrix (read from `configs/`).
7. **`viz_data`** derives tree-ordered distance percentiles, 2-D PCA coordinates (including the Brownian-motion-on-tree expectation) and every species' nearest neighbours. **`site`** builds the labelled interactive figures (`src/phylogeo/viz/figures.py`), exports their PNGs to `reports/figures/viz/`, redraws the one-image overview (`reports/figures/overview.png`) and the conference poster (`reports/figures/poster.png`, `.pdf`), refreshes the *Visual summary* gallery of this README, and writes `site/`. **`paper`** builds `reports/paper.pdf` with [Typst](https://typst.app/).

More detail is in [docs/pipeline.md](docs/pipeline.md).

## Live training dashboard

Probe training in stage 2 streams its metrics to [trackio](https://github.com/gradio-app/trackio). The dashboard must use the same `HF_HOME` as the training process:

```powershell
$env:HF_HOME="D:/AI/hf_cache"; uv run trackio show --project phylogeo-probes
```

Then open http://127.0.0.1:7860.

## Features and technologies
- **Data:** Wikidata (QLever SPARQL), Open Tree of Life API, NCBI taxdump, TimeTree 5, EltonTraits.
- **Model and extraction:**
  - [PyTorch](https://pytorch.org/) (CUDA 13), [transformers](https://github.com/huggingface/transformers) 5.
  - Forward hooks for ablation and interchange.
  - The chat-template name span is located with tokenizer offset mappings.
- **Statistics:**
  - Rooted-triplet accuracy with node balancing.
  - Max-T permutation tests over layers; Mantel and partial Mantel; family-block bootstrap; Holm correction for confirmatory families and BH-FDR over the registered exploratory family.
- **Geometry:**
  - kNN geodesics ([scipy](https://scipy.org/)).
  - Gromov δ ([Khrulkov et al. 2020](https://arxiv.org/abs/1904.02239)).
  - Neighbor-joining ([scikit-bio](https://scikit.bio/)) and Robinson–Foulds distance ([DendroPy](https://jeetsukumaran.github.io/DendroPy/)).
  - Goodfire-style flat probe in Euclidean, angular and Poincaré variants.
- **Visualization and reporting:**
  - Labelled interactive [Plotly](https://plotly.com/python/) figures (ground truth, positive and negative results), each with a verdict computed from the results; PNG export with kaleido for the README.
  - A one-image overview of the whole study and a NeurIPS-format conference poster (PNG and print-size PDF), both drawn with matplotlib and redrawn from the results on every render.
  - README blocks generated from the results and configs: highlights, hypothesis ledger, control, baseline and ablation tables with plain-language readings, input and output examples, run matrix.
  - An animated, interactive side-by-side 3-D view of the top-3 principal components at every layer, trained vs random-init (custom player on Plotly.js with linked cameras; animated GIF via kaleido and [Pillow](https://pillow.readthedocs.io/) for the README).
  - A nearest-neighbour explorer for all 400 species on the site; 3D PCA with a layer slider; matplotlib stage figures; trackio.
  - Colour palette validated for colour-vision deficiencies (four fixed categorical hues, one sequential blue ramp).
  - Typst paper; static GitHub Pages site.
- **Reproducibility:**
  - uv lockfile, pinned model revisions, frozen and hashed species set.
  - Seeded independent random streams.
  - A pytest suite with ground-truth statistical checks (exact tree metrics, null calibration, hook edits).

## Repository layout

```
src/phylogeo/     package: data/ (species, tree, NCBI, held-out), prompts, extract, geometry,
                  stats/ (triplets, mantel), baselines, simulate, probes/, causal, behavior,
                  analysis (stage 1b), stage2..stage6, eco, viz/, report, site, paper, run (entry point)
tests/            pytest suite
configs/          one YAML per run (model, revision, controls)
data/             frozen species set, trees, conflict and held-out sets (CC0 sources)
results/          raw results (JSON) and figures per run and stage; RESULTS.md (generated)
reports/          literature review, preregistration, plan, progress, experiments/, reviews/, paper
docs/             pipeline documentation
logs/             timestamped run logs (prompts and outputs)
```

## Data and models on Hugging Face
- Collection: [Phylogenetic geometry of the tree of life in LLMs](https://huggingface.co/collections/BurnyCoder/phylogenetic-geometry-of-the-tree-of-life-in-llms-6afffc252e04f452d5e7d905)
- Frozen species set, Open Tree trees and conflict triplets: [BurnyCoder/phylogenetic-geometry-species](https://huggingface.co/datasets/BurnyCoder/phylogenetic-geometry-species)
- Saved residual-stream activations, organized by run and available name set: [BurnyCoder/phylogenetic-geometry-activations](https://huggingface.co/datasets/BurnyCoder/phylogenetic-geometry-activations)
- Flat-subspace probe trained on all 400 species (safetensors, with PCA): [BurnyCoder/phylogeo-flat-probe-qwen3.5-2b](https://huggingface.co/BurnyCoder/phylogeo-flat-probe-qwen3.5-2b). The separate held-out fits and class-control results are described on the model card and in the paper.
- Interactive results site: https://burnycoder.github.io/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability/

## Documentation

The paper includes the original discovery projection, subgroup results, probe-dimension sweep and chronological checkpoint tables. The bibliography gives the primary sources for the related work and methods. [Paper](reports/paper.pdf) · [Bibliography](reports/references.bib) · [Full result tables](results/RESULTS.md)
- [Literature review](reports/literature-review.md) · [State-of-the-art methods review](reports/state-of-the-art-review.md)
- [Preregistration and deviations](reports/preregistration.md) · [Planned runs](reports/planned-runs.md) · [Plan](reports/plan.md) · [Progress](reports/progress.md)
- [Experiments](reports/experiments/experiments.md) · [Learnings](reports/experiments/learnings.md) · [Reviews](reports/reviews/)
- [All results tables (generated)](results/RESULTS.md) · [Summary](reports/summary.md)

## To-do
- [x] Literature and state-of-the-art review; preregistration and run matrix
- [x] Tests and core implementation; species set frozen; power simulation
- [x] Stage 1a (PCA look), stage 1b (confirmatory tests), stage 2 (geometry and probes)
- [x] Stage 4 (ablations) and Addendum A (habitat axis on held-out species)
- [x] Stage 3: behaviour and corrected causal rerun with 99 random subspaces and a class-only control (deviations 19–20)
- [x] Stage 5: Qwen3.5-0.8B, Qwen3-1.7B, Pythia scale series and Pythia-1.4B training checkpoints
- [x] Stage 6: sensitivity
- [x] Independent final review (round 1) and fixes ([review](reports/reviews/2026-11-20-final-review-round1.md))
- [x] Paper, website (GitHub Pages), Hugging Face activations and probe weights
- [x] Final fact-check and red-team review ([round 1](reports/reviews/2026-11-20-final-review-round1.md), [stage-3 causal](reports/reviews/2026-11-20-stage3-causal-review.md))
- [x] [Independent scientific reanalysis, 26 November](reports/reviews/2026-11-26-scientific-audit.md), including exact frozen-file checks and a separate [source register](reports/reviews/2026-11-26-claim-sources.md).
- Next, from the audit:
  - register an order-level block bootstrap, or a hierarchical one, as the primary uncertainty estimate for any follow-up;
  - add a co-occurrence-neutral analysis, analogous to the spelling-neutral one, using Pile n-gram counts.
- Possible extensions:
  - an ecology and body-size baseline (EltonTraits trait distance) for mammals and birds, to separate ecology from phylogeny (final review S6);
  - S5 within-stratum rank bins with their own null, and a family-block bootstrap for the behavioural accuracy (final review S4, S8);
  - re-run the power simulation with at least 200 simulations per cell; the current one uses 40;
  - bootstrap intervals for the stage-4 ablation scores, which the README reports as point estimates;
  - larger models (needs more than 8 GB);
  - a co-occurrence control from Pile n-gram counts (infini-gram);
  - steering along the probe subspace;
  - SAE features once an SAE for post-trained Qwen3.5-2B exists.

*Author: Libor "Burny" Burian.*
