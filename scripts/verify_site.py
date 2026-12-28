"""Validate the generated site against the versioned sources and accepted articles."""
import json
from xml.etree import ElementTree as ET

from fetch import INDEXES, ROOT, VERSION, pages as source_pages, read
from review import REV, article_hash, read_jsonl
from review_queue import current, records
from search import UTILITY_PAGES
from sources import ensure
from site_path import base_path
from theme import SITE_URL, indexable_url
from upgrade import baseline


def verify():
    site = ROOT / 'site'
    accepted = baseline()
    reports = {r['page']: r for r in read_jsonl(REV / 'pages.jsonl')}
    reviews = records()
    pages = set(source_pages())
    if not pages or accepted['version'] != VERSION or set(reports) != pages or set(accepted['pages']) != pages:
        raise ValueError('Missing or outdated baseline')
    files = list(site.rglob('*'))
    if any(f.is_symlink() for f in files):
        raise ValueError('Unexpected symlink in site')
    actual = {f.relative_to(site).as_posix() for f in files if f.suffix == '.html'}
    if actual != pages | set(INDEXES) | UTILITY_PAGES:
        raise ValueError('HTML inventory does not match the reviewed site')
    index = json.loads((site / 'search_assets/search-index.json').read_bytes())
    if {row['p'] for row in index} != actual - UTILITY_PAGES:
        raise ValueError('Search index does not match HTML inventory')
    urls = set()
    for page in sorted(actual):
        data = (site / page).read_bytes()
        if url := indexable_url(page, data):
            urls.add(url)
        if page not in pages:
            continue
        report, review = reports[page], reviews.get(page)
        en, zh = article_hash(read('en', page)), article_hash(data)
        if (not current(review, en, zh) or review['decision'] != 'pass'
                or report['source']['sha256'] != en or report['target']['sha256'] != zh
                or report['program_review']['status'] != 'pass'
                or accepted['pages'][page]['en'] != en or accepted['pages'][page]['zh'] != zh):
            raise ValueError(f'Not reviewed at this revision: {page}')
    locations = ET.parse(site / 'sitemap.xml').findall('{*}url/{*}loc')
    if sorted(loc.text for loc in locations) != sorted(urls):
        raise ValueError('Sitemap does not match indexable Chinese pages')
    sitemap_line = f'Sitemap: {SITE_URL}{base_path().lstrip("/")}sitemap.xml'
    if sitemap_line not in (site / 'robots.txt').read_text('utf8').splitlines():
        raise ValueError('Missing sitemap in robots.txt')
    print(f'PyTorch {VERSION}: {len(pages)} accepted pages, {len(index)} search entries, {len(urls)} sitemap URLs')


if __name__ == '__main__':
    ensure(VERSION)
    verify()
