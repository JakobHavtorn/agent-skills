#!/usr/bin/env python3
"""Tests for bin/skill-graph.

Runnable standalone (``python3 tests/test_skill_graph.py``) or via pytest.

Two layers:

1. Unit tests on a small synthetic fixture tree covering every edge tier,
   external discovery, self-mention exclusion, and longest-first alternation.
2. A golden test running the extractor over the real repository, pinning
   the exact edge set (and strongest tier per edge) so pattern changes that
   add or drop relations fail loudly.
"""

import sys
import tempfile
import types
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_GRAPH_PATH = REPO_ROOT / "bin" / "skill-graph"


def _load_skill_graph():
    """Load bin/skill-graph as a module (it has no .py extension)."""
    mod = types.ModuleType("skill_graph")
    mod.__file__ = str(SKILL_GRAPH_PATH)
    sys.modules["skill_graph"] = mod
    exec(compile(SKILL_GRAPH_PATH.read_text(), str(SKILL_GRAPH_PATH), "exec"), mod.__dict__)
    return mod


skill_graph = _load_skill_graph()

extract_edges = skill_graph.extract_edges
check = skill_graph.check
load_inventory = skill_graph.load_inventory
render = skill_graph.render


# ---------------------------------------------------------------------------
# Synthetic fixture tree
# ---------------------------------------------------------------------------


def _write_skill(
    root: Path, name: str, body: str, vendored_from: str | None = None, depends_on: list[str] | None = None
) -> Path:
    """Write one SKILL.md into a synthetic repo tree; return its path."""
    skill_dir = root / "plugins" / "demo" / "skills" / name
    skill_dir.mkdir(parents=True, exist_ok=True)
    fm = f"---\nname: {name}\ndescription: fixture\n"
    if depends_on:
        fm += f"depends-on: [{', '.join(depends_on)}]\n"
    if vendored_from:
        fm += f"metadata:\n  vendored-from: {vendored_from}\n"
    path = skill_dir / "SKILL.md"
    path.write_text(fm + "---\n\n" + body, encoding="utf-8")
    return path


def _fixture_repo(root: Path) -> list:
    """Build a synthetic repo covering every tier plus one external target.

    - alpha:   invoke, twice in one window ("beta" and "gamma")
    - beta:    reference ("the `gamma` skill"); "properties" must not hit pr
    - gamma:   route to an external (helper-tool); self-route is excluded
    - delta:   mention via verb (use alpha, use open-pr); "type `epsilon`"
               is a label, not a reference
    - epsilon: mention via article-noun backtick phrase
    - pr/open-pr: longest-first alternation (use open-pr must not hit pr)
    """
    _write_skill(root, "alpha", 'Call the Skill tool twice, for "beta" and "gamma".\n')
    _write_skill(root, "beta", "Query mechanics live in the `gamma` skill; check the properties file first.\n")
    _write_skill(
        root,
        "gamma",
        "This is gamma's own lane. If stuck, route to gamma for a retry.\n"
        "If cost is the concern, route to helper-tool.\n",
    )
    _write_skill(root, "delta", "For setup use alpha, then use open-pr. Datasource type `epsilon` is a label.\n")
    _write_skill(root, "epsilon", "Write the spec; the argument `beta` takes is the plan path.\n")
    _write_skill(root, "pr", "Draft the pull request body.\n")
    _write_skill(
        root,
        "open-pr",
        "Open the pull request.\n",
        vendored_from="https://github.com/example/upstream/tree/abc123/skills/open-pr",
    )
    return load_inventory(root)


def test_extract_edges_on_fixture(tmp_path=None):
    """Each tier, external discovery, self-exclusion, and alternation order."""
    root = Path(tmp_path) if tmp_path else Path(tempfile.mkdtemp())
    skills = _fixture_repo(root)
    texts = {s.name: s.path.read_text(encoding="utf-8") for s in skills}
    edges, externals = extract_edges(skills, texts)

    assert edges == {
        ("alpha", "beta"): "invoke",  # quoted name within 30 chars of "Skill tool"
        ("alpha", "gamma"): "invoke",  # second quoted name in the same window
        ("beta", "gamma"): "reference",  # "the `gamma` skill"
        ("delta", "alpha"): "mention",  # "use alpha"
        ("delta", "open-pr"): "mention",  # "use open-pr" — longest name wins
        ("epsilon", "beta"): "mention",  # "the argument `beta` takes"
        ("gamma", "helper-tool"): "route",  # "route to helper-tool" — external
    }
    assert externals == {"helper-tool"}
    assert ("beta", "pr") not in edges  # "properties" is not the pr skill
    assert ("gamma", "gamma") not in edges  # self-mentions are excluded
    assert ("delta", "epsilon") not in edges  # "type `epsilon`" is a label


