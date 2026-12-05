"""Output examples: one fixed query rule for the archived neighbours and the post-hoc ablation neighbours."""

import json

import numpy as np

from phylogeo.config import RESULTS_DIR


def test_query_rule_picks_the_most_linked_species_of_each_stratum_in_sorted_order():
    from phylogeo.examples import query_indices

    strata = np.array(["birds", "amphibians", "birds", "amphibians"])
    assert query_indices(strata, np.array([1.0, 5.0, 3.0, 2.0])) == [1, 2]


def test_neighbor_records_list_the_k_nearest_other_species_for_each_representation():
    from phylogeo.examples import neighbor_records

    D = np.array([[0, 1, 2, 3], [1, 0, 5, 4], [2, 5, 0, 1], [3, 4, 1, 0]], float)
    names, strata = ["a", "b", "c", "d"], np.array(["x", "x", "y", "y"])
    got = neighbor_records({"rep": D}, names, strata, [0, 2], k=2)
    assert got == [{"name": "a", "stratum": "x", "neighbors": {"rep": ["b", "c"]}},
                   {"name": "c", "stratum": "y", "neighbors": {"rep": ["d", "a"]}}]


def test_ablation_examples_use_the_same_queries_as_the_archived_examples():
    archived = json.loads((RESULTS_DIR / "qwen35_2b/examples/neighbors.json").read_text(encoding="utf-8"))
    ablation = json.loads((RESULTS_DIR / "qwen35_2b/examples/ablation_neighbors.json").read_text(encoding="utf-8"))
    assert [q["name"] for q in ablation["queries"]] == [q["name"] for q in archived["queries"]]
    assert ablation["layer"] == archived["layer"] and ablation["post_hoc"] is True
    assert {"main (last token, per-template centering)", "scientific binomials"} <= set(ablation["representations"])
    main = ablation["representations"][0]
    for a, q in zip(ablation["queries"], archived["queries"], strict=True):
        assert a["neighbors"][main] == q["neighbors"]["qwen35_2b"]  # same readout, same layer -> same neighbours
