"""Compare reviewed documentation with a pinned official release."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import gzip
import json
import re
import subprocess
from urllib.parse import quote

import requests

from fetch import (ROOT, VERSION, cache, download, fetch_html,
                   pages, read, tutorial_pages, tutorials)
from prose import SLOT, segment_key, template, units
from review import REV, article_hash, body, read_jsonl
from review_queue import current, records
from sources import ensure

BASELINE = REV / 'baseline.json.gz'
PLAN = ROOT / 'upgrade.json'
LOCK = ROOT / 'upstream.json'


def github(path):
    """Use gh's existing credentials locally and the scoped job token in CI."""
    return json.loads(subprocess.check_output(['gh', 'api', path], timeout=90))


def github_raw(path):
    return subprocess.check_output(['gh', 'api', '-H', 'Accept: application/vnd.github.raw', path], timeout=90)


def release(tag):
    if not re.fullmatch(r'v\d+\.\d+\.\d+', tag):
        raise ValueError(f'Expected a stable release tag, got {tag!r}')
    return tuple(map(int, tag[1:].split('.')))


def upstream():
    old = json.loads(LOCK.read_bytes())
    latest = github('repos/pytorch/pytorch/releases/latest')
    sha = github('repos/pytorch/tutorials/git/ref/heads/gh-pages')['object']['sha']
    if not re.fullmatch('[0-9a-f]{40}', sha):
        raise ValueError('Invalid tutorials commit')
    tag = old['release']
    if not latest['draft'] and not latest['prerelease'] and release(latest['tag_name']) > release(tag):
        tag = latest['tag_name']
    refs = dict(release=tag, tutorials_commit=sha)
    return old, refs


def target_refs(release=None, tutorials_commit=None):
    if release is None and tutorials_commit is None:
        return upstream()
    if not release or not tutorials_commit:
        raise ValueError('--release and --tutorials-commit must be provided together')
    if not re.fullmatch(r'v\d+\.\d+\.\d+', release):
        raise ValueError(f'Expected a stable release tag, got {release!r}')
    if not re.fullmatch('[0-9a-f]{40}', tutorials_commit):
        raise ValueError('Invalid tutorials commit')
    return json.loads(LOCK.read_bytes()), dict(release=release, tutorials_commit=tutorials_commit)


def update_id(refs):
    return refs['release'] + '-' + refs['tutorials_commit'][:16]


def check():
    old, refs = upstream()
    if refs != old:
        print(update_id(refs))


def published_tree(commit):
    result = github(f'repos/pytorch/tutorials/git/trees/{commit}?recursive=1')
    if result['truncated']:
        raise ValueError('Incomplete published tree; will not infer deletions')
    return {item['path']: item['sha'] for item in result['tree'] if item['type'] == 'blob'}


def refresh_tutorials(previous, refs, target_version):
    """Read the official published HTML at one immutable commit, not the moving branch."""
    sha = refs['tutorials_commit']
    root = ROOT / 'sources' / target_version / 'tutorials'
    manifest = github_raw(f'repos/pytorch/tutorials/contents/objects.inv?ref={sha}')
    target = tutorial_pages(manifest, target_version)
    after = published_tree(sha)
    before = {}
    if target_version == VERSION:
        before = after if sha == previous['tutorials_commit'] else published_tree(previous['tutorials_commit'])
    prior = tutorials() if target_version == VERSION else set()
    jobs = []
    for p in sorted(target):
        name = p.removeprefix('tutorials/')
        if name not in after:
            raise ValueError(f'Missing from published tree: {p}')
        if p not in prior or before.get(name) != after[name]:
            jobs.append(p)
    with ThreadPoolExecutor(6) as pool:
        blobs = list(pool.map(
            lambda p: github_raw(f'repos/pytorch/tutorials/contents/{quote(p.removeprefix("tutorials/"))}?ref={sha}'),
            jobs,
        ))
    for page, data in zip(jobs, blobs):
        if b'<article' not in data or b'lang="en"' not in data[:500]:
            raise ValueError(f'Not a {target_version} English page: {page}')
        from fetch import verify_version
        verify_version(page, target_version, data)
    # Validate the complete batch before touching the versioned snapshots.
    root.mkdir(parents=True, exist_ok=True)
    (root / 'objects.inv').write_bytes(manifest)
    for p, raw in zip(jobs, blobs):
        dest = cache('en', p, target_version)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(gzip.compress(raw, compresslevel=2, mtime=0))
    for p in prior - target:
        cache('en', p, target_version).unlink(missing_ok=True)
    tutorials.cache_clear()
    return target, jobs


