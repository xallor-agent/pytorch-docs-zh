"""Read versioned official snapshots. Only explicit imports contact upstream."""
import concurrent.futures as cf
import gzip
from functools import lru_cache
import json
from pathlib import Path
import re
import threading
import time
from urllib.parse import quote, unquote, urlsplit
import zlib

import requests

from site_path import page_relative, public_url_path

ROOT = Path(__file__).resolve().parents[1]
VERSION = (ROOT / 'VERSION').read_text().strip()
INDEXES = ['genindex.html', 'py-modindex.html']
local = threading.local()


def version_tuple(version):
    if not re.fullmatch(r'[0-9]+\.[0-9]+', version):
        raise ValueError(f'Expected major.minor, got {version!r}')
    return tuple(map(int, version.split('.')))


def base_url(version):
    version_tuple(version)
    return f'https://docs.pytorch.org/docs/{version}/'


BASE = base_url(VERSION)
TUTORIALS = 'https://docs.pytorch.org/tutorials/'
CPPDOCS = 'https://docs.pytorch.org/cppdocs/'
OFFICIAL_HOSTS = ('docs.pytorch.org', 'pytorch.org')


def tutorial_path(url):
    """Return the inventory path for a tutorial URL, including legacy host/extension forms."""
    ref = urlsplit(url)
    if ref.hostname not in OFFICIAL_HOSTS:
        return None
    path = unquote(ref.path).lstrip('/')
    if path.rstrip('/') == 'tutorials':
        return 'tutorials/index.html' if 'tutorials/index.html' in tutorials() else None
    if path.startswith('tutorials/'):
        if path in tutorials():
            return path
        if path + '.html' in tutorials():
            return path + '.html'


def cppdocs_path(url):
    """Return the mirrored cppdocs inventory path for an official C++ API URL."""
    ref = urlsplit(url)
    if ref.hostname not in OFFICIAL_HOSTS:
        return None
    path = unquote(ref.path)
    if path.rstrip('/') == '/cppdocs':
        candidate = 'index.html'
    elif path.startswith('/cppdocs/'):
        rel = path[len('/cppdocs/'):]
        candidate = rel + 'index.html' if not rel or rel.endswith('/') else rel
    else:
        return None
    dest = 'cppdocs/' + candidate
    known = cppdocs_pages()
    if dest in known:
        return dest
    if not candidate.endswith('.html'):
        directory = 'cppdocs/' + candidate.rstrip('/') + '/index.html'
        if directory in known:
            return directory
    return None


@lru_cache(None)
def tutorials(version=VERSION):
    path = ROOT / 'sources' / version / 'tutorials' / 'objects.inv'
    return tutorial_pages(path.read_bytes(), version)


def local_target(url):
    """Return the local inventory path for an official docs/tutorials/cppdocs URL."""
    if dest := tutorial_path(url):
        return dest
    if dest := cppdocs_path(url):
        return dest
    ref = urlsplit(url)
    if ref.scheme not in ('', 'http', 'https') or ref.hostname not in OFFICIAL_HOSTS:
        return None
    path = ref.path
    if path.rstrip('/') in ('/docs/stable', f'/docs/{VERSION}'):
        candidate = 'index.html'
    elif path.startswith('/docs/stable/'):
        candidate = unquote(path[len('/docs/stable/'):])
    elif path.startswith(f'/docs/{VERSION}/'):
        candidate = unquote(path[len(f'/docs/{VERSION}/'):])
    else:
        return None
    return candidate if candidate in docs_pages() else None


def local_href(url, dest, page='index.html'):
    """Keep query and fragment while linking to a mirrored page relative to this page."""
    return urlsplit(url)._replace(scheme='', netloc='', path=page_relative(page, dest)).geturl()


def local_base(url):
    """Map an official index URL used as <base href> to its local directory."""
    dest = local_target(url)
    if not dest or not (dest == 'index.html' or dest.endswith('/index.html')):
        return None
    return public_url_path(dest[:-len('index.html')])


@lru_cache(None)
def docs_pages(version=VERSION):
    path = ROOT / 'sources' / version / 'objects.inv'
    return frozenset(inventory(path.read_bytes(), version))


def tutorial_pages(data, version):
    names = inventory(data, version, tutorial=True)
    return frozenset('tutorials/' + name for name in names + ['404.html', 'genindex.html'])


def cppdocs_inventory(data):
    text = data.decode('utf8') if isinstance(data, bytes) else data
    match = re.search(r'Search\.setIndex\((.*)\);?\s*$', text, re.S)
    if not match:
        raise ValueError('Invalid cppdocs search index')
    data = json.loads(match.group(1))
    names = data.get('docnames')
    if not isinstance(names, list) or 'index' not in names:
        raise ValueError('Invalid cppdocs page inventory')
    for name in names:
        if (not isinstance(name, str) or not re.fullmatch(r'[\w./-]+', name) or
                name.startswith('/') or '..' in name.split('/')):
            raise ValueError(f'Invalid cppdocs page: {name!r}')
    return tuple(names)