def test_render_on_fixture(tmp_path=None):
    """Rendered output groups nodes per plugin and styles externals."""
    root = Path(tmp_path) if tmp_path else Path(tempfile.mkdtemp())
    skills = _fixture_repo(root)
    texts = {s.name: s.path.read_text(encoding="utf-8") for s in skills}
    edges, externals = extract_edges(skills, texts)
    diagram = render(skills, edges, externals)

    assert diagram.startswith("%%{init: {'flowchart': {'curve': 'step'}}}%%\nflowchart LR\n")
    assert 'subgraph demo["demo (vendored from github.com/example/upstream)"]' in diagram
    assert "  alpha --> beta" in diagram  # invoke: solid
    assert "  delta -.-> alpha" in diagram  # mention: dotted
    assert "  gamma -.-> helper-tool" in diagram  # edges to externals are dotted
    assert "  helper-tool" in diagram  # external node is declared
    assert "classDef external" in diagram
    assert "class helper-tool external" in diagram


def test_declared_edges_and_check(tmp_path=None):
    """Frontmatter depends-on declares edges; check() validates native skills."""
    root = Path(tmp_path) if tmp_path else Path(tempfile.mkdtemp())
    _write_skill(root, "alpha", "Baseline skill.\n")
    _write_skill(root, "zeta", "No prose references at all.\n", depends_on=["alpha", "made-up-tool"])
    _write_skill(root, "eta", 'Call the Skill tool with "alpha".\n', depends_on=["alpha"])
    _write_skill(root, "theta", "Mechanics live in the `alpha` skill.\n")  # undeclared prose edge
    _write_skill(root, "iota", "Nothing here.\n", depends_on=["NotASkill"])  # not skill-shaped
    _write_skill(
        root,
        "vendor",
        "If stuck, route to alpha.\n",
        vendored_from="https://github.com/example/upstream/tree/abc123/skills/vendor",
    )
    skills = load_inventory(root)
    texts = {s.name: s.path.read_text(encoding="utf-8") for s in skills}

    edges, externals = extract_edges(skills, texts)
    assert edges[("zeta", "alpha")] == "declare"  # declared, no prose backing
    assert edges[("zeta", "made-up-tool")] == "declare"  # declared external
    assert edges[("eta", "alpha")] == "invoke"  # prose tier beats declare
    assert edges[("theta", "alpha")] == "reference"  # prose edge without declaration
    assert edges[("vendor", "alpha")] == "route"  # vendored prose still extracts
    assert ("iota", "NotASkill") not in edges  # not skill-shaped, not rendered
    assert "made-up-tool" in externals

    problems, infos = check(skills, texts)
    assert problems == [
        "iota: depends-on declares 'NotASkill', which is not skill-shaped",
        "theta: prose references 'alpha' but depends-on does not declare it",
    ]
    assert infos == [
        "zeta: depends-on declares 'alpha' with no prose backing (intent)",
        "zeta: depends-on declares 'made-up-tool' with no prose backing (intent)",
    ]
    # vendored 'vendor' prose edge is not checked (no depends-on by policy)


# ---------------------------------------------------------------------------
# Golden test — the real repository
# ---------------------------------------------------------------------------

