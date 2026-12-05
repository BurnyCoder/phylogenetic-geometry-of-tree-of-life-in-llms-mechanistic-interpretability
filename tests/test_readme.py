"""README guards: generated blocks, animations, diagrams and linked anchors must survive any restructure.

Global context: most of the README is regenerated from ``results/`` (``report.write_results_md`` and
``site.build_site`` fill the marked blocks). These checks fail if a hand edit drops a block marker, one of the
animated GIFs, the overview, poster or architecture figure, or an anchor that other documents link to.
"""

import re

from phylogeo.config import REPO_ROOT

README = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
# Every block a generator fills; inject_block silently skips a block whose markers are missing.
BLOCKS = ("HIGHLIGHTS", "BIRDS3D", "WITHIN3D", "FIGURES", "KEY-RESULTS", "CONTROL-COMPARISONS", "ABLATIONS",
          "EXAMPLES", "RUN-MATRIX")


def test_every_generated_block_has_one_start_and_one_end_marker_in_order():
    for tag in BLOCKS:
        start, end = f"<!-- {tag}:START -->", f"<!-- {tag}:END -->"
        assert README.count(start) == 1 and README.count(end) == 1, tag
        assert README.index(start) < README.index(end), tag


def test_animations_and_diagrams_stay_in_the_readme():
    for path in ("reports/figures/viz/within3d_layers.gif", "reports/figures/viz/within3d.gif",
                 "reports/figures/viz/pca3d.gif", "reports/figures/overview.png", "reports/figures/poster.png",
                 "reports/figures/poster.pdf", "reports/figures/architecture.png"):
        assert path in README, path
        assert (REPO_ROOT / path).is_file(), path
    assert "```mermaid" in README  # graph-based architecture view


def test_anchors_linked_from_other_documents_exist():
    for anchor in ("highlights", "what-is-new", "comparing-the-model-with-baselines-and-controls-in-plain-words"):
        assert f'<a id="{anchor}"></a>' in README, anchor
    assert re.search(r"^## Live training dashboard$", README, re.M)  # linked from the state-of-the-art review
