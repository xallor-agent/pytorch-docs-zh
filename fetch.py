"""Fetch one version of the official English documentation per cache directory."""
import concurrent.futures as cf
import gzip
from functools import lru_cache
from pathlib import Path
import re
import threading
import time
from urllib.parse import quote
import zlib

import requests

ROOT = Path(__file__).resolve().parent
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


@lru_cache(None)
def tutorials(version=VERSION):
    # Tutorials has no versioned URL. Only use the archived official pages for this release.
    root = ROOT / 'sources' / version
    return {p.relative_to(root).as_posix()[:-3]: p
            for p in (root / 'tutorials').rglob('*.html.gz')}


def inventory(data, version):
    if f'# Version: {version}'.encode() not in data[:180].splitlines():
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


def fetch(page, version):
    dest = cache('en', page, version)
    if dest.exists():
        return
    if not hasattr(local, 'session'):
        local.session = requests.Session()
    url = (TUTORIALS + quote(page.removeprefix('tutorials/'))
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
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix('.tmp')
    tmp.write_bytes(gzip.compress(r.content, compresslevel=2, mtime=0))
    tmp.replace(dest)


def download(version):
    if version != VERSION:
        # Never mistake the separate Tutorials inventory for deleted pages.
        for page in tutorials():
            fetch(page, version)
        tutorials.cache_clear()
    jobs = pages(version) + INDEXES
    with cf.ThreadPoolExecutor(max_workers=8) as pool:
        for i, _ in enumerate(pool.map(lambda p: fetch(p, version), jobs), 1):
            if i % 500 == 0:
                print(i, flush=True)
    print(f'{version}: {len(jobs)} pages ready')


if __name__ == '__main__':
    download(VERSION)
