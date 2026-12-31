#!/usr/bin/env python3
"""Tick finished items in ROADMAP.md and link their commits.

Reads the `Roadmap: <number>` trailers from the git history of the current
branch. Run it after committing, then commit the changed ROADMAP.md.
"""

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROW = re.compile(r"^\| \[[ x]\] \| (\d+) \| (.+) \| [^|]*\|$")
STATUS = re.compile(r"^\*\*Status:\*\* .*$", re.MULTILINE)


def read_commits(root):
    """Return {item number: [full hash, ...]}, oldest commit first."""
    log = subprocess.run(
        [
            "git", "log", "--reverse",
            "--format=%H %(trailers:key=Roadmap,valueonly,separator=%x2C)",
        ],
        cwd=root, check=True, capture_output=True, text=True,
    ).stdout
    commits = {}
    for line in log.splitlines():
        sha, _, values = line.partition(" ")
        for value in filter(None, (v.strip() for v in values.split(","))):
            if not value.isdigit():
                raise ValueError(f"{sha[:7]}: Roadmap trailer is not a number: {value!r}")
            commits.setdefault(int(value), []).append(sha)
    return commits


def sync(text, commits):
    """Return the roadmap text with boxes, hashes and the status line updated."""
    seen, done = set(), 0
    lines = []
    for line in text.splitlines():
        match = ROW.match(line)
        if match:
            number = int(match[1])
            if number in seen:
                raise ValueError(f"item {match[1]} is listed twice")
            seen.add(number)
            shas = commits.get(number, [])
            done += bool(shas)
            # Relative to the file's page on GitHub, so forks link to themselves.
            links = ", ".join(f"[`{s[:7]}`](../../commit/{s})" for s in shas)
            box = "x" if shas else " "
            line = f"| [{box}] | {match[1]} | {match[2]} | {links + ' ' if links else ''}|"
        lines.append(line)
    unknown = sorted(set(commits) - seen)
    if unknown:
        raise ValueError(f"trailers point to items that don't exist: {unknown}")
    status = f"**Status:** {done} of {len(seen)} planned commits done."
    return STATUS.sub(status, "\n".join(lines) + "\n", count=1)


def main():
    path = ROOT / "ROADMAP.md"
    old = path.read_text(encoding="utf-8")
    try:
        new = sync(old, read_commits(ROOT))
    except ValueError as error:
        sys.exit(f"error: {error}")
    path.write_text(new, encoding="utf-8")
    print("ROADMAP.md updated" if new != old else "ROADMAP.md already up to date")


if __name__ == "__main__":
    main()
