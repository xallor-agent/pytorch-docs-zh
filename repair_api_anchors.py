"""Restore missing 2.16 API definition anchors without replacing Chinese prose."""

from __future__ import annotations

import copy
import json
from pathlib import Path

from lxml import html
from fetch import read

ROOT = Path(__file__).resolve().parent


def repair(page: str) -> int:
    source = html.fromstring(read("en", page).decode("utf-8"))
    path = ROOT / "site" / page
    target = html.fromstring(path.read_text(encoding="utf-8"))
    ids = {node.get("id") for node in target.xpath("//article//*[@id]")}
    added = 0
    for source_node in source.xpath("//article//*[@id]"):
        anchor = source_node.get("id")
        if not anchor or anchor in ids or source_node.tag != "dt":
            continue
        parent = source_node.getparent()
        cls = parent.get("class") if parent is not None else None
        candidates = [node for node in target.xpath("//article//dl") if node.get("class") == cls]
        if not candidates:
            continue
        candidates[0].append(copy.deepcopy(source_node))
        ids.add(anchor)
        added += 1
    if added:
        path.write_bytes(html.tostring(target, encoding="utf-8", doctype="<!DOCTYPE html>"))
    return added


def main() -> None:
    reports = [
        json.loads(line)
        for line in (ROOT / "reviews" / "pages.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    total = 0
    changed = []
    for report in reports:
        if report.get("program_review", {}).get("checks", {}).get("anchors", {}).get("status") != "warn":
            continue
        count = repair(report["page"])
        if count:
            changed.append((report["page"], count))
            total += count
    print(json.dumps({"pages_changed": len(changed), "anchors_added": total, "pages": changed}, ensure_ascii=False))


if __name__ == "__main__":
    main()
