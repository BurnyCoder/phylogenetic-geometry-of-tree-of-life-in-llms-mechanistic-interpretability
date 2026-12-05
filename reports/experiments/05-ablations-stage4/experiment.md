# Experiment 05 (stage 4): ablations

Common and scientific names must be compared on the same eligible triples at the same layer. The result changes with name choice and token readout. A point estimate close to one-third does not establish equivalence to chance. The probe variants are recorded outcomes from the original fits. [Independent analysis](../../reviews/2026-11-26-scientific-audit.md#ablations-sensitivity-and-model-scale) · [Dated original experiment record](https://github.com/BurnyCoder/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability/blob/cc36b9134981497d6006359183261381c25177ac/reports/experiments/05-ablations-stage4/experiment.md)

**Status:** done 2026-11-20 (exploratory).
- **Commands:**
  ```powershell
  uv run python -m phylogeo.run --config configs/qwen35_2b.yaml --phases stage4
  ```
  Extra extractions, run first:
  - `--phases extract --name-sets species_sci` (scientific binomials);
  - `configs/qwen35_2b_raw.yaml` (no chat template).
- **Numbers:** auto-generated in [`results/qwen35_2b/SUMMARY.md`](../../../results/qwen35_2b/SUMMARY.md), section "Stage 4".

## What changes, one at a time
- Readout: last name token vs mean over name tokens.
- Distance normalization: per-template centering (main) vs raw cosine, z-scored dimensions, stratum-centered.
- Prompt format: chat template vs raw text.
- Names: common names vs scientific binomials. Binomial triplets are split above genus, because congeners share the genus token.
- Species set: polysemous names included (414 species, combined Open Tree tree).
- Probe:
  - dimension k ∈ {2, 3, 5, 10, 20};
  - metric angular / Euclidean / Poincaré at k ∈ {2, 5, 10};
  - within-group held-out evaluation, compared with the shuffled-tree probe.
- Geodesic: the kNN k used for the graph.

## What changed the scores

At the common-name layer, omitting centering or taking the mean over the tokens of a name lowers within-group accuracy. Raw-text prompts, within-stratum centering and per-dimension standardization yield values close to the main estimate on this panel. These are one-change-at-a-time descriptions. The scientific-name comparison restricts both representations to the same genus-split triples and also excludes shared final words. This matters because a binomial contains its genus explicitly. [Readout and matched-binomial tables](../../../results/qwen35_2b/SUMMARY.md#stage-4)

## Output examples under each ablation (post hoc, 5 December 2026)

Added for the README's concrete input and output examples, after all scores above were known. The `ablation_examples` phase lists the three nearest species of the same rule-chosen queries as the archived examples (the most-linked species of each stratum) under each readout variant. It uses the same layer and the same distance construction as stage 4. It reads the saved activations on the CPU and writes a separate file, so the archived examples are unchanged. The main-readout neighbours reproduce the archived Qwen neighbours exactly. Averaging over name tokens pulls in names that share a word (*housefly* → *house mouse*, *house cricket*), and binomials at this layer mostly return unrelated species. These are descriptive examples; no hypothesis or score changed. [Ablation neighbours](../../../results/qwen35_2b/examples/ablation_neighbors.json) · [Code](../../../src/phylogeo/examples.py) · [README table](../../../README.md#concrete-inputs-and-outputs)

```powershell
uv run python -m phylogeo.run --config configs/qwen35_2b.yaml --phases ablation_examples
```

Euclidean, angular and Poincaré probes were compared at several output dimensions. Metric, bottleneck size and coarse-group information can all affect held-out correlation. The associated table records each comparison and seed spread. It also distinguishes a pooled within-group correlation from the mean of correlations calculated separately in each eligible stratum. [Probe ablations](../../../results/qwen35_2b/stage4/results.json) · [Held-out comparison](../03-geometry-probes-stage2/experiment.md)