@lru_cache(None)
def cppdocs_pages(version=VERSION):
    root = ROOT / 'sources' / version / 'cppdocs'
    index = root / 'searchindex.js'
    if not index.is_file():
        return frozenset()
    pages = []
    for name in cppdocs_inventory(index.read_text(encoding='utf8')):
        if not (root / (name + '.html.gz')).is_file():
            raise FileNotFoundError(f'Missing cppdocs source page: {name}.html')
        pages.append('cppdocs/' + name + '.html')
    return frozenset(pages)


def cppdocs_indexes(version=VERSION):
    root = ROOT / 'sources' / version / 'cppdocs'
    return ['cppdocs/genindex.html'] if (root / 'genindex.html.gz').is_file() else []


def inventory(data, version, tutorial=False):
    header = data[:180].splitlines()
    if tutorial:
        if (b'# Project: PyTorch Tutorials' not in header or
                not any(line.startswith(f'# Version: v{version}.'.encode()) for line in header)):
            raise ValueError(f'Expected PyTorch Tutorials {version} inventory')
    elif f'# Version: {version}'.encode() not in header:
        raise ValueError(f'Expected PyTorch {version} inventory')
    text = zlib.decompress(data.split(b'\n', 4)[-1]).decode()
    names = sorted(set(re.findall(r' std:doc -1 (\S+\.html) ', text)))
    if 'index.html' not in names or any(
        not re.fullmatch(r'[\w./-]+\.html', p) or p.startswith('/') or '..' in p.split('/')
        for p in names
    ):
        raise ValueError('Invalid documentation inventory')
    return names


def pages(version=VERSION):
    return sorted(docs_pages(version) | tutorials(version) | cppdocs_pages(version))


def cache(lang, p, version=VERSION):
    if lang != 'en':
        raise ValueError('Only official English source is supported')
    if p.startswith(('tutorials/', 'cppdocs/')):
        return ROOT / 'sources' / version / (p + '.gz')
    return ROOT / 'sources' / version / lang / (p + '.gz')


def verify_version(p, version, data):
    if p.startswith('tutorials/') and f'PyTorch Tutorials {version}.'.encode() not in data.partition(b'</title>')[0]:
        raise ValueError(f'Wrong tutorial version: {p}')
    if p.startswith('cppdocs/') and not re.search(rb'<meta[^>]+name="llm:version"[^>]+content="main"', data[:20000]):
        raise ValueError(f'Wrong cppdocs version: {p}')


def read(lang, p, version=VERSION):
    data = gzip.decompress(cache(lang, p, version).read_bytes())
    verify_version(p, version, data)
    return data


def get_page(url):
    if not hasattr(local, 'session'):
        local.session = requests.Session()
    for i in range(3):
        try:
            r = local.session.get(url, timeout=30)
            r.raise_for_status()
            break
        except requests.RequestException as exc:
            if i == 2:
                raise
            time.sleep(20 if getattr(exc.response, 'status_code', None) == 429 else 2 + i)
    return r


def fetch_html(page, version, tutorial_base=TUTORIALS):
    url = (tutorial_base + quote(page.removeprefix('tutorials/'))
           if page.startswith('tutorials/') else base_url(version) + quote(page))
    r = get_page(url)
    if r.url != url or b'<article' not in r.content or b'lang="en"' not in r.content[:500]:
        raise ValueError(f'Not a {version} English page: {r.url}')
    verify_version(page, version, r.content)
    return r.content


def fetch(page, version, refresh=False):
    dest = cache('en', page, version)
    if dest.exists() and not refresh:
        return
    data = fetch_html(page, version)
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix('.tmp')
    tmp.write_bytes(gzip.compress(data, compresslevel=2, mtime=0))
    tmp.replace(dest)


def download(version, refresh=False):
    root = ROOT / 'sources' / version
    for url, path, tutorial in [(base_url(version), root / 'objects.inv', False),
                                (TUTORIALS, root / 'tutorials' / 'objects.inv', True)]:
        if not path.exists() or (refresh and not tutorial):
            response = requests.get(url + 'objects.inv', timeout=30)
            response.raise_for_status()
            inventory(response.content, version, tutorial)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(response.content)
    jobs = sorted(docs_pages(version) | tutorials(version)) + INDEXES
    with cf.ThreadPoolExecutor(max_workers=8) as pool:
        for i, _ in enumerate(pool.map(lambda p: fetch(p, version, refresh and p not in tutorials(version)), jobs), 1):
            if i % 500 == 0:
                print(i, flush=True)
    print(f'{version}: {len(jobs)} pages ready')


if __name__ == '__main__':
    download(VERSION)
