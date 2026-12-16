#!/usr/bin/env python3
"""Check repository-local links in Markdown files."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"(?<!!)\[[^]]*\]\(([^)]+)\)")


def uses_personal_fork(destination: str) -> bool:
    """Internal files must remain accessible after contributors delete their forks."""
    url = urlsplit(destination)
    if url.hostname not in {"github.com", "www.github.com", "raw.githubusercontent.com"}:
        return False
    parts = unquote(url.path).strip("/").lower().split("/")
    return (
        len(parts) >= 3
        and parts[1] == "carec-project"
        and parts[0] != "vinodkumar1947"
        and (url.hostname == "raw.githubusercontent.com" or parts[2] in {"blob", "tree", "raw"})
    )


def main() -> int:
    failures: list[str] = []
    for document in ROOT.rglob("*.md"):
        if any(part in {".git", "build", "managed_components", ".cache"} for part in document.parts):
            continue
        text = document.read_text(encoding="utf-8", errors="replace")
        for raw in LINK.findall(text):
            destination = raw.strip().split()[0].strip("<>")
            if uses_personal_fork(destination):
                failures.append(f"{document.relative_to(ROOT)} -> {destination} (use a repository-relative path)")
                continue
            if destination.startswith(("http://", "https://", "mailto:", "#")):
                continue
            path_text = unquote(destination.split("#", 1)[0])
            if not path_text:
                continue
            target = (document.parent / path_text).resolve()
            if not target.exists():
                failures.append(f"{document.relative_to(ROOT)} -> {destination}")
    if failures:
        print("Markdown links requiring correction:")
        print("\n".join(f"- {item}" for item in failures))
        return 1
    print("All local Markdown links resolve.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
