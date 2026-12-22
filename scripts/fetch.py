"""Fetch one version of the official English documentation per cache directory."""
import concurrent.futures as cf
import gzip
from functools import lru_cache
from pathlib import Path
import re
import threading
import time
from urllib.parse import quote, urlsplit
import zlib

import requests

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


def tutorial_path(url):
    """Return the inventory path for a tutorial URL, including legacy host/extension forms."""
    ref = urlsplit(url)
    if ref.hostname not in ('docs.pytorch.org', 'pytorch.org'):
        return None
    path = ref.path.lstrip('/')
    if path.rstrip('/') == 'tutorials':
        return 'tutorials/index.html' if 'tutorials/index.html' in tutorials() else None
    if path.startswith('tutorials/'):
        if path in tutorials():
            return path
        if path + '.html' in tutorials():
            return path + '.html'


@lru_cache(None)
def tutorials(version=VERSION):
    # Tutorials publishes its own Sphinx inventory at a rolling URL.
    path = ROOT / 'sources' / version / 'tutorials' / 'objects.inv'
    if not path.exists():
        response = requests.get(TUTORIALS + 'objects.inv', timeout=30)
        response.raise_for_status()
        names = tutorial_pages(response.content, version)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(response.content)
    else:
        names = tutorial_pages(path.read_bytes(), version)
    return names


def tutorial_pages(data, version):
    names = inventory(data, version, tutorial=True)
    return frozenset('tutorials/' + name for name in names + ['404.html', 'genindex.html'])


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
    url = base_url(version)
    path = ROOT / '.cache' / version / 'objects.inv'
    if not path.is_file():
        response = requests.get(url + 'objects.inv', timeout=30)
        response.raise_for_status()
        inventory(response.content, version)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(response.content)
    return sorted(inventory(path.read_bytes(), version) + list(tutorials(version)))


def cache(lang, p, version=VERSION):
    if lang != 'en':
        raise ValueError('Only official English source is supported')
    if p.startswith('tutorials/'):
        return ROOT / 'sources' / version / (p + '.gz')
    return ROOT / '.cache' / version / lang / (p + '.gz')


def verify_version(p, version, data):
    if p.startswith('tutorials/') and f'PyTorch Tutorials {version}.'.encode() not in data.partition(b'</title>')[0]:
        raise ValueError(f'Wrong tutorial version: {p}')


def read(lang, p, version=VERSION):
    data = gzip.decompress(cache(lang, p, version).read_bytes())
    verify_version(p, version, data)
    return data


def fetch_html(page, version, tutorial_base=TUTORIALS):
    if not hasattr(local, 'session'):
        local.session = requests.Session()
    url = (tutorial_base + quote(page.removeprefix('tutorials/'))
           if page.startswith('tutorials/') else base_url(version) + quote(page))
    for i in range(3):
        try:
            r = local.session.get(url, timeout=30)
            r.raise_for_status()
            break
        except requests.RequestException as exc:
            if i == 2:
                raise
            time.sleep(20 if getattr(exc.response, 'status_code', None) == 429 else 2 + i)
    if r.url != url or b'<article' not in r.content or b'lang="en"' not in r.content[:500]:
        raise ValueError(f'Not a {version} English page: {r.url}')
    verify_version(page, version, r.content)
    return r.content


def fetch(page, version):
    dest = cache('en', page, version)
    if dest.exists():
        return
    data = fetch_html(page, version)
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix('.tmp')
    tmp.write_bytes(gzip.compress(data, compresslevel=2, mtime=0))
    tmp.replace(dest)


def download(version):
    jobs = pages(version) + INDEXES
    with cf.ThreadPoolExecutor(max_workers=8) as pool:
        for i, _ in enumerate(pool.map(lambda p: fetch(p, version), jobs), 1):
            if i % 500 == 0:
                print(i, flush=True)
    print(f'{version}: {len(jobs)} pages ready')


if __name__ == '__main__':
    download(VERSION)
