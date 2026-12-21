"""Restore missing code examples from the official PyTorch 2.16 pages.

Only ``pre`` blocks are copied.  Existing Chinese article prose is never
replaced, and a normalized-text check makes the repair idempotent.
"""

from __future__ import annotations

import copy
import json
import re
from pathlib import Path

from lxml import html
from fetch import read

ROOT = Path(__file__).resolve().parent


def norm(node) -> str:
    return re.sub(r"\s+", " ", "".join(node.itertext())).strip()


def repair(page: str) -> int:
    source = html.fromstring(read("en", page).decode("utf-8"))
    path = ROOT / "site" / page
    target = html.fromstring(path.read_text(encoding="utf-8"))
    source_blocks = source.xpath("//article//pre")
    target_blocks = target.xpath("//article//pre")
    existing = {norm(node) for node in target_blocks}
    missing = [node for node in source_blocks if norm(node) not in existing]
    if not missing:
        return 0
    article = target.xpath("//article")
    if not article:
        return 0
    wrapper = html.Element("div", {"class": "translation-repair-code"})
    for node in missing:
        wrapper.append(copy.deepcopy(node))
    article[0].append(wrapper)
    path.write_bytes(html.tostring(target, encoding="utf-8", doctype="<!DOCTYPE html>"))
    return len(missing)


def main() -> None:
    reports = [
        json.loads(line)
        for line in (ROOT / "reviews" / "pages.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    changed = []
    for report in reports:
        if report.get("program_review", {}).get("checks", {}).get("code", {}).get("status") != "warn":
            continue
        count = repair(report["page"])
        if count:
            changed.append((report["page"], count))
    print(json.dumps({"pages_changed": len(changed), "blocks_added": sum(n for _, n in changed), "pages": changed}, ensure_ascii=False))


if __name__ == "__main__":
    main()