def segments(raw):
    """Only index a node's own words. Preserve exact inline values and API context."""
    for n in units(body(raw)):
        if not re.search('[A-Za-z]', SLOT.sub('', template(n))):
            continue
        section = next((a.get('id') for a in (n, *n.iterancestors()) if a.get('id')), '')
        # Sphinx places an API's id on the signature preceding its description.
        dd = next(n.iterancestors('dd'), None)
        if dd is not None:
            sig = dd.getprevious()
            if sig is not None and sig.get('id'):
                section = sig.get('id')
        yield section, segment_key(n)


def raw_pair(page):
    return read('en', page), (ROOT / 'site' / page).read_bytes()


def snapshot():
    decisions = records()
    reports = {r['page']: r for r in read_jsonl(REV / 'pages.jsonl')}
    data = {}
    for p in pages():
        en, zh = raw_pair(p)
        source, target = article_hash(en), article_hash(zh)
        record = decisions.get(p)
        report = reports[p]
        if (not current(record, source, target) or record['decision'] != 'pass'
                or report['program_review']['status'] != 'pass'
                or report['source']['sha256'] != source or report['target']['sha256'] != target):
            raise ValueError(f'Not reviewed at current revision: {p}')
        data[p] = dict(en=source, zh=target, segments=list(segments(en)),
                       reviewer=record.get('previous_reviewer', record['reviewer']), comment=record['comment'])
    raw = json.dumps(dict(version=VERSION, pages=data), ensure_ascii=False, separators=(',', ':')).encode()
    tmp = BASELINE.with_suffix('.tmp')
    tmp.write_bytes(gzip.compress(raw, compresslevel=6, mtime=0))
    # Preserve one verified result per page instead of accumulating CI batches.
    peer = REV / 'peer'
    for name, tutorial in [('docs', False), ('tutorials', True)]:
        selected = {p: decisions[p] for p in sorted(data) if p.startswith('tutorials/') == tutorial}
        save_json(peer / (name + '.json'), selected)
    for batch in ('inherited.json', 'cloud.json'):
        (peer / batch).unlink(missing_ok=True)
    tmp.replace(BASELINE)
    print(f'{VERSION}: {len(data)} reviewed pages, {BASELINE.stat().st_size} bytes')


def baseline():
    return json.loads(gzip.decompress(BASELINE.read_bytes()))


def difference(old, raw):
    if old and old['en'] == article_hash(raw):
        return None
    prior = Counter(map(tuple, old['segments'])) if old else Counter()
    now = Counter(segments(raw))
    return dict(kind='changed' if old else 'added', en=article_hash(raw),
                translate=list(now - prior), removed=list(prior - now))


def save_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf8', newline='\n')


