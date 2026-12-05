"""Index claim-bearing files and their evidence without using previous audits as evidence."""

import json
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlsplit

from phylogeo.config import REPO_ROOT
from .statistics import save

TREE = "https://github.com/OpenTreeOfLife/germinator/wiki/Synthetic-tree-API-v3"
REP = "https://huggingface.co/datasets/BurnyCoder/phylogenetic-geometry-activations"
PERM = "https://doi.org/10.1007/s11749-017-0571-1"
TRIP = "https://doi.org/10.1186/s13015-020-00175-0"
PROBE = "https://aclanthology.org/D19-1275/"
CAUSE = "https://arxiv.org/abs/2106.02997"
ECO = "https://esapubs.org/archive/ecol/E095/178/"
TIME = "https://doi.org/10.1093/molbev/msac174"
PYTHIA = "https://arxiv.org/abs/2304.01373"
GEO = "https://www.goodfire.com/research/phylogeny-manifold"
AUDIT = "reports/reviews/2026-11-26-scientific-audit.md"
ROOT = "results/scientific-verification/"


def bibliography_urls(text):
    """A BibTeX URL field can contain literal parentheses, as in older DOI suffixes."""
    return re.findall(r"^\s*url\s*=\s*\{(https?://[^\s{}]+)\}", text, flags=re.MULTILINE | re.IGNORECASE)


def sources_for(path):
    p = Path(path)
    if p.suffix == ".bib":
        return "Manuscript bibliography", ["reports/literature-review.md", "reports/paper.typ"], bibliography_urls(
            (REPO_ROOT / path).read_text(encoding="utf-8"))
    if path.startswith("reports/reviews/") and "2026-11-26" not in path:
        return "Historical document, superseded conclusions", [AUDIT], []
    if "/audit/" in path or p.stem in ("audit", "test_audit"):
        return "Previous audit, excluded from evidentiary inputs", [AUDIT], []
    if p.stem == "overview":
        # viz/overview.py redraws the primary comparison, the ledger verdicts and one archived example output.
        return "Generated one-image study summary", [ROOT + "geometry.json", ROOT + "decisions.json",
                                                     ROOT + "outcomes.json", "results/qwen35_2b/examples/neighbors.json"], [TRIP, REP]
    if p.stem == "poster":
        # viz/poster.py reads the replayed statistics, the archived examples and ablations, and the frozen data.
        return "Generated conference poster", [ROOT + "geometry.json", ROOT + "decisions.json",
                                                "results/qwen35_2b/examples/neighbors.json",
                                                "results/qwen35_2b/stage4/results.json", "data/FREEZE.json",
                                                "reports/references.bib"], [TRIP, REP, "https://neurips.cc/Conferences/2026/PosterInstructions"]
    if p.name == "ablation_neighbors.json":
        return "Post-hoc output examples under the stage-4 readouts", ["src/phylogeo/examples.py",
                                                                       "results/qwen35_2b/stage1b/results.json"], [TREE, REP]
    if path.startswith("site/assets/"):
        stage = p.parent.name
        prefix = "results/stage5/" if stage == "stage5" else f"results/qwen35_2b/{stage}/"
        return "Historical graphic mirrored on the site", [prefix + p.name], [REP]
    if "preregistration" in path or path.endswith(("plan.md", "planned-runs.md", "analysis-protocol.md")):
        return "Dated plan or protocol, with subsequent deviations", ["reports/preregistration.md", AUDIT], ["https://doi.org/10.1073/pnas.1708274114"]
    if path.startswith("data/"):
        return "Frozen species, stimulus or topology input", ["data/FREEZE.json", ROOT + "geometry.json"], [TREE, ECO] if "eco" in path else [TREE]
    if path.startswith("configs/"):
        return "Experiment settings", [path, "docs/pipeline.md"], [REP, PYTHIA]
    if ("stage5" in path or "scale" in p.stem or "dynamics" in path or "more-models" in path):
        return "Archived checkpoint observation or its display", [ROOT + "scale.json", "results/stage5/summary.json"], [PYTHIA, REP]
    if "conflict" in path or "stage3" in path or "causal" in path or "behavior" in path:
        return "Conflict and intervention observations or code", [ROOT + "outcomes.json", "results/qwen35_2b/stage3/results.json"], [TRIP, CAUSE]
    if any(w in path for w in ("habitat", "/eco", "heldout", "foraging")):
        return "Held-out trait measurement or its display", [ROOT + "outcomes.json", "data/heldout_eco.csv"], [ECO, "https://doi.org/10.1086/284325"]
    if any(w in path for w in ("stage2", "probe", "treeness", "stage4", "stage6", "power", "sensitivity")):
        return "Archived exploratory measurement, simulation or implementation", [ROOT + "outcomes.json", "results/RESULTS.md"], [PROBE, GEO]
    if "dating" in path or "timetree" in path:
        return "Age and topology analysis", [ROOT + "dating.json", "src/phylogeo/data/tree.py"], [TREE, TIME]
    if any(w in path for w in ("stage1", "triplet", "geometry", "mantel", "/viz", "/figures", "pca", "heatmap")):
        return "Tree geometry, exploratory display or statistical implementation", [ROOT + "geometry.json", "results/qwen35_2b/stage1a/checks.json"], [TRIP, PERM, REP]
    if path.startswith("results/") or path.startswith("reports/") or path in ("README.md", "site/index.html"):
        return "Research report, frozen statistic or publication mirror", [AUDIT, ROOT + "decisions.json"], [TREE, PERM, REP]
    if path.startswith(("src/", "tests/", "docs/")):
        return "Implementation, regression check or operating instructions", ["docs/pipeline.md", "uv.lock", AUDIT], [REP]
    return "Project metadata, dependency lock or deployment configuration", [path], []


