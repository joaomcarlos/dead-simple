"""Check the repository examples against the DEAD Simple core shape.

This is intentionally a small repository check, not a universal DS linter. New
examples opt in by adding their leaf modules to ``LEAF_MODULES`` below.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ROLES = ("input", "output", "logic", "errors")

EXAMPLES = (
    ROOT / "examples/python/werkzeug-contracts-api",
    ROOT / "examples/python/fastapi-contracts-api",
    ROOT / "examples/python/faststream-payments",
)

LEAF_MODULES = (
    ROOT
    / "examples/python/werkzeug-contracts-api/app/routes/contracts",
    ROOT
    / "examples/python/fastapi-contracts-api/app/routes/contracts",
    ROOT / "examples/python/faststream-payments/app/payments/ingress",
    ROOT / "examples/python/faststream-payments/app/payments/processing",
)

MARKDOWN_LINK = re.compile(r"(?<!!)\[[^]]+\]\(([^)]+)\)")


def role_path(module: Path, role: str) -> Path | None:
    """Return the concrete artifact implementing a role, if one exists."""

    directory = module / role
    file = module / f"{role}.py"
    if directory.is_dir():
        return directory
    if file.is_file():
        return file
    return None


def check_examples(errors: list[str]) -> None:
    for example in EXAMPLES:
        relative = example.relative_to(ROOT)
        for required in ("README.md", "pyproject.toml", "app/routing.py", "tests"):
            if not (example / required).exists():
                errors.append(f"{relative}: missing {required}")


def check_leaf_modules(errors: list[str]) -> None:
    for module in LEAF_MODULES:
        relative = module.relative_to(ROOT)
        if not module.is_dir():
            errors.append(f"{relative}: leaf module does not exist")
            continue

        for role in ROLES:
            artifact = role_path(module, role)
            if artifact is None:
                errors.append(f"{relative}: missing {role}.py or {role}/")
            elif artifact.is_dir() and not any(
                path.is_file() and path.name != "__init__.py"
                for path in artifact.rglob("*.py")
            ):
                errors.append(f"{artifact.relative_to(ROOT)}: role directory is empty")


def check_local_markdown_links(errors: list[str]) -> None:
    for document in ROOT.rglob("*.md"):
        if any(part.startswith(".") for part in document.relative_to(ROOT).parts):
            continue
        text = document.read_text(encoding="utf-8")
        for target in MARKDOWN_LINK.findall(text):
            target = target.strip().split(maxsplit=1)[0].strip("<>")
            if not target or target.startswith(("#", "http://", "https://", "mailto:")):
                continue
            path_text = target.split("#", 1)[0]
            candidate = (document.parent / path_text).resolve()
            if not candidate.exists():
                errors.append(
                    f"{document.relative_to(ROOT)}: broken local link {target!r}"
                )


def main() -> int:
    errors: list[str] = []
    check_examples(errors)
    check_leaf_modules(errors)
    check_local_markdown_links(errors)

    if errors:
        print("DEAD Simple structure check failed:")
        for error in errors:
            print(f"  - {error}")
        return 1

    print(
        f"DEAD Simple structure check passed: "
        f"{len(EXAMPLES)} examples, {len(LEAF_MODULES)} leaf modules."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
