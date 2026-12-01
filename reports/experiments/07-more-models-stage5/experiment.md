# Experiment 07 (stage 5): more models (scale, architecture, training dynamics)

The audit replayed each row from saved vectors. The step-zero and step-one Pythia-1.4B distance matrices match exactly, as do the final and last checkpoint rows. The Pythia series describes one training trajectory. Between-model comparisons cannot isolate the effect of size or architecture. [Independent analysis](../../reviews/2026-11-26-scientific-audit.md#ablations-sensitivity-and-model-scale) · [Dated original experiment record](https://github.com/BurnyCoder/phylogenetic-geometry-of-tree-of-life-in-llms-mechanistic-interpretability/blob/cc36b9134981497d6006359183261381c25177ac/reports/experiments/07-more-models-stage5/experiment.md)

**Status:** done 2026-11-20 (descriptive; no confirmatory test). This is planned run R5 in [planned-runs](../../planned-runs.md).

**Commands:** for each config the chain runs `extract`, then `scale`, then the summary:
```powershell
uv run python -m phylogeo.run --config configs/<run>.yaml --phases extract,scale
```
```powershell
uv run python -m phylogeo.run --phases scale_summary
```

**Numbers:** auto-generated in [`results/RESULTS.md`](../../../results/RESULTS.md), section "Stage 5", from `results/stage5/summary.json`. The size column uses the nominal sizes in that consolidated archive, including the two Qwen3.5 model names. The original per-run JSON files used different size estimates for those two checkpoints. [Scale summary code](../../../src/phylogeo/stage5.py) · [Figures](../../../results/stage5/)

## Why
- **Scale within a family.** Does within-group tree order grow with model size? This uses Qwen3.5-0.8B vs 2B, and Pythia from 70M to 2.8B. The Pythia checkpoints share the Pile training setting.
- **Architecture.** Is the effect specific to Qwen3.5's hybrid Gated-DeltaNet attention? Qwen3-1.7B is a standard full-attention model of similar size.
- **Training dynamics.** When does the structure appear during training? This uses 12 log-spaced Pythia-1.4B checkpoints, from step 0 (untrained) to 143,000.

## Method
- **Same setup for every model.** Identical species, templates, triplets (the stage-1b sample, same seed) and metric.
- **Prompt format.** Chat format for the post-trained Qwen models; raw text with BOS for Pythia.
- **Statistics per run.**
  - TA_within at every layer.
  - A max-T permutation p-value with 199 within-stratum permutations. The floor is 0.005; a lighter null than stage 1b, because these runs are descriptive.
  - The family cross-fitted TA_within with 10 splits.
  - The Mantel correlation at the cross-fitted layer.
- **Comparison lines.** The untrained references (random-init Qwen3.5-2B, Pythia-410m step 0) and the lexical baselines from stage 1b are drawn as reference lines. Pythia-1.4B step 0 is the untrained reference for the checkpoint series.

## Reading the series

In the Pythia size series the larger endpoint has higher accuracy than the smallest. Intermediate sizes do not give a strictly monotonic sequence. The Pythia-1.4B checkpoint curve shows an early dip and a later rise. Comparing checkpoints along that trajectory keeps the architecture fixed, while comparing Qwen with Pythia also changes the tokenizer, data, and training procedure. Identical distance-matrix digests identify duplicated measurements at the ends of the series. [All checkpoint rows and digests](../../../results/scientific-verification/scale.json) · [Scale and training plots](../../../results/RESULTS.md#stage-5--more-models-scale-and-training-dynamics)

The full checkpoint table gives block count, peak accuracy, the depth of the first peak, cross-fitted accuracy, modal layer and the archived global edge-count correlation at its own layer. Final releases are ordered by model family and nominal size. Intermediate Pythia checkpoints are ordered by training step, including labels that produced duplicate measurements. [Checkpoint table](../../../results/RESULTS.md#stage-5--more-models-scale-and-training-dynamics) · [Original checkpoint records](../../../results/stage5/summary.json)

The scale runs use fewer family splits and permutations than the primary test. Each untrained comparison line needs the same cross-fitted statistic as the models on the plot. A single training trajectory gives no estimate of variation across independent training seeds. [Run configurations](../../../configs) · [Pythia suite](https://arxiv.org/abs/2304.01373)
