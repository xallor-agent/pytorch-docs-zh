"""Validate the committed offline site without downloading a newer English release."""
import json

from fetch import INDEXES, ROOT, VERSION
from review import REV, digest, read_jsonl
from review_queue import current, records
from upgrade import article_hash, baseline


def verify():
    site = ROOT / 'site'
    accepted = baseline()
    reports = {r['page']: r for r in read_jsonl(REV / 'pages.jsonl')}
    reviews = records()
    pages = set(accepted['pages'])
    if not pages or accepted['version'] != VERSION or set(reports) != pages:
        raise ValueError('Missing or outdated baseline')
    files = list(site.rglob('*'))
    if any(f.is_symlink() for f in files):
        raise ValueError('Unexpected symlink in site')
    actual = {f.relative_to(site).as_posix() for f in files if f.suffix == '.html'}
    if actual != pages | set(INDEXES) | {'search.html'}:
        raise ValueError('HTML inventory does not match the reviewed site')
    index = json.loads((site / 'search_assets/search-index.json').read_bytes())
    if {row['p'] for row in index} != actual - {'search.html'}:
        raise ValueError('Search index does not match HTML inventory')
    for page in sorted(pages):
        data = (site / page).read_bytes()
        report, review = reports[page], reviews.get(page)
        if (not current(review, report['source']['sha256'], digest(data))
                or report['target']['sha256'] != review['target_sha256']
                or review['decision'] != 'pass' or report['program_review']['status'] != 'pass'
                or accepted['pages'][page]['zh'] != article_hash(data)):
            raise ValueError(f'Not reviewed at this revision: {page}')
    print(f'PyTorch {VERSION}: {len(pages)} accepted pages, {len(index)} search entries')


if __name__ == '__main__':
    verify()
