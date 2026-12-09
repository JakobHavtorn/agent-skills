#!/usr/bin/env python3
"""Tests for bin/skill-graph.

Runnable standalone (``python3 tests/test_skill_graph.py``) or via pytest.

Three layers:

1. Unit tests on a synthetic fixture tree: prose extraction (the --check
   validator's engine) covering every tier, external discovery,
   self-mention exclusion, and longest-first alternation.
2. Metadata tests: rendering from declared plugin.json dependencies only,
   and the check() rules that keep the manifest honest against prose.
3. Golden tests over the real repository, pinning the exact edge set so
   metadata or pattern changes that add or drop relations fail loudly.
"""

import json
import sys
import tempfile
import types
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_GRAPH_PATH = REPO_ROOT / "bin" / "skill-graph"

UPSTREAM = "https://github.com/example/upstream/tree/abc123/skills"


def _load_skill_graph():
    """Load bin/skill-graph as a module (it has no .py extension)."""
    mod = types.ModuleType("skill_graph")
    mod.__file__ = str(SKILL_GRAPH_PATH)
    sys.modules["skill_graph"] = mod
    exec(compile(SKILL_GRAPH_PATH.read_text(), str(SKILL_GRAPH_PATH), "exec"), mod.__dict__)
    return mod


skill_graph = _load_skill_graph()

extract_edges = skill_graph.extract_edges
extract_prose_edges = skill_graph.extract_prose_edges
check = skill_graph.check
load_inventory = skill_graph.load_inventory
load_manifests = skill_graph.load_manifests
render = skill_graph.render
build_markdown = skill_graph.build_markdown


# ---------------------------------------------------------------------------
# Synthetic fixture tree
# ---------------------------------------------------------------------------


def _write_skill(root: Path, name: str, body: str, vendored_from: str | None = None) -> Path:
    """Write one SKILL.md into a synthetic repo tree; return its path."""
    skill_dir = root / "plugins" / "demo" / "skills" / name
    skill_dir.mkdir(parents=True, exist_ok=True)
    fm = f"---\nname: {name}\ndescription: fixture\n"
    if vendored_from:
        fm += f"metadata:\n  vendored-from: {vendored_from}\n"
    path = skill_dir / "SKILL.md"
    path.write_text(fm + "---\n\n" + body, encoding="utf-8")
    return path


def _write_manifest(root: Path, dependencies: dict, plugin: str = "demo") -> None:
    """Write a plugin.json with a dependencies map into the fixture tree."""
    manifest = root / "plugins" / plugin / "plugin.json"
    manifest.parent.mkdir(parents=True, exist_ok=True)
    manifest.write_text(json.dumps({"name": plugin, "dependencies": dependencies}, indent=2) + "\n", encoding="utf-8")


def _texts(skills: list) -> dict[str, str]:
    return {s.name: s.path.read_text(encoding="utf-8") for s in skills}


