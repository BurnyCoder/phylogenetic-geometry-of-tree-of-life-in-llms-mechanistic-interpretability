"""Readable manuscript tables sourced from the archived experimental measurements."""

from phylogeo.config import RESULTS_DIR
from .publication import group_table, interval, num, src, table
from .statistics import MAIN, read_json


def discovery_and_groups():
    """Summarize the original PCA checks and the fixed-layer group estimates."""
    checks = read_json(RESULTS_DIR / MAIN / "stage1a/checks.json")
    original = read_json(RESULTS_DIR / MAIN / "stage1b/results.json")
    habitat = read_json(RESULTS_DIR / MAIN / "eco/results.json")
    peak = max(checks, key=lambda row: row["C1_purity"])
    axis = next(row for row in checks if row["layer"] == habitat["layer"])
    return (f"The highest five-neighbor broad-group purity in the first three PCs was {num(peak['C1_purity'])} "
            f"at layer {peak['layer']} (permutation mean {num(peak['C1_purity_null'])}). In the discovery panel, "
            f"PC1 at layer {axis['layer']} accounted for {100 * axis['explained_variance_ratio'][0]:.1f}% of the variance. "
            "These layer summaries were inspected during exploration. "
            + src("All layer checks", f"results/{MAIN}/stage1a/checks.json") + "\n\n"
            "The table gives within-group triplet accuracy (TA) at the common-name layer. Each eligible branching "
            "point has equal weight within a row. The original family-block intervals are marginal for each group. "
            "Small groups can have wide intervals or very few contributing nodes. "
            + src("Group observations", f"results/{MAIN}/stage1b/results.json") + "\n\n" + group_table(original))


def ablation_table(plain=False):
    """Stage-4 readout and preprocessing changes at the fixed common-name layer, then the matched common-name versus
    binomial contrast. ``plain`` (README) adds the point difference from the main readout and its direction; these
    archived scores have no interval, so the direction is descriptive."""
    stage4 = read_json(RESULTS_DIR / MAIN / "stage4/results.json")
    variants = stage4["variants"]
    name_key = "scientific binomials (genus-split triplets)"
    rows = [[name, num(v["ta_within_modal"]), num(v["ta_within_max"]), v["argmax_layer"]]
            for name, v in variants.items() if name != name_key]
    headers = ["Readout or preprocessing", "Fixed-layer TA", "Peak TA", "Peak layer"]
    if plain:
        main = next(v for k, v in variants.items() if k.startswith("main"))["ta_within_modal"]
        delta = {k: v["ta_within_modal"] - main for k, v in variants.items()}
        rows = [[*r, f"{delta[r[0]]:+.3f}", "reference row" if r[0].startswith("main") else
                 ("lower" if delta[r[0]] < 0 else "higher") + " than the main readout (point estimate)"] for r in rows]
        headers += ["Δ vs main, fixed layer", "In plain words"]
    name = variants[name_key]
    return "\n\n".join([
        f"Changes to the common-name readout on the stage-1b panel. The fixed comparison uses layer {stage4['modal_layer']}. "
        "The peak column selects the maximum over the same panel and is descriptive.",
        table(headers, rows),
        f"On a separate set of {name['n_head_disjoint']:,} genus-split triples with distinct common-name head nouns, "
        f"common names scored {num(name['head_disjoint_common_names_modal'])} and binomials "
        f"{num(name['head_disjoint_binomial_modal'])} at the same layer. "
        + src("Matched contrasts", f"results/{MAIN}/stage4/results.json")])


