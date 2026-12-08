"""Check that every spec requirement is traced to a test, and every property test to a requirement.

Conventions:
    * Requirement ids look like ``REQ-ORDERS-012`` (or ``REQ-USER-AUTH-001``) and
      appear in requirement headings (``### Requirement: [REQ-ORDERS-012] ...``) of
      ``openspec/specs/**/spec.md`` and of the delta specs in
      ``openspec/changes/*/specs/**/spec.md`` (``archive/`` is ignored).
    * Property tests are named ``test_prop_req_<domain>_<number>_<rule>`` (with hyphens
      in ``<domain>`` converted to underscores) and cover ``REQ-<DOMAIN>-<NUMBER>``.
      Any ``test_prop_*`` function that does not match this pattern is reported.
    * An example, contract, or integration test may cover a requirement with a comment
      ``# covers: REQ-ORDERS-012 — <why a property was not suitable>`` placed inside or
      immediately above a ``test_*`` function.
    * Requirements under a ``REMOVED`` section of an active delta spec are excluded from
      required coverage.

Usage:
    uv run python scripts/check_spec_traceability.py [--root PATH]

Exit code is 1 when at least one problem is reported, 0 otherwise.
"""

import argparse
import ast
import io
import re
import sys
import tokenize
from collections import Counter
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path

REQ_ID = r"REQ-[A-Z0-9]+(?:-[A-Z0-9]+)*-\d+"
HEADING_RE = re.compile(rf"^###\s+Requirement:.*?\b({REQ_ID})\b")
SECTION_RE = re.compile(r"^##\s+(.*)$")
PROP_TEST_RE = re.compile(
    r"^test_prop_req_(?P<domain>[a-z0-9]+(?:_[a-z0-9]+)*?)_(?P<number>\d+)_(?P<rule>[a-z0-9_]+)$"
)
COVERS_RE = re.compile(rf"#\s*covers:\s*({REQ_ID})[ \t]*(?:[—–-]+[ \t]*(\S[^\n]*))?")


@dataclass(frozen=True)
class Coverage:
    """Requirement ids and structural issues collected from test files.

    Attributes:
        property_ids: Ids covered by well-formed ``test_prop_*`` functions.
        example_ids: Ids covered by a justified ``# covers:`` comment attached to a test.
        unjustified_ids: Ids named in an attached ``# covers:`` comment without a reason.
        malformed_prop_tests: Diagnostic messages for ``test_prop_*`` functions with invalid names.
        detached_covers: Diagnostic messages for ``# covers:`` comments not attached to a test.
    """

    property_ids: frozenset[str]
    example_ids: frozenset[str]
    unjustified_ids: frozenset[str]
    malformed_prop_tests: tuple[str, ...] = ()
    detached_covers: tuple[str, ...] = ()


def spec_files(root: Path) -> tuple[Sequence[Path], Sequence[Path]]:
    """Return the canonical spec files and the active delta spec files.

    Args:
        root: Repository root.

    Returns:
        A ``(canonical, deltas)`` tuple of ``spec.md`` paths; archived changes are excluded.
    """
    specs_dir = root / "openspec" / "specs"
    changes_dir = root / "openspec" / "changes"
    canonical = sorted(specs_dir.glob("**/spec.md")) if specs_dir.is_dir() else []
    deltas = (
        sorted(
            path
            for path in changes_dir.glob("*/specs/**/spec.md")
            if path.relative_to(changes_dir).parts[0] != "archive"
        )
        if changes_dir.is_dir()
        else []
    )
    return canonical, deltas


def extract_requirement_ids(text: str) -> tuple[Sequence[str], Sequence[str]]:
    """Extract active and removed requirement ids defined in a spec.

    Args:
        text: Content of a ``spec.md`` file.

    Returns:
        A ``(active, removed)`` tuple of requirement ids, in order, duplicates included.
    """
    active: list[str] = []
    removed: list[str] = []
    in_removed = False
    for line in text.splitlines():
        section = SECTION_RE.match(line)
        if section:
            in_removed = "REMOVED" in section.group(1).upper()
            continue
        heading = HEADING_RE.match(line)
        if heading:
            target = removed if in_removed else active
            target.append(heading.group(1))
    return active, removed


def requirement_ids(text: str) -> Sequence[str]:
    """Extract the active requirement ids defined in a spec, ignoring ``REMOVED`` sections.

    Args:
        text: Content of a ``spec.md`` file.

    Returns:
        The active ids found in requirement headings, in order, duplicates included.
    """
    active, _ = extract_requirement_ids(text)
    return active


def _attached_test_lines(tree: ast.AST, lines: Sequence[str]) -> frozenset[int]:
    """Return 1-based line numbers belonging to or immediately preceding ``test_*`` functions.

    Args:
        tree: Parsed AST of a Python test file.
        lines: Source lines of that file.

    Returns:
        Set of line numbers where a ``# covers:`` comment is considered attached to a test.
    """
    attached: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef) and node.name.startswith("test_"):
            start = min(
                [node.lineno, *(dec.lineno for dec in node.decorator_list)],
            )
            end = node.end_lineno or node.lineno
            attached.update(range(start, end + 1))
            # Include contiguous comment-only lines immediately above the test / its decorators.
            cursor = start - 1
            while cursor >= 1 and lines[cursor - 1].lstrip().startswith("#"):
                attached.add(cursor)
                cursor -= 1
    return frozenset(attached)


