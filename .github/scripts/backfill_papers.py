#!/usr/bin/env python3
"""
One-off (re-runnable) backfill for _data/papers.yml.

Collects every ePrint id that has ever appeared in _data/recent_papers.yml
across git history (plus the working-tree copy), fetches each from the Open
Cryptology mirror API (spaced per its crawl delay) and merges it into the
append-only archive. Papers already archived are skipped, except that
entries without a pdf_url are re-checked once.

If the mirror is unreachable for a paper, it is still archived using the
title/date/authors recorded in recent_papers.yml history.

Usage: python .github/scripts/backfill_papers.py
"""
import subprocess
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch_recent_papers as frp  # noqa: E402

REL_PATH = "_data/recent_papers.yml"


def git(*args):
    return subprocess.run(
        ["git", *args], cwd=frp.REPO_ROOT, check=True,
        capture_output=True, text=True,
    ).stdout


def historical_snapshots():
    """Yield parsed recent_papers.yml contents, oldest first, ending with
    the working-tree copy so the newest data wins."""
    revs = git("rev-list", "--all", "--reverse", "--", REL_PATH).split()
    for rev in revs:
        try:
            text = git("show", f"{rev}:{REL_PATH}")
        except subprocess.CalledProcessError:
            continue  # file deleted in this commit
        try:
            yield yaml.safe_load(text) or []
        except yaml.YAMLError:
            continue
    if frp.OUTPUT_FILE.exists():
        yield yaml.safe_load(frp.OUTPUT_FILE.read_text(encoding="utf-8")) or []


def collect_candidates():
    candidates = {}
    for snapshot in historical_snapshots():
        if not isinstance(snapshot, list):
            continue
        for paper in snapshot:
            if not isinstance(paper, dict):
                continue
            paper_id = frp.eprint_id_from_url(paper.get("url"))
            if not paper_id:
                continue
            candidates[paper_id] = {
                "title": paper.get("title"),
                "date": str(paper["date"]) if paper.get("date") else None,
                "author_names": [a.get("name") for a in paper.get("authors") or []
                                 if isinstance(a, dict) and a.get("name")],
            }
    return candidates


def main():
    directory = frp.load_directory()
    candidates = collect_candidates()
    archive = frp.load_archive()
    print(f"Found {len(candidates)} ePrint id(s) in recent_papers.yml history; "
          f"{len(archive)} already archived.")
    added, failed = frp.update_archive(archive, candidates, directory)
    entries = frp.write_archive(archive, directory)
    print(f"Archive now has {len(entries)} paper(s) ({len(added)} added).")
    if failed:
        print(f"Mirror lookups failed for: {', '.join(failed)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
