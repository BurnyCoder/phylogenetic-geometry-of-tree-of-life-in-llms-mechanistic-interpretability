"""Model-free regression checks for the estimands audited in November 2026."""

import numpy as np

from phylogeo.verification.statistics import pair_scores, transition_bounds, holm_family


def test_registered_ties_and_historical_minimum_sharing():
    # Columns cover a strict win, a strict loss, both kinds of two-way tie and a three-way tie.
    sister = np.array([0, 3, 0, 3, 1])
    first = np.array([1, 0, 0, 0, 1])
    second = np.array([2, 1, 2, 0, 1])
    np.testing.assert_allclose(pair_scores(sister, first, second), [1, 0, 1/3, 1/3, 1/3])
    np.testing.assert_allclose(pair_scores(sister, first, second, historical=True), [1, 0, .5, 0, 1/3])


def test_transitions_from_aggregate_rates():
    assert transition_bounds(200, 4, 11) == [7, 11]
    assert transition_bounds(10, 9, 8) == [0, 1]


def test_unevaluable_slot_counts_in_holm_family():
    result = holm_family({"a": .01, "b": None, "c": .02, "d": .7})
    assert result == {"a": .04, "b": None, "c": .06, "d": 1.0}


def test_dating_midrank_optimization_preserves_ties():
    from scipy.stats import rankdata
    from phylogeo.verification.dating import centered_ranks

    keys = np.random.default_rng(42).integers(0, 60, 7800)
    np.testing.assert_array_equal(centered_ranks(keys, 60), rankdata(keys) - (len(keys) + 1) / 2)


def test_time_maximum_uses_identical_relabelings_at_each_layer(monkeypatch):
    from types import SimpleNamespace
    import pandas as pd
    from scipy.stats import rankdata
    from phylogeo.verification import dating

    n = 12
    i, j = np.triu_indices(n, 1)
    rng = np.random.default_rng(55)
    lca = np.zeros((n, n), int)
    lca[i, j] = lca[j, i] = np.arange(len(i))
    depth, age = rng.integers(1, 8, size=len(i)), rng.integers(1, 19, size=len(i))
    d = rng.integers(1, 7, (3, n, n))
    d = d + d.swapaxes(1, 2)
    frame = pd.DataFrame({k: ["one"] * n for k in ["stratum", "phylum", "class", "order", "family", "genus"]})
    perms = [rng.permutation(n) for _ in range(19)]
    monkeypatch.setattr(dating, "permutations", lambda *args: iter(perms))
    result = dating.evaluate_time(d, SimpleNamespace(lca=lca, depth=depth), frame, age, len(perms))
    def residual(v):
        rank = rankdata(v)
        design = np.column_stack((np.ones(len(i)), rankdata(depth)))
        return rank - design @ np.linalg.lstsq(design, rank, rcond=None)[0]
    r = np.array([[np.corrcoef(residual(layer[p[i], p[j]]), residual(age))[0, 1] for layer in d]
                  for p in (np.arange(n), *perms)])
    observed, null = abs(r[0]), abs(r[1:]).max(axis=1)
    np.testing.assert_allclose(result["partial"]["by_layer"], r[0], atol=1e-12)
    assert result["partial"]["p_global_max"] == (1 + sum(null >= observed.max())) / (1 + len(null))
    np.testing.assert_allclose(result["partial"]["p_adjusted_by_layer"],
                               [(1 + sum(null >= v)) / (1 + len(null)) for v in observed])


def test_public_decisions_use_their_registered_estimands():
    from phylogeo.verification.publication import assemble
    from phylogeo.verification.statistics import MAIN

    g, d, o, verdict = assemble()
    assert verdict["raw_p"]["S5"] == d["partial"]["p_global_max"]
    assert verdict["raw_p"]["S5"] != d["partial"]["p_fixed_by_layer"][verdict["layer"]]
    assert all(v["historical_max_abs_profile_error"] < 1e-10 for v in g["models"].values())
    assert g["family"][MAIN]["ci"][0] > 1 / 3
    assert g["order"]["pythia410m_step0"]["difference_ci"][0] < 0
    assert g["secondary"]["S2"]["triplets"] < g["secondary"]["S2_broad"]["triplets"]
    assert o["causal"]["expanded"]["registered_holm"]["new_switch"] is None
    assert o["conflict"]["summary"]["char3"]["tie"] > 0
    assert o["habitat"]["holm"]["M2"] is None


