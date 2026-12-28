"""Build a small, entirely local search page for the generated PyTorch docs.

Run this after the documentation has been copied to ``site/``::

    python scripts/search.py

The generated files are deliberately kept below ``site/`` so the resulting
directory can be opened by a file server without a Python service.
"""

from __future__ import annotations

import argparse
import gzip
import json
import re
import shutil
import unicodedata
from html.parser import HTMLParser
from pathlib import Path
from posixpath import relpath

from lxml import html
from fetch import INDEXES, ROOT, VERSION, docs_pages, pages
from site_path import archive_build, base_path, public_path
from theme import page_metadata


ASSET_DIR = ROOT / "assets/search"
UTILITY_PAGES = {"search.html", "community/wechat.html"}
MAX_PAGE_BYTES = 1 * 1024 * 1024


class _PageParser(HTMLParser):
    """Extract the useful, visible part of a Sphinx page without dependencies."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title: list[str] = []
        self.text: list[str] = []
        self.headings: list[str] = []
        self.codes: list[str] = []
        self._title_depth = 0
        self._article_depth = 0
        self._main_depth = 0
        self._heading_depth = 0
        self._code_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        attrs_map = dict(attrs)
        if tag == "title":
            self._title_depth += 1
        if tag == "main" or attrs_map.get("id") in {"main-content", "pytorch-article"}:
            self._main_depth += 1
        classes = set((attrs_map.get("class") or "").split())
        if tag == "article" or "bd-article" in classes:
            self._article_depth += 1
        if tag in {"h1", "h2", "h3", "h4"}:
            self._heading_depth += 1
        if tag in {"code", "pre", "dt"}:
            self._code_depth += 1

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag == "title" and self._title_depth:
            self._title_depth -= 1
        if tag == "main" and self._main_depth:
            self._main_depth -= 1
        if tag == "article" and self._article_depth:
            self._article_depth -= 1
        if tag in {"h1", "h2", "h3", "h4"} and self._heading_depth:
            self._heading_depth -= 1
        if tag in {"code", "pre", "dt"} and self._code_depth:
            self._code_depth -= 1

    def handle_data(self, data: str) -> None:
        if self.cdata_elem in ('script', 'style') or not data.strip():
            return
        if self._title_depth:
            self.title.append(data)
        # The article is what users search.  Falling back to main makes the
        # builder work with both the official theme and small test fixtures.
        if self._article_depth or (self._main_depth and not self.text):
            self.text.append(data)
        if self._heading_depth:
            self.headings.append(data)
        if self._code_depth:
            self.codes.append(data)


def _clean(parts: list[str]) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", " ".join(parts))).strip()


def _read_page(path: Path) -> tuple[str, str, list[str]]:
    raw = path.read_bytes()
    if path.suffix == ".gz":
        raw = gzip.decompress(raw)
    # Skip shared navigation and script bundles, not the end of long articles.
    article = raw.find(b"<article")
    if article >= 0:
        title = re.search(rb"<title>.*?</title>", raw[:article], re.S)
        raw = (title[0] if title else b"") + raw[article:raw.index(b"</article>",article)+10]
    parser = _PageParser()
    try:
        parser.feed(raw.decode("utf-8", "replace"))
    except Exception:
        return path.stem, "", []
    title = _clean(parser.title)
    title = re.sub(r"\s+[\u2012\u2013\u2014-]\s+PyTorch.*$", "", title, flags=re.I)
    body = _clean(parser.text[:200000])
    headings = [_clean([x]) for x in parser.headings]
    # Include code and definition names even when a malformed page caused the
    # article text collector to stop early.
    extra = _clean(parser.codes)
    if extra and extra not in body:
        body = f"{body} {extra}".strip()
    return title or path.stem, body, [x for x in headings if x]


def build_index(site: Path) -> tuple[Path, int]:
    """Build the compact document array consumed by search.js."""
    records: list[dict[str, object]] = []
    docs_prefix = base_path().strip('/')
    utility = {public_path(p) for p in UTILITY_PAGES}
    for path in sorted(site.rglob("*.html")):
        rel = path.relative_to(site).as_posix()
        if rel in utility:
            continue
        title, body, headings = _read_page(path)
        if not body and not title:
            continue
        records.append({"p": relpath(rel, docs_prefix), "t": title, "x": body, "h": headings})

    asset_dir = site / docs_prefix / "search_assets"
    asset_dir.mkdir(parents=True, exist_ok=True)
    index_path = asset_dir / "search-index.json"
    # UTF-8 is important here: Chinese text remains searchable when served as
    # a plain local file, and compact separators keep the download small.
    index_path.write_text(
        json.dumps(records, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    for name in ("search.js", "search.css"):
        shutil.copy2(ASSET_DIR / name, asset_dir / name)
    return index_path, len(records)


def _balanced_end(source: str, start: int, tag: str) -> int | None:
    """Return the end offset of a balanced HTML element."""
    token = re.compile(rf"<\s*(/?)\s*{re.escape(tag)}\b[^>]*>", re.I)
    depth = 0
    for match in token.finditer(source, start):
        if match.group(1):
            depth -= 1
            if depth == 0:
                return match.end()
        elif not match.group(0).rstrip().endswith("/>"):
            depth += 1
    return None


def _replace_main(template: str, body: str) -> str:
    main = re.search(r"<main\b[^>]*\bid=[\"']main-content[\"'][^>]*>", template, re.I)
    if not main:
        main = re.search(r"<main\b[^>]*>", template, re.I)
    if not main:
        raise ValueError("docs index.html has no <main> element")
    end = _balanced_end(template, main.start(), "main")
    if end is None:
        raise ValueError("docs index.html has an unclosed <main> element")
    return template[: main.start()] + body + template[end:]


def _remove_secondary(template: str) -> str:
    # The secondary TOC belongs to the page that supplied the template.  It
    # must not survive on search.html as a misleading "on this page" menu.
    marker = re.search(
        r"<(div|aside|section)\b[^>]*class=[\"'][^\"']*bd-sidebar-secondary[^\"']*[\"'][^>]*>",
        template,
        re.I,
    )
    if not marker:
        return template
    end = _balanced_end(template, marker.start(), marker.group(1))
    return template[: marker.start()] + template[end:] if end else template


def write_page(site: Path) -> Path:
    docs_root = site / base_path().strip('/')
    template_path = docs_root / "index.html"
    if not template_path.exists():
        raise FileNotFoundError(f"missing template: {template_path}")
    template = _remove_secondary(template_path.read_text(encoding="utf-8", errors="replace"))
    start, end = template.index("<head>"), template.index("</head>") + len("</head>")
    head = html.document_fromstring(template[start:end]).find("head")
    head.find("title").text = f"搜索 — PyTorch {VERSION} 中文文档"
    page_metadata(head, "search.html")
    for link in head.xpath('link[@rel="search"]'):
        head.remove(link)
    template = template[:start] + html.tostring(head, encoding="unicode") + template[end:]
    body = """<main id="main-content" class="bd-main" role="main">
  <div class="bd-content"><div class="bd-article-container">
    <article class="bd-article search-article">
      <h1>搜索 PyTorch 中文文档</h1>
      <form id="local-search-form" class="local-search-form" role="search">
        <label class="visually-hidden" for="local-search-input">搜索文档</label>
        <input id="local-search-input" name="q" type="search" autocomplete="off"
          placeholder="搜索中文正文、API 名或页面标题" aria-describedby="local-search-help" />
        <button type="submit">搜索</button>
      </form>
      <p id="local-search-help" class="local-search-help">按 Enter 搜索，Ctrl/⌘+K 聚焦，↑↓ 选择结果，Esc 清空。</p>
      <div id="local-search-status" class="local-search-status" role="status" aria-live="polite"></div>
      <div id="local-search-results" class="local-search-results"></div>
    </article>
  </div></div>
