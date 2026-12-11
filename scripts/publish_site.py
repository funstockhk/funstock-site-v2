#!/usr/bin/env python3
"""Copy the public site into _site.

README.md and scripts/ stay in the git repository and are not copied.
This does not delete anything from the repository.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "_site"
SKIP = {"README.md", "scripts", ".git", ".github", "_site"}


def main() -> int:
    if DEST.exists():
        shutil.rmtree(DEST)
    DEST.mkdir()
    for item in ROOT.iterdir():
        if item.name in SKIP or item.name.startswith("."):
            if item.name == ".nojekyll":
                shutil.copy2(item, DEST / item.name)
            continue
        target = DEST / item.name
        if item.is_dir():
            shutil.copytree(item, target, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        else:
            shutil.copy2(item, target)
    missing = []
    if (DEST / "README.md").exists():
        missing.append("README.md was copied")
    if (DEST / "scripts").exists():
        missing.append("scripts/ was copied")
    if not (DEST / "index.html").is_file():
        missing.append("index.html missing")
    if not (DEST / "CNAME").is_file():
        missing.append("CNAME missing")
    if not (DEST / "gas" / "Code.gs").is_file():
        missing.append("gas/Code.gs missing from the publish copy")
    if not (ROOT / "README.md").is_file() or not (ROOT / "scripts" / "check_static.py").is_file():
        missing.append("source files were removed from the repository")
    if missing:
        print("FAIL publish directory")
        for item in missing:
            print(" -", item)
        return 1
    print(f"PASS publish directory {DEST}")
    print("omitted from _site: README.md, scripts/")
    print("still in the repository: README.md, scripts/check_static.py, gas/Code.gs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