def write_index():
    listed = subprocess.check_output(["git", "ls-files", "-co", "--exclude-standard", "-z"], cwd=REPO_ROOT)
    paths = {v.decode("utf-8") for v in listed.split(b"\0") if v} | {ROOT + "file-sources.json"}
    entries = {}
    for path in sorted(paths):
        if not (REPO_ROOT / path).is_file() and path != ROOT + "file-sources.json":
            continue
        kind, local, web = sources_for(path)
        entries[path] = {"role": kind, "local": local, "web": web}
    save("file-sources", entries)


def original_observations():
    """Verify that the records interpreted as historical still match the original public revision."""
    rev = "cc36b9134981497d6006359183261381c25177ac"
    patterns = ["data/*.csv", "data/*.nwk", "data/FREEZE.json", "results/power/*.json",
                "results/*/stage5/scale.json", "results/qwen35_2b/stage*/results.json",
                "results/qwen35_2b/stage1a/checks.json", "results/qwen35_2b/eco/results.json",
                "results/qwen35_2b/conflict/conflict.json", "results/stage5/summary.json"]
    # Git blob IDs hash the stored content. hash-object uses each tracked path's
    # newline rules so equivalent Windows and Linux checkouts resolve to the same ID.
    command = ["git", "ls-files", "-z", "--", *patterns]
    paths = sorted(p.decode() for p in subprocess.check_output(command, cwd=REPO_ROOT).split(b"\0") if p)
    dest = REPO_ROOT / "results/scientific-verification/original-observations.json"
    verified = {}
    if dest.exists():
        manifest = json.loads(dest.read_text(encoding="utf-8"))
        expected = manifest["git_blobs"]
    else:
        expected = {p: subprocess.check_output(["git", "rev-parse", f"{rev}:{p}"], cwd=REPO_ROOT, text=True).strip()
                    for p in paths}
    blobs = subprocess.run(["git", "hash-object", "--stdin-paths"], cwd=REPO_ROOT,
                           input="\n".join(paths) + "\n", text=True, capture_output=True, check=True).stdout.splitlines()
    for path, blob in zip(paths, blobs, strict=True):
        if blob != expected.get(path):
            raise ValueError(f"{path} differs from the original audit input at {rev}")
        verified[path] = blob
    if set(paths) != set(expected):
        raise ValueError("An original audit input is missing from this checkout")
    save("original-observations", {"revision": rev, "git_blobs": verified})


