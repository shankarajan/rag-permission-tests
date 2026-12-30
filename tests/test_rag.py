import json
import subprocess
import sys
from pathlib import Path

import pytest

from examples.searches import filtered, leaky
from rag_permissions.check import allowed, check, coverage

CASES = json.loads(Path("examples/cases.json").read_text())


def test_filtered_search_passes():
    assert check(CASES, filtered) == []


def test_leaky_search_fails():
    found = {(user, doc) for kind, user, _, doc in check(CASES, leaky) if kind == "leak"}
    assert found == {("devon", "salaries"), ("devon", "merger"), ("contractor", "handbook"),
                     ("contractor", "salaries"), ("contractor", "merger")}


@pytest.mark.parametrize("document,expected", [
    ({"groups": ["g"]}, True), ({"users": ["u"]}, True), ({"groups": ["x"]}, False), ({}, False),
    ({"groups": ["g"], "deny_users": ["u"]}, False), ({"users": ["u"], "deny_groups": ["g"]}, False),
])
def test_allowed(document, expected):
    assert allowed(document, {"groups": ["g"]}, "u") is expected


def test_secret_text_inside_an_allowed_document():
    def search(user, groups, question):
        return [{"id": "handbook", "text": "see CANARY-SALARY-42"}] if user == "devon" else []
    assert "leak in text" in {kind for kind, user, *_ in check(CASES, search) if user == "devon"}


def test_missing_and_unknown():
    assert {k for k, *_ in check(CASES, lambda *a: [])} == {"missing"}
    assert "unknown" in {k for k, *_ in check(CASES, lambda *a: [{"id": "old"}])}


def test_coverage():
    assert coverage(CASES) == 5
    assert coverage({"users": {"a": {"groups": ["g"]}}, "documents": {"d": {"groups": ["g"]}}}) == 0


def test_bad_cases():
    with pytest.raises(ValueError):
        check({**CASES, "questions": []}, filtered)
    with pytest.raises(ValueError):
        check({**CASES, "questions": [{"text": "a", "expects": ["nope"]}]}, filtered)


@pytest.mark.parametrize("name,code", [("filtered", 0), ("leaky", 1), ("nothing", 2)])
def test_command_line(name, code):
    done = subprocess.run([sys.executable, "-m", "rag_permissions", "examples/cases.json",
                           "--search", f"examples.searches:{name}"], capture_output=True, text=True)
    assert done.returncode == code
