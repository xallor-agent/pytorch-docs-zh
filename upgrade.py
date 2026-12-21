"""Compare reviewed documentation with a pinned official release."""
import argparse
from collections import Counter
import gzip
import json
import re
import subprocess

import requests

from fetch import ROOT, VERSION, base_url, download, inventory, pages, read, version_tuple
from prose import SLOT, segment_key, template, units
from review import REV, body, digest
from review_queue import current, records

BASELINE = REV / 'baseline.json.gz'
PLAN = ROOT / 'upgrade.json'


def candidate(releases, versions, installed):
    stable = set()
    for release in releases:
        tag = re.fullmatch(r'v(\d+\.\d+)\.\d+', release['tag_name'])
        if tag and not release['draft'] and not release['prerelease']:
            stable.add(tag[1])
    return max((v['version'] for v in versions
                if v['version'] in stable and 'unstable' not in v['name'].lower()
                and version_tuple(v['version']) > version_tuple(installed)
                and v['url'].rstrip('/') == base_url(v['version']).rstrip('/')),
               key=version_tuple, default=None)


def check():
    def get(url):
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        return response

    version = candidate(get('https://api.github.com/repos/pytorch/pytorch/releases?per_page=100').json(),
                        get('https://docs.pytorch.org/docs/pytorch-versions.json').json(), VERSION)
    if version:
        inventory(get(base_url(version) + 'objects.inv').content, version)
        print(version)


def article_hash(raw):
    start = raw.index(b'<article')
    return digest(raw[start:raw.index(b'</article>', start) + len(b'</article>')])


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
    reports = {r['page']: r for r in map(json.loads, (REV / 'pages.jsonl').open(encoding='utf8'))}
    data = {}
    for p in pages():
        en, zh = raw_pair(p)
        source, target = digest(en), digest(zh)
        record = decisions.get(p)
        report = reports[p]
        if (not current(record, source, target) or record['decision'] != 'pass'
                or report['program_review']['status'] != 'pass'
                or report['source']['sha256'] != source or report['target']['sha256'] != target):
            raise ValueError(f'Not reviewed at current revision: {p}')
        data[p] = dict(en=article_hash(en), zh=article_hash(zh), segments=list(segments(en)),
                       reviewer=record.get('previous_reviewer', record['reviewer']), comment=record['comment'])
    raw = json.dumps(dict(version=VERSION, pages=data), ensure_ascii=False, separators=(',', ':')).encode()
    tmp = BASELINE.with_suffix('.tmp')
    tmp.write_bytes(gzip.compress(raw, compresslevel=6, mtime=0))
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


def prepare(version):
    old = baseline()
    if old['version'] != VERSION or version_tuple(version) <= version_tuple(VERSION):
        raise ValueError('Start from a reviewed baseline and select a newer major.minor')
    branch = subprocess.check_output(['git', 'branch', '--show-current'], cwd=ROOT, text=True).strip()
    if branch != 'codex/upgrade-' + version:
        raise ValueError(f'Use a separate worktree on codex/upgrade-{version}')
    if subprocess.check_output(['git', 'status', '--porcelain'], cwd=ROOT):
        raise ValueError('Prepare requires a clean worktree')
    download(version)
    target = pages(version)
    removed = sorted(set(old['pages']) - set(target))
    changes = {}
    for page in target:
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
    save_json(PLAN, dict(base=VERSION, target=version, summary=summary, deleted=removed, pages=changes))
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
            inherited[p] = dict(decision='pass', source_sha256=digest(en), target_sha256=digest(zh),
                                comment=previous['comment'], inherited_from=old['version'],
                                previous_reviewer=previous['reviewer'])
    save_json(REV / 'peer' / 'inherited.json', inherited)
    print(f'{len(inherited)} identical articles with prior review evidence')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    commands = ap.add_subparsers(dest='action', required=True)
    for action in ('snapshot', 'check', 'inherit'):
        commands.add_parser(action)
    commands.add_parser('prepare').add_argument('version')
    args = ap.parse_args()
    if args.action == 'prepare':
        prepare(args.version)
    else:
        {'check': check, 'snapshot': snapshot, 'inherit': inherit}[args.action]()


if __name__ == '__main__':
    main()