def test_zero_weight_neighbour_edges_are_retained():
    from phylogeo.geometry import knn_geodesic
    from phylogeo.verification.graph import graph_distances
    d = np.array([[0., 0, 1], [0, 0, 1], [1, 1, 0]])
    got, k = knn_geodesic(d)
    independent_k, expected = graph_distances(d)
    assert k == independent_k == 1
    np.testing.assert_array_equal(got, expected)
    np.testing.assert_array_equal(got, d)


def test_neighbor_tables_preserve_archived_order_and_all_comparators():
    from phylogeo.config import RESULTS_DIR
    from phylogeo.verification.publication import neighbor_examples
    from phylogeo.verification.statistics import MAIN, read_json

    records = read_json(RESULTS_DIR / MAIN / "examples/neighbors.json")
    full_rows = neighbor_examples().splitlines()[2:]
    compact_rows = neighbor_examples(compact=True).splitlines()[2:]
    comparators = ["tree", *[r for r in records["representations"] if r != "tree"]]
    for query, full, compact in zip(records["queries"], full_rows, compact_rows, strict=True):
        cells = [cell.strip() for cell in full.strip("|").split("|")]
        assert cells == [query["name"], *[", ".join(query["neighbors"][r]) for r in comparators]]
        assert compact.split("|")[2].strip() == query["neighbors"]["tree"][0]


def test_conflict_rows_reproduce_all_choices_and_summary_counts():
    from collections import Counter
    from phylogeo.verification.publication import conflict_items
    from phylogeo.verification.statistics import OUT, read_json

    outcomes = read_json(OUT / "outcomes.json")
    conflict = outcomes["conflict"]
    rows = conflict_items(outcomes).splitlines()[2:]
    comparators = list(conflict["summary"])
    totals = {k: Counter() for k in comparators}
    labels = {1: "Tree", 0: "Tie", -1: "Other", None: "Missing"}
    for record, row in zip(conflict["rows"], rows, strict=True):
        cells = [s.strip() for s in row.strip("|").split("|")]
        assert cells[:4] == [str(record["id"]), record["anchor"], record["closer"], record["other"]]
        for k, cell in zip(comparators, cells[5:], strict=True):
            assert cell == labels[record["choices"][k]]
            totals[k][cell] += 1
    for k, summary in conflict["summary"].items():
        assert [totals[k][v] for v in labels.values()] == [summary[field] for field in ("win", "tie", "loss", "unscorable")]


def test_stage1b_report_keeps_descriptive_tables_and_corrected_decisions():
    from phylogeo.config import RESULTS_DIR
    from phylogeo.report import stage1b_tables
    from phylogeo.verification.publication import assemble, secondary_table
    from phylogeo.verification.statistics import MAIN, read_json

    g, d, _, decisions = assemble()
    text = stage1b_tables(MAIN)
    assert secondary_table(g, d, decisions) in text
    assert f"| No shared character trigram | {g['no_shared_trigram']['triplets']} |" in text
    archived = read_json(RESULTS_DIR / MAIN / "stage1b/results.json")
    for group, values in archived["exploratory"]["per_stratum_ci95"].items():
        assert f"| {group} | {values['n_nodes']} |" in text


def test_rank_profile_keeps_counts_and_all_recorded_comparators():
    from phylogeo.config import RESULTS_DIR
    from phylogeo.verification.publication import NAMES, rank_profile_table
    from phylogeo.verification.statistics import MAIN, read_json

    recorded = read_json(RESULTS_DIR / MAIN / "stage1b/results.json")
    header, _, *rows = rank_profile_table(recorded).splitlines()
    ranks = list(recorded["depth_counts"])
    assert all(f"{rank} (n={recorded['depth_counts'][rank]})" in header for rank in ranks)
    for (key, values), row in zip(recorded["depth_profile"].items(), rows, strict=True):
        cells = [cell.strip() for cell in row.strip("|").split("|")]
        assert cells == [NAMES[key], *[f"{values[rank]:.3f}" for rank in ranks]]


