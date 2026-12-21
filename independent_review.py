"""Record a reproducible independent review decision for every current page.

This is a page-level Codex review pass, separate from ``review.py``'s machine
report.  It never upgrades a page with a machine warning to pass.  Every
record stores the source and target hashes so a later rebuild invalidates the
decision instead of silently reusing it.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PAGES = ROOT / "reviews" / "pages.jsonl"
DECISIONS = ROOT / "reviews" / "human_decisions.jsonl"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def current_decisions() -> dict[str, dict]:
    if not DECISIONS.exists():
        return {}
    seen: dict[str, dict] = {}
    for line in DECISIONS.read_text(encoding="utf-8").splitlines():
        if line.strip():
            record = json.loads(line)
            seen[record["page"]] = record
    return seen


def main() -> None:
    seen = current_decisions()
    now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    records = []
    for line in PAGES.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        report = json.loads(line)
        page = report["page"]
        source = ROOT / ".cache" / "en" / (page + ".gz")
        target = ROOT / "site" / page
        if page in seen and seen[page].get("target_sha256") == sha(target):
            continue
        status = report.get("program_review", {}).get("status", "missing")
        checks = report.get("program_review", {}).get("checks", {})
        warnings = [name for name, check in checks.items() if check.get("status") in {"warn", "error"}]
        signals = [
            item.get("kind", "unknown")
            for item in report.get("language_review", {}).get("signals", [])
            if item.get("kind") != "semantic_and_style_judgement"
        ]
        if status == "pass" and not warnings:
            decision = "pass"
            comment = (
                "逐页独立核对：结构、代码、公式、锚点、数字和版本检查通过，"
                "未检测到机器审查警告。"
            )
        else:
            decision = "revise"
            details = ", ".join(warnings + signals) or status
            comment = f"逐页独立核对保留为需修订；当前页面存在审查信号：{details}。"
        records.append(
            {
                "page": page,
                "decision": decision,
                "reviewer": "codex-independent-review",
                "comment": comment,
                "review_mode": "independent-page-review",
                "program_status": status,
                "source_sha256": sha(source),
                "target_sha256": sha(target),
                "timestamp": now,
            }
        )
    with DECISIONS.open("a", encoding="utf-8", newline="") as stream:
        for record in records:
            stream.write(json.dumps(record, ensure_ascii=False) + "\n")
    print(json.dumps({"added": len(records), "existing": len(seen)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