# The exact edge set skill-graph must produce for this repository. External
# targets (adaptive-metrics, dpm-finder) are not vendored here; they are
# referenced by the prometheus skills and render as dashed external nodes.
GOLDEN_EDGES = {
    ("grill-me", "grilling"): "invoke",
    ("grill-with-docs", "domain-modeling"): "invoke",
    ("grill-with-docs", "grilling"): "invoke",
    ("implement", "code-review"): "invoke",
    ("implement", "tdd"): "invoke",
    ("improve-codebase-architecture", "codebase-design"): "invoke",
    ("improve-codebase-architecture", "domain-modeling"): "invoke",
    ("improve-codebase-architecture", "grilling"): "invoke",
    ("incident-trace", "synapse"): "invoke",
    ("tdd", "codebase-design"): "invoke",
    ("find-skills", "skill-creator"): "reference",
    ("prioritize-tasks", "linear-ticket"): "reference",
    ("tdd", "code-review"): "reference",
    ("to-tickets", "linear-ticket"): "reference",
    ("prometheus-cardinality-troubleshooter", "prometheus-label-strategy"): "route",
    ("prometheus-label-strategy", "prometheus-cardinality-troubleshooter"): "route",
    ("performance-rca", "profilecli-insights"): "mention",
    ("performance-rca", "pyroscope"): "mention",
    ("to-spec", "to-tickets"): "mention",
    ("prometheus-label-strategy", "adaptive-metrics"): "reference",
    ("prometheus-cardinality-troubleshooter", "adaptive-metrics"): "route",
    ("prometheus-cardinality-troubleshooter", "dpm-finder"): "route",
}
GOLDEN_EXTERNALS = {"adaptive-metrics", "dpm-finder"}


def test_golden_edge_set():
    """The real repo yields exactly the pinned edge set — no more, no fewer."""
    skills = load_inventory(REPO_ROOT)
    texts = {s.name: s.path.read_text(encoding="utf-8") for s in skills}
    edges, externals = extract_edges(skills, texts)

    missing = sorted(set(GOLDEN_EDGES) - set(edges))
    extra = sorted(set(edges) - set(GOLDEN_EDGES))
    assert not missing, f"missing edges: {missing}"
    assert not extra, f"extra edges: {extra}"
    assert externals == GOLDEN_EXTERNALS, f"unexpected externals: {sorted(externals)}"

    tier_diff = {
        pair: (GOLDEN_EDGES[pair], edges[pair])
        for pair in set(GOLDEN_EDGES) & set(edges)
        if GOLDEN_EDGES[pair] != edges[pair]
    }
    assert not tier_diff, f"tier mismatches: {tier_diff}"
    assert edges == GOLDEN_EDGES


def test_golden_render_smoke():
    """The rendered diagram keeps its header, plugin titles, and external styling."""
    skills = load_inventory(REPO_ROOT)
    texts = {s.name: s.path.read_text(encoding="utf-8") for s in skills}
    edges, externals = extract_edges(skills, texts)
    diagram = render(skills, edges, externals)

    assert diagram.startswith("%%{init: {'flowchart': {'curve': 'step'}}}%%\nflowchart LR\n")
    assert 'subgraph pm["pm (native)"]' in diagram
    assert 'subgraph pocock["pocock (vendored from github.com/mattpocock/skills)"]' in diagram
    assert "  prometheus-label-strategy -.-> adaptive-metrics" in diagram
    assert "  prometheus-cardinality-troubleshooter --> prometheus-label-strategy" in diagram
    assert "class adaptive-metrics,dpm-finder external" in diagram


def test_golden_check_clean():
    """Every native prose edge is declared in depends-on; no intent-only entries."""
    skills = load_inventory(REPO_ROOT)
    texts = {s.name: s.path.read_text(encoding="utf-8") for s in skills}
    problems, infos = check(skills, texts)
    assert problems == [], f"undeclared prose edges: {problems}"
    assert infos == [], f"unexpected intent-only declarations: {infos}"


# ---------------------------------------------------------------------------
# Runner — allow ``python3 tests/test_skill_graph.py``
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    _failed = 0
    for _name, _func in sorted(globals().items()):
        if _name.startswith("test_") and callable(_func):
            try:
                _func()
                print(f"  PASS {_name}")
            except AssertionError as e:
                print(f"  FAIL {_name}: {e}")
                _failed += 1
            except Exception as e:  # noqa: BLE001
                print(f"  ERROR {_name}: {e}")
                _failed += 1
    if _failed:
        print(f"\n{_failed} test(s) failed")
        sys.exit(1)
    print("\nAll tests passed")