def prepare(update, release=None, tutorials_commit=None):
    old = baseline()
    previous, refs = target_refs(release, tutorials_commit)
    if old['version'] != VERSION or previous == refs or update_id(refs) != update:
        raise ValueError('Upstream or baseline changed. Run check again.')
    version = refs['release'][1:].rsplit('.', 1)[0]
    branch = subprocess.check_output(['git', 'branch', '--show-current'], cwd=ROOT, text=True).strip()
    if branch not in ('codex/upgrade-' + update, 'release/' + version):
        raise ValueError(f'Use a separate worktree on codex/upgrade-{update} or release/{version}')
    if subprocess.check_output(['git', 'status', '--porcelain'], cwd=ROOT):
        raise ValueError('Prepare requires a clean worktree')
    target, jobs = refresh_tutorials(previous, refs, version)
    if refs['release'] != previous['release']:
        download(version, refresh=version == VERSION)
        target = pages(version)
        jobs = target
    else:
        target = target | {p for p in old['pages'] if not p.startswith('tutorials/')}
    removed = sorted(set(old['pages']) - set(target))
    changes = {}
    for page in jobs:
        diff = difference(old['pages'].get(page), read('en', page, version))
        if diff is not None:
            changes[page] = diff
    # Do not carry stale translations into newly added or moved contexts.
    affected = set(removed) | changes.keys()
    for path in (ROOT / 'translations/pages').glob('*.json'):
        data = json.loads(path.read_text('utf8'))
        if data.keys().isdisjoint(affected):
            continue
        for p in removed:
            data.pop(p, None)
        for p in data.keys() & changes.keys():
            if changes[p]['kind'] == 'added':
                data[p] = {}
            else:
                for _, key in changes[p]['translate'] + changes[p]['removed']:
                    data[p].pop(key, None)
        save_json(path, data)
    for p in removed:
        output = (ROOT / 'site' / p).resolve()
        if not output.is_relative_to((ROOT / 'site').resolve()) or output.suffix != '.html':
            raise ValueError(p)
        output.unlink(missing_ok=True)
    added = len(set(target) - set(old['pages']))
    summary = dict(unchanged=len(target) - len(changes), added=added,
                   changed=len(changes) - added, deleted=len(removed),
                   segments=sum(len(d['translate']) for d in changes.values()))
    save_json(LOCK, refs)
    save_json(PLAN, dict(base=VERSION, target=version, upstream=refs, summary=summary, deleted=removed, pages=changes))
    (ROOT / 'VERSION').write_bytes((version + '\n').encode())
    print(json.dumps(summary))


def inherit():
    """Carry explicit review evidence only when BOTH article byte streams match."""
    old = baseline()
    plan = json.loads(PLAN.read_text('utf8'))
    if (plan['base'], plan['target']) != (old['version'], VERSION):
        raise ValueError('Wrong baseline or target')
    inherited = {}
    target = pages()
    if set(target) != (set(old['pages']) - set(plan['deleted'])) | set(plan['pages']):
        raise ValueError('Inventory changed since preparation')
    for p in target:
        previous = old['pages'].get(p)
        en, zh = raw_pair(p)
        if article_hash(en) != plan['pages'].get(p, previous)['en']:
            raise ValueError(f'Official article changed since preparation: {p}')
        if p not in plan['pages'] and article_hash(zh) == previous['zh']:
            inherited[p] = dict(decision='pass', source_sha256=previous['en'], target_sha256=previous['zh'],
                                comment=previous['comment'], inherited_from=old['version'],
                                previous_reviewer=previous['reviewer'])
    save_json(REV / 'peer' / 'inherited.json', inherited)
    print(f'{len(inherited)} identical articles with prior review evidence')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    commands = ap.add_subparsers(dest='action', required=True)
    for action in ('snapshot', 'inherit'):
        commands.add_parser(action)
    commands.add_parser('check')
    prepare_parser = commands.add_parser('prepare')
    prepare_parser.add_argument('update')
    prepare_parser.add_argument('--release')
    prepare_parser.add_argument('--tutorials-commit')
    args = ap.parse_args()
    if args.action != 'check':
        ensure(VERSION)
    if args.action == 'prepare':
        prepare(args.update, args.release, args.tutorials_commit)
    elif args.action == 'check':
        check()
    else:
        {'snapshot': snapshot, 'inherit': inherit}[args.action]()


if __name__ == '__main__':
    main()