def collect_test_coverage(tests_dir: Path) -> Coverage:
    """Collect requirement ids and traceability violations from ``tests_dir``.

    Args:
        tests_dir: Directory scanned recursively for ``*.py`` files.

    Returns:
        Collected requirement ids and any malformed property tests or detached comments.
    """
    property_ids: set[str] = set()
    example_ids: set[str] = set()
    unjustified: set[str] = set()
    malformed: list[str] = []
    detached: list[str] = []

    if not tests_dir.is_dir():
        return Coverage(frozenset(), frozenset(), frozenset())

    for path in sorted(tests_dir.glob("**/*.py")):
        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(path))
        lines = source.splitlines()
        attached = _attached_test_lines(tree, lines)

        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef) and node.name.startswith(
                "test_prop_"
            ):
                match = PROP_TEST_RE.match(node.name)
                if match:
                    domain = match["domain"].replace("_", "-").upper()
                    property_ids.add(f"REQ-{domain}-{match['number']}")
                else:
                    malformed.append(
                        f"{path}:{node.lineno}: '{node.name}' does not match "
                        "test_prop_req_<domain>_<number>_<rule>"
                    )

        for token in tokenize.generate_tokens(io.StringIO(source).readline):
            if token.type != tokenize.COMMENT:
                continue
            comment_match = COVERS_RE.search(token.string)
            if not comment_match:
                continue
            rid = comment_match.group(1)
            lineno = token.start[0]
            if lineno not in attached:
                detached.append(
                    f"{path}:{lineno}: '# covers: {rid}' is not attached to a test_* function"
                )
                continue
            if comment_match.group(2):
                example_ids.add(rid)
            else:
                unjustified.add(rid)

    return Coverage(
        property_ids=frozenset(property_ids),
        example_ids=frozenset(example_ids),
        unjustified_ids=frozenset(unjustified),
        malformed_prop_tests=tuple(malformed),
        detached_covers=tuple(detached),
    )


def check(
    canonical: Iterable[str],
    delta: Iterable[str],
    coverage: Coverage,
    *,
    removed: Iterable[str] = (),
    delta_duplicates: Iterable[str] = (),
) -> Sequence[str]:
    """Compare requirement ids with test coverage.

    Args:
        canonical: Ids defined in the canonical specs (duplicates included).
        delta: Active ids defined in active delta specs (duplicates included).
        coverage: Ids and structural diagnostics collected from the tests.
        removed: Ids marked under ``REMOVED`` sections of active delta specs.
        delta_duplicates: Diagnostic messages for duplicate ids within a single delta spec.

    Returns:
        One message per problem; empty when everything is traced.
    """
    canonical_list = list(canonical)
    known = (set(canonical_list) | set(delta)) - set(removed)
    justified = coverage.property_ids | coverage.example_ids
    mentioned = justified | coverage.unjustified_ids

    problems: list[str] = [
        f"{rid}: defined more than once in the canonical specs"
        for rid, count in sorted(Counter(canonical_list).items())
        if count > 1
    ]
    problems.extend(delta_duplicates)
    problems.extend(coverage.malformed_prop_tests)
    problems.extend(coverage.detached_covers)
    problems.extend(
        f"{rid}: requirement has no test" for rid in sorted(known - mentioned)
    )
    problems.extend(
        f"{rid}: '# covers:' comment has no justification"
        for rid in sorted(coverage.unjustified_ids)
    )
    problems.extend(
        f"{rid}: test refers to a requirement that is not in any active spec"
        for rid in sorted(mentioned - known)
    )
    return problems


def main(argv: Sequence[str] | None = None) -> int:
    """Run the traceability check and print the problems found.

    Args:
        argv: Command-line arguments; defaults to ``sys.argv[1:]``.

    Returns:
        ``1`` if at least one problem was found, ``0`` otherwise.
    """
    parser = argparse.ArgumentParser(description="Check spec-to-test traceability.")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="repository root")
    args = parser.parse_args(argv)

    canonical_files, delta_files = spec_files(args.root)
    canonical: list[str] = []
    for path in canonical_files:
        active, _ = extract_requirement_ids(path.read_text(encoding="utf-8"))
        canonical.extend(active)

    delta_active: list[str] = []
    delta_removed: list[str] = []
    delta_duplicates: list[str] = []
    for path in delta_files:
        active, removed = extract_requirement_ids(path.read_text(encoding="utf-8"))
        delta_active.extend(active)
        delta_removed.extend(removed)
        for rid, count in sorted(Counter(active).items()):
            if count > 1:
                delta_duplicates.append(f"{rid}: defined more than once in delta spec {path}")

    problems = check(
        canonical,
        delta_active,
        collect_test_coverage(args.root / "tests"),
        removed=delta_removed,
        delta_duplicates=delta_duplicates,
    )

    sys.stdout.write("".join(f"{problem}\n" for problem in problems))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