</main>"""
    page = _replace_main(template, body)
    assets = '<link rel="stylesheet" href="search_assets/search.css"><script defer src="search_assets/search.js"></script>'
    page, replaced = re.subn(r"</body>", assets + "</body>", page, count=1, flags=re.I)
    if not replaced:
        page += assets
    out = docs_root / "search.html"
    out.write_text(page, encoding="utf-8", newline="\n")
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build offline search for generated PyTorch docs")
    parser.add_argument("--site", type=Path, default=ROOT / "site", help="generated docs directory (default: site)")
    parser.add_argument("site_arg", nargs="?", type=Path, help="optional positional site directory")
    args = parser.parse_args(argv)
    site = (args.site_arg or args.site).resolve()
    if not site.is_dir():
        parser.error(f"site directory does not exist: {site}")
    actual = {path.relative_to(site).as_posix() for path in site.rglob("*.html")}
    source_pages = docs_pages() if archive_build() else pages()
    missing = sorted({public_path(p) for p in set(source_pages) | set(INDEXES)} - actual)
    if missing:
        parser.error(f"site is incomplete ({len(missing)} pages missing); run a full build first")
    index_path, count = build_index(site)
    page_path = write_page(site)
    print(f"indexed {count} pages -> {index_path}")
    print(f"wrote {page_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