def test_scale_table_preserves_checkpoint_order_and_measurements():
    from phylogeo.config import RESULTS_DIR
    from phylogeo.verification.publication import scale_table
    from phylogeo.verification.statistics import OUT, read_json

    replay = read_json(OUT / "scale.json")
    archived = read_json(RESULTS_DIR / "stage5/summary.json")["runs"]
    by_run = {record["run"]: record for record in archived}
    rows = [line.strip("|").split(" | ") for line in scale_table().splitlines() if line.startswith("| ")
            and line.split("|")[1].strip() in replay]
    assert len(rows) == len(replay)
    steps = []
    for cells in rows:
        run, step, size, blocks, peak, depth, crossfit, layer, _, archived_rho = [s.strip() for s in cells]
        record = by_run[run]
        assert replay[run]["nominal_params"] == record["params"]
        assert size == f"{record['params'] / 1e9:.2f}B"
        assert int(blocks) == record["n_layers"] == len(replay[run]["by_layer"]) - 1
        assert peak == f"{max(replay[run]['by_layer']):.3f}"
        assert float(depth) == round(replay[run]["by_layer"].index(max(replay[run]["by_layer"])) / int(blocks), 2)
        assert crossfit == f"{replay[run]['crossfit']:.3f}" and int(layer) == replay[run]["layer"]
        assert archived_rho == f"{record['mantel_pathlen_modal']:.3f} ({record['modal_layer']})"
        if record["step"] is not None:
            steps.append(int(step))
    assert steps == sorted(r["step"] for r in archived if r["step"] is not None)


def test_manuscript_keeps_unmeasured_probe_dimensions_distinct():
    from phylogeo.config import RESULTS_DIR
    from phylogeo.verification.manuscript_tables import readout_and_probes
    from phylogeo.verification.statistics import MAIN, read_json

    fits = read_json(RESULTS_DIR / MAIN / "stage4/results.json")["probe"]
    grid = readout_and_probes().split("| Dimension | Angular | Euclidean | Poincaré |\n", 1)[1]
    rows = [row.strip("|").split(" | ") for row in grid.splitlines() if row.startswith("| ")]
    observed_dims = {int(key.split("_k")[1]) for key in fits if key.split("_k")[1].isdigit()}
    assert [int(r[0]) for r in rows] == sorted(observed_dims)
    for dimension, angular, euclid, poincare in rows:
        for metric, cell in zip(("angular", "euclid", "poincare"), (angular, euclid, poincare), strict=True):
            fit = fits.get(f"{metric}_k{int(dimension)}")
            assert cell.strip() == ("—" if fit is None else f"{fit['test_test_pearson']:.3f}")


def test_bibliography_urls_preserve_doi_parentheses():
    from phylogeo.config import REPO_ROOT
    from phylogeo.verification.sources import bibliography_urls

    bibliography = (REPO_ROOT / "reports/references.bib").read_text(encoding="utf-8")
    urls = bibliography_urls(bibliography)
    assert len(set(urls)) == len([line for line in bibliography.splitlines() if line.startswith("@")])
    assert "https://doi.org/10.1016/0025-5564(81)90043-2" in urls


def test_plain_words_follow_the_signs_of_both_paired_intervals():
    from phylogeo.verification.publication import plain_comparison

    assert plain_comparison([0.01, 0.2], [0.02, 0.1]) == "better at both block levels"
    assert plain_comparison([0.01, 0.2], [-0.01, 0.1]) == "better with family blocks; inconclusive with order blocks"
    assert plain_comparison([-0.01, 0.2], [-0.02, 0.1]) == "inconclusive at both block levels"
    assert plain_comparison([-0.2, -0.01], [-0.3, -0.02]) == "worse at both block levels"


