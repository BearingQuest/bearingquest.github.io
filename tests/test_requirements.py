"""REPO-07: every requirement in docs/PRD.md is checked by a test named with its ID
(test_r15_..., test_r24_r25_...), or is named in a docs/decisions.md row that says
"R<n> is not testable here" and how it is checked instead; and no test name cites an ID
the PRD doesn't have.
"""

from __future__ import annotations

import ast
import re
from pathlib import Path

TESTS = Path(__file__).resolve().parent
ROOT = TESTS.parent
ID_IN_NAME = re.compile(r"(?:^|_)r(\d+)(?=_|$)")
NOT_TESTABLE = re.compile(r"\b(R\d+) is not testable here\b")


def prd_ids() -> list[str]:
    prd = (ROOT / "docs/PRD.md").read_text(encoding="utf-8")
    ids = re.findall(r"^\| (R\d+) \|", prd, re.MULTILINE)
    assert ids, "no requirement IDs found in docs/PRD.md"
    assert len(ids) == len(set(ids)), "a requirement ID is repeated in docs/PRD.md"
    return ids


def collect_test_names() -> list[str]:
    """Every test function name under tests/, e2e included."""
    names = []
    for path in sorted(TESTS.rglob("test_*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        names.extend(
            node.name
            for node in ast.walk(tree)
            if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef)
            and node.name.startswith("test_")
        )
    assert names
    return names


def cited_ids() -> dict[str, list[str]]:
    """Requirement ID -> the test names that carry it."""
    cited: dict[str, list[str]] = {}
    for name in collect_test_names():
        for match in ID_IN_NAME.finditer(name):
            cited.setdefault(f"R{match.group(1)}", []).append(name)
    return cited


def not_testable_ids() -> list[str]:
    rows = [
        line
        for line in (ROOT / "docs/decisions.md").read_text(encoding="utf-8").splitlines()
        if line.startswith("| 20")
    ]
    return [rid for row in rows for rid in NOT_TESTABLE.findall(row)]


def test_every_prd_requirement_has_a_test_named_with_it_or_a_not_testable_row() -> None:
    cited, rows = cited_ids(), not_testable_ids()
    missing = [rid for rid in prd_ids() if rid not in cited and rid not in rows]
    assert not missing, f"no test named with it and no 'is not testable here' row: {missing}"


def test_no_test_name_cites_an_id_that_is_not_in_the_prd() -> None:
    known = set(prd_ids())
    unknown = {rid: names for rid, names in cited_ids().items() if rid not in known}
    assert not unknown, f"test names cite IDs the PRD doesn't have: {unknown}"


def test_not_testable_rows_name_only_prd_requirements_that_have_no_test() -> None:
    known, cited = set(prd_ids()), cited_ids()
    for rid in not_testable_ids():
        assert rid in known, f"decisions.md says {rid} is not testable here; the PRD has no {rid}"
        assert rid not in cited, f"{rid} has a test ({cited[rid][0]}); drop its 'not testable' row"