def _fixture_repo(root: Path) -> list:
    """Build a synthetic repo covering every prose tier plus one external target.

    - alpha:   invoke, twice in one window ("beta" and "gamma")
    - beta:    reference ("the `gamma` skill"); "properties" must not hit pr
    - gamma:   route to an external (helper-tool); self-route is excluded
    - delta:   mention via verb (use alpha, use open-pr); "type `epsilon`"
               is a label, not a reference
    - epsilon: mention via article-noun backtick phrase
    - pr/open-pr: longest-first alternation (use open-pr must not hit pr)
    - iota:    handoff-table rows — "engage `beta` skill" and "→ `epsilon`"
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
        "iota",
        'Route by question: "how" → engage `beta` skill; "what" → `epsilon`.\n',
    )
    _write_skill(root, "open-pr", "Open the pull request.\n", vendored_from=f"{UPSTREAM}/open-pr")
    return load_inventory(root)


def test_extract_prose_edges_on_fixture(tmp_path=None):
    """Each prose tier, external discovery, self-exclusion, alternation order."""
    root = Path(tmp_path) if tmp_path else Path(tempfile.mkdtemp())
    skills = _fixture_repo(root)
    edges, externals = extract_prose_edges(skills, _texts(skills))

    assert edges == {
        ("alpha", "beta"): "invoke",  # quoted name within 30 chars of "Skill tool"
        ("alpha", "gamma"): "invoke",  # second quoted name in the same window
        ("beta", "gamma"): "reference",  # "the `gamma` skill"
        ("delta", "alpha"): "mention",  # "use alpha"
        ("delta", "open-pr"): "mention",  # "use open-pr" — longest name wins
        ("epsilon", "beta"): "mention",  # "the argument `beta` takes"
        ("gamma", "helper-tool"): "route",  # "route to helper-tool" — external
        ("iota", "beta"): "reference",  # "engage `beta` skill" — handoff table
        ("iota", "epsilon"): "reference",  # "→ `epsilon`" — handoff table
    }
    assert externals == {"helper-tool"}
    assert ("beta", "pr") not in edges  # "properties" is not the pr skill
    assert ("gamma", "gamma") not in edges  # self-mentions are excluded
    assert ("delta", "epsilon") not in edges  # "type `epsilon`" is a label


def test_render_from_declared_metadata(tmp_path=None):
    """Rendering reads declared plugin.json dependencies only — never prose."""
    root = Path(tmp_path) if tmp_path else Path(tempfile.mkdtemp())
    _write_skill(root, "alpha", "Baseline skill.\n")
    _write_skill(root, "zeta", "No prose at all.\n")
    _write_skill(root, "vendor", "No prose either.\n", vendored_from=f"{UPSTREAM}/vendor")
    _write_manifest(root, {"vendor": ["alpha"], "zeta": ["alpha", "made-up-tool"]})
    skills = load_inventory(root)

    edges, externals = extract_edges(skills)
    diagram = render(skills, edges, externals)

    assert edges == {("vendor", "alpha"), ("zeta", "alpha"), ("zeta", "made-up-tool")}
    assert externals == {"made-up-tool"}
    assert diagram.startswith("%%{init: {'flowchart': {'curve': 'step'}}}%%\nflowchart LR\n")
    assert 'subgraph demo["demo (vendored from github.com/example/upstream)"]' in diagram
    assert "  zeta --> alpha" in diagram  # declared internal: solid
    assert "  vendor --> alpha" in diagram  # declared on a vendored skill: solid
    assert "  zeta -.-> made-up-tool" in diagram  # external: dotted
    assert "  made-up-tool" in diagram
    assert "class made-up-tool external" in diagram


def test_check_validates_manifest_against_prose(tmp_path=None):
    """check() catches prose drift and manifest typos for native and vendored alike."""
    root = Path(tmp_path) if tmp_path else Path(tempfile.mkdtemp())
    _write_skill(root, "alpha", "Baseline skill.\n")
    _write_skill(root, "eta", 'Call the Skill tool with "alpha".\n')  # declared + prose: clean
    _write_skill(root, "theta", "Mechanics live in the `alpha` skill.\n")  # prose, undeclared
    _write_skill(root, "iota", "Nothing here.\n")  # declares NotASkill: not skill-shaped
    _write_skill(root, "zeta", "No prose.\n")  # intent-only declaration
    _write_skill(root, "vendor", "If stuck, route to alpha.\n", vendored_from=f"{UPSTREAM}/vendor")
    _write_skill(root, "drift", "If stuck, route to alpha.\n", vendored_from=f"{UPSTREAM}/drift")
    _write_manifest(
        root,
        {
            "drift": [],
            "eta": ["alpha"],
            "ghost": ["alpha"],
            "iota": ["NotASkill"],
            "vendor": ["alpha"],
            "zeta": ["alpha"],
        },
    )
    skills = load_inventory(root)

    edges, externals = extract_edges(skills)
    assert edges == {("eta", "alpha"), ("vendor", "alpha"), ("zeta", "alpha")}
    assert externals == set()
    assert ("theta", "alpha") not in edges  # prose-only relations never render
    assert ("drift", "alpha") not in edges  # undeclared vendored prose never renders

    problems, infos = check(skills, _texts(skills), load_manifests(root))
    assert problems == [
        "demo/plugin.json: dependencies key 'ghost' names no skill in plugin 'demo'",
        "drift: prose references 'alpha' but plugin.json dependencies does not declare it",
        "iota: declares 'NotASkill', which is not skill-shaped",
        "theta: prose references 'alpha' but plugin.json dependencies does not declare it",
    ]
    assert infos == [
        "zeta: declares 'alpha' with no prose backing (intent)",
    ]


# ---------------------------------------------------------------------------
# Golden test — the real repository
# ---------------------------------------------------------------------------

# The exact edge set skill-graph must produce for this repository, from
# declared metadata only: each plugin's plugin.json dependencies map.
# External targets (adaptive-metrics, dpm-finder) are not vendored here;
# they are declared by the prometheus skills and render as dashed
# external nodes.
GOLDEN_EDGES = {
    ("find-skills", "skill-creator"),
    ("grill-me", "grilling"),
    ("grill-with-docs", "domain-modeling"),
    ("grill-with-docs", "grilling"),
    ("implement", "code-review"),
    ("implement", "tdd"),
    ("improve-codebase-architecture", "codebase-design"),
    ("improve-codebase-architecture", "domain-modeling"),
    ("improve-codebase-architecture", "grilling"),
    ("incident-trace", "synapse-mcp"),
    ("obsidian-notes", "obsidian-markdown"),
    ("performance-rca", "profilecli-insights"),
    ("performance-rca", "pyroscope"),
    ("prioritize-tasks", "linear-ticket"),
    ("prioritize-tasks", "obsidian-notes"),
    ("prometheus-cardinality-troubleshooter", "adaptive-metrics"),
    ("prometheus-cardinality-troubleshooter", "alloy"),
    ("prometheus-cardinality-troubleshooter", "dpm-finder"),
    ("prometheus-cardinality-troubleshooter", "loki-label-analyzer"),
    ("prometheus-cardinality-troubleshooter", "prometheus-label-strategy"),
    ("prometheus-cardinality-troubleshooter", "promql"),
    ("prometheus-label-strategy", "adaptive-metrics"),
    ("prometheus-label-strategy", "alloy"),
    ("prometheus-label-strategy", "dpm-finder"),
    ("prometheus-label-strategy", "prometheus-cardinality-troubleshooter"),
    ("prometheus-label-strategy", "promql"),
    ("standup-summary", "obsidian-notes"),
    ("tdd", "code-review"),
    ("tdd", "codebase-design"),
}
GOLDEN_EXTERNALS = {"adaptive-metrics", "dpm-finder"}


def test_golden_edge_set():
    """The real repo yields exactly the pinned edge set — no more, no fewer."""
    skills = load_inventory(REPO_ROOT)
    edges, externals = extract_edges(skills)

    missing = sorted(GOLDEN_EDGES - edges)
    extra = sorted(edges - GOLDEN_EDGES)
    assert not missing, f"missing edges: {missing}"
    assert not extra, f"extra edges: {extra}"
    assert externals == GOLDEN_EXTERNALS, f"unexpected externals: {sorted(externals)}"


def test_golden_render_smoke():
    """The rendered diagram keeps its header, plugin titles, and external styling."""
    skills = load_inventory(REPO_ROOT)
    edges, externals = extract_edges(skills)
    diagram = render(skills, edges, externals)

    assert diagram.startswith("%%{init: {'flowchart': {'curve': 'step'}}}%%\nflowchart LR\n")
    assert 'subgraph pm["pm (native)"]' in diagram
    assert 'subgraph pocock["pocock (vendored from github.com/mattpocock/skills)"]' in diagram
    assert "  prometheus-label-strategy -.-> adaptive-metrics" in diagram
    assert "  prometheus-cardinality-troubleshooter --> prometheus-label-strategy" in diagram
    assert "class adaptive-metrics,dpm-finder external" in diagram


def test_golden_check_clean():
    """Declared metadata covers every prose relation and breaks no policy rule."""
    manifests = load_manifests(REPO_ROOT)
    skills = load_inventory(REPO_ROOT, manifests)
    problems, infos = check(skills, _texts(skills), manifests)
    assert problems == [], f"undeclared prose relations: {problems}"
    assert infos == [], f"unexpected intent-only declarations: {infos}"


def test_golden_committed_diagram_current():
    """docs/skill-graph.md matches the rendered graph; regenerate when it drifts."""
    committed = (REPO_ROOT / "docs" / "skill-graph.md").read_text(encoding="utf-8")
    assert committed == build_markdown(REPO_ROOT), (
        "docs/skill-graph.md is stale — run: bin/skill-graph --markdown --out docs/skill-graph.md"
    )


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
            except Exception as e:
                print(f"  ERROR {_name}: {e}")
                _failed += 1
    if _failed:
        print(f"\n{_failed} test(s) failed")
        sys.exit(1)
    print("\nAll tests passed")
