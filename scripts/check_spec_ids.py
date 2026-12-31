#!/usr/bin/env python3
"""Check that requirements, technical design, test spec and tests are linked. Run from the project root.

It checks test names, not assertions. A class-level @Ignore is not detected.
Extended for this project: also reads Python and JavaScript tests under tests/.
Skip markers in those languages are only detected as test.skip/test.todo in JavaScript.
"""
import argparse
import ast
import re
import sys
from pathlib import Path

HEADING = re.compile(r"^###\s+([A-Z]{2,10}-\d{3})\b", re.M)
REFERENCE = re.compile(r"(?<![A-Za-z0-9])([A-Z]{2,10})[-_](\d{3})(?!\d)")
RETIRED = re.compile(r"^-\s+([A-Z]{2,10}-\d{3})\b", re.M)
ROW = re.compile(r"^\|\s*([A-Z]{2,10}-\d{3})\s*\|(.*)\|\s*$", re.M)
COVERS = re.compile(r"^Covers:(.*)$", re.M)
SPEC_FILES = ("requirements.md", "technical-design.md", "test-spec.md")
FUNCTION = re.compile(
    r"((?:@[\w.]+(?:\([^()]*(?:\([^()]*\))?[^()]*\))?\s*)+)"
    r"(?:(?:public|internal|private|protected|suspend|final|override)\s+)*"
    r"(?:fun|void)\s+(`[^`]*`|\w+)"
)
JS_TEST = re.compile(r"""^\s*(?:test|it)\(\s*(["'`])(.*?)\1""", re.M)
SKIP_DIRS = {"build", ".gradle", ".git", ".claude", "docs", ".venv", "node_modules"}


def read(path):
    return path.read_text(encoding="utf-8", errors="replace")


def refs(text):
    return {f"{a}-{n}" for a, n in REFERENCE.findall(text)}


def rows(text):
    """Return [(id, status)] from test case tables. Status is the last cell."""
    return [(rid, cells.split("|")[-1].strip().strip("`").lower())
            for rid, cells in ROW.findall(text)]


def covered(text):
    return set().union(*(refs(line) for line in COVERS.findall(text)))


def load_spec(root, errors):
    """Return (requirement ids, retired ids, {id: status}) from the three files."""
    texts = []
    for name in SPEC_FILES:
        path = root / "docs/spec" / name
        if not path.is_file():
            errors.append(f"docs/spec/{name}: missing")
        texts.append(read(path) if path.is_file() else "")
    requirements, design, test_spec = texts

    current, _, old = requirements.partition("\n## Retired")
    ids = set()
    for rid in HEADING.findall(current):
        if rid in ids:
            errors.append(f"{rid}: defined more than once")
        ids.add(rid)
    retired = set(RETIRED.findall(old))

    status = {}
    for rid, value in rows(test_spec):
        if rid in status:
            errors.append(f"{rid}: more than one row in test-spec.md")
        if value not in ("", "manual", "pending"):
            errors.append(f"{rid}: unknown status '{value}' in test-spec.md")
        status[rid] = value

    linked = covered(design)
    for rid in sorted(ids):
        if rid not in linked:
            errors.append(f"{rid}: no Covers line in technical-design.md")
        if rid not in status:
            errors.append(f"{rid}: no row in test-spec.md")
    for rid in sorted(linked - ids):
        errors.append(f"{rid}: technical-design.md covers an unknown or removed ID")
    for rid in sorted(set(status) - ids):
        errors.append(f"{rid}: test-spec.md has a row for an unknown or removed ID")
    return ids, retired, status


def tested_ids(root):
    """Return {id: [files]} from test function names and journey files."""
    found = {}
    for path in root.rglob("*"):
        rel = path.relative_to(root)
        if SKIP_DIRS.intersection(rel.parts) or not path.is_file():
            continue
        ids = set()
        in_tests = any(
            p == "test" or p.endswith("Test") or re.match(r"test[A-Z]", p)
            for p in rel.parts[:-1]
        )
        if path.suffix in {".kt", ".java"} and in_tests:
            code = re.sub(r"/\*.*?\*/", "", read(path), flags=re.S)
            code = re.sub(r"^\s*//.*$", "", code, flags=re.M)
            for annotations, name in FUNCTION.findall(code):
                names = set(re.findall(r"@(?:[\w]+\.)*(\w+)", annotations))
                if names & {"Test", "ParameterizedTest"} and not names & {"Ignore", "Disabled"}:
                    ids |= refs(name)
        elif path.suffix == ".py" and "tests" in rel.parts and path.name.startswith("test_"):
            for node in ast.walk(ast.parse(read(path))):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
                    ids |= refs(node.name)
        elif path.name.endswith(".test.js") and "tests" in rel.parts:
            code = re.sub(r"/\*.*?\*/", "", read(path), flags=re.S)
            for _, name in JS_TEST.findall(code):
                ids |= refs(name)
        elif path.suffix == ".xml" and any("journey" in p.lower() for p in rel.parts):
            ids = refs(read(path))
        for rid in ids:
            found.setdefault(rid, []).append(str(rel))
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", type=Path)
    root = parser.parse_args().root.resolve()
    errors = []

    spec, retired, status = load_spec(root, errors)
    tests = tested_ids(root)

    if not spec:
        errors.append("no requirements found in docs/spec/requirements.md")
    for rid in sorted(spec & retired):
        errors.append(f"{rid}: retired ID is in use again")
    warnings = []
    for rid in sorted(spec):
        mark = status.get(rid, "")
        if mark == "pending":
            note = "has a test, clear the status" if rid in tests else "no test yet"
            warnings.append(f"{rid}: pending, {note}")
        elif mark != "manual" and rid not in tests:
            errors.append(f"{rid}: no test names this ID")
    areas = {rid.split("-")[0] for rid in [*spec, *retired]}
    for rid, files in sorted(tests.items()):
        if rid.split("-")[0] in areas and rid not in spec:
            errors.append(f"{rid}: test refers to an unknown or removed ID ({files[0]})")

    for warning in warnings:
        print(f"warning: {warning}")
    for error in errors:
        print(f"error: {error}")
    print(f"{len(spec)} requirements, {len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