def readout_and_probes():
    """Keep the original probe fits distinct from the matched common/binomial comparison."""
    stage4 = read_json(RESULTS_DIR / MAIN / "stage4/results.json")
    sweep = stage4["probe"]
    metrics = ("angular", "euclid", "poincare")
    fits_by_dim = {}
    for key, fit in sweep.items():
        metric, _, dimension = key.partition("_k")
        if metric in metrics and dimension.isdecimal():
            fits_by_dim.setdefault(int(dimension), {})[metric] = num(fit["test_test_pearson"])
    by_dim = [[dim, *[fits.get(metric, "—") for metric in metrics]] for dim, fits in sorted(fits_by_dim.items())]

    stage2 = read_json(RESULTS_DIR / MAIN / "stage2/results.json")["probe"]
    inputs = {"model": "Qwen", "shuffled_tree": "Shuffled tree", "random_init": "Random Qwen",
              "glove": "GloVe", "class_blob": "Class centroid + noise"}
    probe_rows = []
    for key, label in inputs.items():
        fit = stage2[key]
        mean, sd = fit["test_test_pearson"]
        probe_rows.append([label, f"{mean:.3f} ± {sd:.3f}", num(fit["train_train_pearson"][0]),
                           num(fit["test_test_within_stratum_spearman"][0])])
    return "\n\n".join([
        ablation_table(),
        "For the main angular probe, the all-pair columns are Pearson correlations with edge-count path length. "
        "The last column averages held-out Spearman correlations computed separately within each eligible stratum. "
        "The ± value is the SD across the five original seed settings.",
        table(["Input or control", "Held-out r ± SD", "Training r", "Within-group ρ"], probe_rows),
        "The metric and dimension sweep reports mean held-out all-pair Pearson correlations over three seed settings. "
        "A dash marks an unrun combination. The archive reports these fits under its original target scaling and layer selection.",
        table(["Dimension", "Angular", "Euclidean", "Poincaré"], by_dim),
        src("Probe fits", f"results/{MAIN}/stage2/results.json") + " " + src("Metric sweep", f"results/{MAIN}/stage4/results.json"),
    ])


def behavior_diagnostics():
    """Report observable paired-choice agreement and the original off-target loss check."""
    original = read_json(RESULTS_DIR / MAIN / "stage3/results.json")
    choices = original["behavior_species_triplets"]
    accuracy = original["class_accuracy"]
    ablation = original["C_abl"]
    return (f"On the same {choices['n']} within-group questions, the readout's distance ordering chose the "
            f"tree-closer answer on {num(choices['representation_pairwise_accuracy_same_triplets'])} of trials. "
            f"Behavior and distance ordering agreed on {num(choices['agreement_behavior_vs_representation'])}. "
            f"On a separate task, the model selected the correct class word on {num(accuracy['accuracy'])} of "
            f"{accuracy['n']} animals with a scored class. In the expanded run, mean neutral-sentence next-token loss "
            f"was {ablation['neutral_loss_base']:.4f} unedited, {ablation['neutral_loss_probe_ablated']:.4f} "
            f"after probe ablation and {ablation['neutral_loss_random_ablated']:.4f} after random ablation. "
            + src("Behavior and loss measurements", f"results/{MAIN}/stage3/results.json"))


def perturbation_table():
    """Empirical ranges across recorded perturbations, with margins only where controls were rerun."""
    archive = read_json(RESULTS_DIR / MAIN / "stage6/results.json")
    rows = []
    for key, label in [("triplet_seed", "Triplet draw"), ("species_subsample", "Species subsample")]:
        result = archive[key][MAIN]
        margin = archive[key]["margin_vs_best_control"]["min"]
        rows.append([label, len(result["values"]), num(result["mean"]),
                     interval([result["min"], result["max"]]), num(margin)])
    for key, values in archive["templates"].items():
        result = values["ta_within"]
        rows.append([f"Templates ({key.replace('_', ' ')})", len(result["values"]), num(result["mean"]),
                     interval([result["min"], result["max"]]), "—"])
    return (table(["Perturbation", "Draws", "Mean TA", "Observed range", "Smallest paired margin"], rows)
            + "\n\nThe ranges describe the actual draws. Each margin uses the strongest control evaluated on that draw. "
            "The template archive contains model-only scores. " + src("Per-draw scores", f"results/{MAIN}/stage6/results.json"))