def test_readme_control_table_adds_roles_and_plain_words_from_the_intervals():
    from phylogeo.verification.publication import NAMES, controls_table
    from phylogeo.verification.statistics import CONTROLS, MAIN

    row = lambda lo: {"ta": 0.4, "ci": [0.3, 0.5], "difference": 0.05, "difference_ci": [lo, 0.1]}
    g = {"family": {MAIN: row(0.0), CONTROLS[0]: row(0.01), "char3": row(0.02)},
         "order": {MAIN: row(0.0), CONTROLS[0]: row(-0.01), "char3": row(0.01)}}
    lines = controls_table(g, plain=True).splitlines()
    assert lines[0].startswith("| Representation | Role |") and lines[0].endswith("| In plain words |")
    assert lines[2].split(" | ")[1] == "method (trained)"
    assert lines[3].split(" | ")[1] == "control (untrained network)" and NAMES[CONTROLS[0]] in lines[3]
    assert lines[3].endswith("| better with family blocks; inconclusive with order blocks |")
    assert lines[4].split(" | ")[1] == "baseline (spelling)" and lines[4].endswith("| better at both block levels |")
    assert "Role" not in controls_table(g)  # the audit keeps its original table


def test_highlights_take_every_number_and_verdict_from_the_ledger():
    from phylogeo.verification.publication import assemble, highlights_md
    from phylogeo.verification.statistics import MAIN

    g, d, o, decisions = assemble()
    text = highlights_md()
    assert f"{g['models'][MAIN]['crossfit']:.3f}" in text and f"{g['family'][MAIN]['ta']:.3f}" in text
    ledger = {row[0]: row for row in decisions["hypotheses"]}
    for key in ("S1", "S2", "S3", "S4", "S5", "M1", "B1"):
        assert key in text and ledger[key][4] in text
    assert "✅" in text and "❌" in text and "◐" in text
    probe = o["exploratory"]["probe"]
    assert f"{probe['class_blob']['test_test_pearson'][0]:.3f}" in text


def test_readme_ablation_table_keeps_every_stage4_variant_and_the_matched_contrast():
    from phylogeo.config import RESULTS_DIR
    from phylogeo.verification.manuscript_tables import ablation_table
    from phylogeo.verification.statistics import MAIN, read_json

    variants = read_json(RESULTS_DIR / MAIN / "stage4/results.json")["variants"]
    text = ablation_table(plain=True)
    main = next(v for k, v in variants.items() if k.startswith("main"))["ta_within_modal"]
    for name, v in variants.items():
        if not name.startswith("scientific"):
            assert f"| {name} | {v['ta_within_modal']:.3f} |" in text
            assert f"{v['ta_within_modal'] - main:+.3f}" in text
    binomial = variants["scientific binomials (genus-split triplets)"]
    assert f"{binomial['head_disjoint_common_names_modal']:.3f}" in text
    assert f"{binomial['head_disjoint_binomial_modal']:.3f}" in text
    assert "| Readout or preprocessing | Fixed-layer TA |" in ablation_table()  # manuscript form unchanged


def test_run_matrix_lists_every_config_with_its_stated_purpose():
    from phylogeo.config import REPO_ROOT
    from phylogeo.report import run_matrix_md

    text = run_matrix_md()
    for path in sorted((REPO_ROOT / "configs").glob("*.yaml")):
        purpose = path.read_text(encoding="utf-8").splitlines()[0].lstrip("# ").strip()
        assert f"| `{path.stem}` |" in text and purpose in text


def test_readme_examples_show_inputs_ground_truth_and_every_query():
    from phylogeo.config import RESULTS_DIR
    from phylogeo.prompts import SCI_TEMPLATES, TEMPLATES
    from phylogeo.verification.publication import examples_md
    from phylogeo.verification.statistics import MAIN, read_json

    text = examples_md()
    assert all(t in text for t in TEMPLATES) and SCI_TEMPLATES[1] in text
    assert "Reference tree" in text and "<details>" in text
    for query in read_json(RESULTS_DIR / MAIN / "examples/neighbors.json")["queries"]:
        assert query["name"] in text and query["neighbors"]["tree"][0] in text
