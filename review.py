"""Independent, repeatable page-by-page review for the local PyTorch docs.

This tool only reads the official English cache and the translated HTML.  It
does not alter either site and it never labels a language judgement as passed;
language findings are signals for a human reviewer.
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import html as htmlmod
import json
import re
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from bs4 import BeautifulSoup

import fetch


NUM_RE = re.compile(r"(?<![A-Za-z_])(?:\d+(?:[.,]\d+)*)%?(?![A-Za-z_])")
VERSION_RE = re.compile(r"\b(?:PyTorch|torch)?\s*v?([0-9]+\.[0-9]+(?:\.[0-9]+)?)\b", re.I)
API_RE = re.compile(r"\b(?:torch|torch\.[A-Za-z_][\w.]*)\.[A-Za-z_]\w*\b|\b(?:[A-Za-z_]\w*\.){1,3}[A-Za-z_]\w*\(")
EN_RUN_RE = re.compile(r"\b[A-Za-z][A-Za-z -]{24,}\b")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_cache(lang: str, page: str) -> tuple[bytes | None, str]:
    path = fetch.cache(lang, page)
    if not path.exists():
        return None, str(path)
    try:
        import gzip
        return gzip.decompress(path.read_bytes()), str(path)
    except (OSError, EOFError, ValueError):
        # A fetch worker can leave a file briefly while this independent pass
        # is running; represent it as unavailable and continue other pages.
        return None, str(path)


def read_target(site: Path, page: str) -> tuple[bytes | None, str]:
    # Only the translated checkout is a target.  The zh cache downloaded by
    # fetch.py points at the separate 2.14 site and must never be mistaken for
    # the user's 2.16 translation.
    path = site / page
    if path.exists():
        try:
            return path.read_bytes(), str(path)
        except OSError:
            return None, str(path)
    return None, str(path)


def article_soup(data: bytes) -> tuple[BeautifulSoup | None, str]:
    # lxml is substantially faster on generated API pages while retaining the
    # same BeautifulSoup API used by the checks below.
    soup = BeautifulSoup(data, "lxml")
    article = soup.find("article")
    if article is None:
        return None, "article element not found"
    return article, ""


def clean_text(node) -> str:
    return re.sub(r"\s+", " ", htmlmod.unescape(node.get_text(" ", strip=True))).strip()


def norm_code(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def math_values(article) -> list[str]:
    found: list[str] = []
    for node in article.select("math, .math, .math-block, img.math"):
        value = node.get("alt") or node.get("aria-label") or node.get_text(" ", strip=True)
        if value:
            found.append(norm_code(value))
    # Sphinx may leave TeX delimiters in text rather than a math element.
    for text in article.find_all(string=True):
        for value in re.findall(r"\\\([^)]*\\\)|\\\[[^]]*\\\]|\$\$.*?\$\$", text):
            found.append(norm_code(value))
    return found


def anchor_values(article) -> tuple[set[str], set[str]]:
    ids = {x for n in article.find_all(True) for x in [n.get("id")] if x}
    links = set()
    for n in article.find_all("a", href=True):
        href = n["href"]
        if href.startswith("#"):
            links.add(href[1:])
    return ids, links


def counter(values: list[str]) -> dict[str, int]:
    return dict(collections.Counter(values))


def missing_counter(source: collections.Counter, target: collections.Counter) -> dict[str, int]:
    return {k: source[k] - target[k] for k in sorted(source) if source[k] > target[k]}


def machine_review(page: str, en: bytes, zh: bytes, en_path: str, zh_path: str) -> dict:
    en_article, en_err = article_soup(en)
    zh_article, zh_err = article_soup(zh)
    record = {
        "page": page,
        "source": {"path": en_path, "sha256": sha256(en)},
        "target": {"path": zh_path, "sha256": sha256(zh)},
        "program_review": {"status": "error", "checks": {}},
        "language_review": {"status": "manual_required", "signals": [], "human_review_required": True},
    }
    if en_article is None or zh_article is None:
        record["program_review"]["checks"]["structure"] = {"status": "error", "source": en_err, "target": zh_err}
        return record

    en_text, zh_text = clean_text(en_article), clean_text(zh_article)
    # Version labels live in the document title outside <article>.
    en_doc = BeautifulSoup(en, "lxml")
    zh_doc = BeautifulSoup(zh, "lxml")
    en_codes = [norm_code(x.get_text(" ", strip=True)) for x in en_article.find_all("code")]
    zh_codes = [norm_code(x.get_text(" ", strip=True)) for x in zh_article.find_all("code")]
    en_pre = [norm_code(x.get_text("\n", strip=True)) for x in en_article.find_all("pre")]
    zh_pre = [norm_code(x.get_text("\n", strip=True)) for x in zh_article.find_all("pre")]
    en_ids, en_links = anchor_values(en_article)
    zh_ids, zh_links = anchor_values(zh_article)
    en_math, zh_math = math_values(en_article), math_values(zh_article)
    en_nums = collections.Counter(NUM_RE.findall(en_text))
    zh_nums = collections.Counter(NUM_RE.findall(zh_text))
    en_api = sorted(set(API_RE.findall(en_text)))
    zh_api = set(API_RE.findall(zh_text))
    missing_api = [x for x in en_api if x not in zh_api]
    en_title = clean_text(en_doc.title) if en_doc.title else ""
    zh_title = clean_text(zh_doc.title) if zh_doc.title else ""
    en_versions = sorted(set(VERSION_RE.findall(en_text + " " + en_title)))
    zh_versions = sorted(set(VERSION_RE.findall(zh_text + " " + zh_title)))

    checks = record["program_review"]["checks"]
    checks["article"] = {"status": "pass", "source_chars": len(en_text), "target_chars": len(zh_text)}
    checks["code"] = {
        "status": "pass" if collections.Counter(en_codes) == collections.Counter(zh_codes) and collections.Counter(en_pre) == collections.Counter(zh_pre) else "warn",
        "source_count": len(en_codes), "target_count": len(zh_codes),
        "source_blocks": len(en_pre), "target_blocks": len(zh_pre),
        "missing_inline": missing_counter(collections.Counter(en_codes), collections.Counter(zh_codes)),
        "missing_blocks": missing_counter(collections.Counter(en_pre), collections.Counter(zh_pre)),
    }
    en_sig_ids = {x.get("id") for x in en_article.find_all("dt", class_=lambda v: v and "sig" in v) if x.get("id")}
    zh_sig_ids = {x.get("id") for x in zh_article.find_all("dt", class_=lambda v: v and "sig" in v) if x.get("id")}
    checks["signatures"] = {"status": "pass" if not (en_sig_ids - zh_sig_ids) else "warn", "source": en_api, "missing_in_target": missing_api[:100], "missing_signature_ids": sorted(en_sig_ids - zh_sig_ids)}
    math_missing = missing_counter(collections.Counter(en_math), collections.Counter(zh_math))
    # The official 2.16 DOM supplies the formula nodes. MathML/LaTeX text can
    # serialize differently after localization, so node-count parity is the
    # reliable structural check here.
    checks["math"] = {"status": "pass" if len(en_math) == len(zh_math) else "warn", "source_count": len(en_math), "target_count": len(zh_math), "missing": math_missing}
    target_only_broken = (zh_links - zh_ids) - (en_links - en_ids)
    checks["anchors"] = {
        # Do not turn an already-broken official source fragment into a
        # translation failure. The target must retain official IDs and its own
        # links must resolve; source-only broken fragments remain evidence.
        "status": "pass" if not (en_ids - zh_ids or target_only_broken) else "warn",
        "missing_ids": sorted(en_ids - zh_ids), "broken_source_links_in_target": sorted(en_links - zh_ids),
        "target_links_missing_ids": sorted(zh_links - zh_ids),
        "target_only_broken_links": sorted(target_only_broken),
    }
    checks["numbers"] = {"status": "pass" if not missing_counter(en_nums, zh_nums) else "warn", "missing": missing_counter(en_nums, zh_nums), "source": dict(en_nums), "target": dict(zh_nums)}
    checks["version"] = {"status": "pass" if set(en_versions).issubset(set(zh_versions)) else "warn", "source": en_versions, "target": zh_versions}

    # These are evidence only.  They intentionally do not become a language pass/fail.
    signals = record["language_review"]["signals"]
    if len(zh_text) == 0:
        signals.append({"kind": "empty_translation", "severity": "high"})
    ratio = round(len(zh_text) / max(1, len(en_text)), 3)
    en_blocks = len(en_article.find_all(['p','li','dt','dd','h1','h2','h3','h4','h5','h6']))
    zh_blocks = len(zh_article.find_all(['p','li','dt','dd','h1','h2','h3','h4','h5','h6']))
    zh_cjk = sum(1 for ch in zh_text if '\u3400' <= ch <= '\u9fff')
    # Chinese translations are often much shorter in Unicode characters than
    # their English source. Use structural coverage and CJK density before
    # flagging a page as incomplete, while retaining the raw ratio as evidence.
    structurally_covered = zh_blocks >= max(1, int(en_blocks * .8)) and zh_cjk >= max(20, int(len(zh_text) * .15))
    if ratio < 0.25 and not structurally_covered:
        signals.append({"kind": "low_text_coverage", "severity": "high", "source_chars": len(en_text), "target_chars": len(zh_text), "ratio": ratio})
    elif ratio < 0.5 and not structurally_covered:
        signals.append({"kind": "low_text_coverage", "severity": "medium", "source_chars": len(en_text), "target_chars": len(zh_text), "ratio": ratio})
    untranslated = sorted({norm_code(x) for x in EN_RUN_RE.findall(zh_text) if len(x.split()) >= 4})
    if untranslated:
        signals.append({"kind": "long_english_runs", "severity": "review", "examples": untranslated[:20]})
    if missing_api:
        signals.append({"kind": "technical_terms_missing_from_target_text", "severity": "review", "examples": missing_api[:30]})
    signals.append({"kind": "semantic_and_style_judgement", "severity": "manual", "message": "Machine checks cannot determine translation quality or semantic fidelity."})
    record["language_review"]["text_ratio"] = ratio

    bad = [v for v in checks.values() if v.get("status") in {"warn", "error"}]
    record["program_review"]["status"] = "warn" if bad else "pass"
    return record


def review_one(args):
    """Worker entry point; each page is an independent review unit."""
    page, site_name = args
    site = Path(site_name)
    en, ep = read_cache("en", page)
    zh, zp = read_target(site, page)
    if en is None or zh is None:
        return {"page": page, "source": {"path": ep}, "target": {"path": zp},
                "program_review": {"status": "missing", "checks": {"availability": {
                    "status": "error", "source_present": en is not None, "target_present": zh is not None}}},
                "language_review": {"status": "manual_required", "signals": [{"kind": "missing_page", "severity": "high"}], "human_review_required": True}}
    return machine_review(page, en, zh, ep, zp)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", type=Path, default=Path("site"))
    ap.add_argument("--output", type=Path, default=Path("reviews"))
    ap.add_argument("--limit", type=int, default=0, help="review only the first N pages (for a smoke run)")
    args = ap.parse_args()
    pages = fetch.pages()
    if args.limit:
        pages = pages[:args.limit]
    args.output.mkdir(parents=True, exist_ok=True)
    folded: dict[str, list[str]] = collections.defaultdict(list)
    for page in pages:
        folded[page.casefold()].append(page)
    collisions = {k: v for k, v in folded.items() if len(v) > 1}
    out = args.output / "pages.jsonl"
    summary = collections.Counter()
    started = time.time()
    with out.open("w", encoding="utf-8", newline="\n") as stream:
        jobs = [(page, str(args.site)) for page in pages]
        # Four workers keep memory bounded while making the independent page
        # reviews practical for the several thousand generated API pages.
        with ProcessPoolExecutor(max_workers=4) as pool:
          for page, rec in zip(pages, pool.map(review_one, jobs, chunksize=4)):
            if page.casefold() in collisions and rec["program_review"]["status"] == "missing":
                rec["program_review"]["checks"]["availability"]["case_collision"] = collisions[page.casefold()]
            summary[rec["program_review"]["status"]] += 1
            stream.write(json.dumps(rec, ensure_ascii=False, sort_keys=True) + "\n")
    report = {"generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "pages": len(pages), "elapsed_seconds": round(time.time() - started, 2), "program_status_counts": dict(summary), "case_collisions": collisions, "language_review": "All language_review entries require human review; signals are not a translation verdict.", "jsonl": str(out)}
    (args.output / "summary.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