def check_web_sources():
    """Check project Markdown and manuscript references, using DOI metadata when available."""
    import requests
    from .publication import BASE

    documents = subprocess.check_output(["git", "ls-files", "-co", "--exclude-standard", "-z", "--", "*.md", "*.bib"],
                                        cwd=REPO_ROOT).decode().split("\0")
    urls = {}
    for path in sorted(set(filter(None, documents))):
        body = (REPO_ROOT / path).read_text(encoding="utf-8-sig")
        links = bibliography_urls(body) if path.endswith(".bib") else re.findall(r'https?://[^\s)>\]"#]+', body)
        for link in links:
            link = link.rstrip(".,;`")
            host = urlsplit(link).hostname
            if not host or host in {"127.0.0.1", "localhost"} or link.startswith(BASE):
                continue
            urls.setdefault(link, set()).add(path)

    def check(url):
        host = urlsplit(url).hostname
        target = url
        if host == "doi.org":
            target = "https://api.crossref.org/works/" + urlsplit(url).path.lstrip("/")
        if host == "pmc.ncbi.nlm.nih.gov":
            pmcid = urlsplit(url).path.rstrip("/").split("/")[-1]
            target = f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={pmcid}&format=json"
        try:
            with requests.get(target, stream=True, timeout=(6, 12),
                              headers={"User-Agent": "PhyloGeo reference verification/1.0"}) as response:
                record = {"http_status": response.status_code, "checked_at": response.url, "documents": sorted(urls[url])}
                if host == "doi.org" and response.ok:
                    record["registry_title"] = response.json()["message"].get("title", [])
                elif host == "doi.org" and response.status_code == 429:
                    alternate = requests.get(url, headers={"Accept": "application/vnd.citationstyles.csl+json"}, timeout=12)
                    if alternate.ok and "json" in alternate.headers.get("content-type", ""):
                        record.update(http_status=alternate.status_code, checked_at=alternate.url,
                                      registry_title=alternate.json().get("title"), initial_http_status=response.status_code)
                elif host == "pmc.ncbi.nlm.nih.gov" and response.ok:
                    matches = [r for r in response.json()["resultList"]["result"] if r.get("pmcid") == pmcid]
                    record["registry_title"] = [r["title"] for r in matches]
                return record
        except requests.RequestException as error:
            return {"request_error": type(error).__name__, "documents": sorted(urls[url])}

    with ThreadPoolExecutor(max_workers=6) as pool:
        ordered = sorted(urls)
        results = dict(zip(ordered, pool.map(check, ordered), strict=True))
    # These PMIDs are the PubMed records cross-linked by the two full-text articles.
    pmids = {"PMC4010955": "24530839", "PMC6405018": "30930620"}
    for url, result in results.items():
        if 200 <= result.get("http_status", 0) < 400:
            continue
        parts = urlsplit(url)
        if parts.hostname == "doi.org":
            alternative = "https://api.openalex.org/works/" + url
        elif parts.hostname == "pmc.ncbi.nlm.nih.gov" and parts.path.rstrip("/").split("/")[-1] in pmids:
            pmid = pmids[parts.path.rstrip("/").split("/")[-1]]
            alternative = f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
        else:
            continue
        try:
            response = requests.get(alternative, timeout=(6, 12))
            if response.ok:
                record = {"initial_check": result, "documents": result["documents"],
                          "http_status": response.status_code, "checked_at": response.url}
                if parts.hostname == "doi.org":
                    record["registry_title"] = response.json().get("display_name")
                results[url] = record
        except requests.RequestException:
            continue
    save("web-sources", results)


if __name__ == "__main__":
    check_web_sources()
