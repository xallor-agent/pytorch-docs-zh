"""Maintain the published version manifest and archived site layout."""
import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / 'versions.json'
VERSION_FILE = ROOT / 'VERSION'
SITE_HOST = 'pytorch.xallor.com'


def current_version():
    return VERSION_FILE.read_text(encoding='utf8').strip()


def validate(entries):
    if not isinstance(entries, list) or not entries:
        raise ValueError('versions.json must be a non-empty list')
    seen = set()
    roots = []
    for entry in entries:
        if not isinstance(entry, dict):
            raise ValueError('Each version entry must be an object')
        if not isinstance(entry.get('path'), str):
            raise ValueError('Missing version field: path')
        for key in ('name', 'version', 'url', 'ref'):
            if not isinstance(entry.get(key), str) or not entry[key].strip():
                raise ValueError(f'Missing version field: {key}')
        version = entry['version']
        if not re.fullmatch(r'\d+\.\d+', version):
            raise ValueError(f'Invalid version: {version!r}')
        if version in seen:
            raise ValueError(f'Duplicate version: {version}')
        seen.add(version)
        path = entry['path']
        if path and path != version + '/':
            raise ValueError(f'Archive path must be {version}/: {path!r}')
        if path and not re.fullmatch(r'[0-9a-f]{40}', entry['ref']):
            raise ValueError(f'Archive ref must be a full commit SHA: {entry["ref"]!r}')
        if not path:
            roots.append(entry)
        url = entry['url']
        parts = urlsplit(url)
        if parts.scheme != 'https' or parts.netloc.lower() != SITE_HOST or parts.username or parts.password or parts.query or parts.fragment:
            raise ValueError(f'Version URL must use https://{SITE_HOST}: {url!r}')
        if parts.path != '/' + path:
            raise ValueError(f'Version URL path must be /{path}: {url!r}')
    if len(roots) != 1:
        raise ValueError('Exactly one root version is required')
    preferred = []
    for entry in entries:
        value = entry.get('preferred', False)
        if not isinstance(value, bool):
            raise ValueError('preferred must be a boolean')
        if value:
            preferred.append(entry)
    if len(preferred) != 1 or preferred[0] is not roots[0]:
        raise ValueError('The root version must be the only preferred version')
    return entries


def load(path=CONFIG):
    return validate(json.loads(Path(path).read_text(encoding='utf8')))


def public_manifest(entries):
    result = []
    for entry in entries:
        item = {'name': entry['name'], 'version': entry['version'], 'url': entry['url']}
        if entry.get('preferred'):
            item['preferred'] = True
        result.append(item)
    return result


def archives(entries):
    return [entry for entry in entries if entry['path']]


def check_current(entries, version):
    root = next(entry for entry in entries if not entry['path'])
    if root['version'] != version:
        raise ValueError(f'Root version mismatch: versions.json has {root["version"]}, VERSION has {version}')
    if not root.get('preferred'):
        raise ValueError('Root version must be preferred')


def version_dir(site, entry):
    site = Path(site)
    return site if not entry['path'] else site / entry['path'].rstrip('/')


def verify_layout(entries, site, version):
    check_current(entries, version)
    site = Path(site)
    for entry in entries:
        directory = version_dir(site, entry)
        for required in ('index.html', 'tutorials/index.html', 'search.html'):
            if not (directory / required).is_file():
                raise ValueError(f'Missing {entry["version"]} file: {directory / required}')
        index = (directory / 'index.html').read_text(encoding='utf8')
        match = re.search(r"DOCUMENTATION_OPTIONS\.theme_switcher_version_match\s*=\s*'([^']+)';", index)
        if not match or match.group(1) != entry['version']:
            raise ValueError(f'Version switcher mismatch in {directory / "index.html"}')
        manifest = re.search(r"DOCUMENTATION_OPTIONS\.theme_switcher_json_url\s*=\s*'([^']+)';", index)
        if not manifest or manifest.group(1) != '/versions.json':
            raise ValueError(f'Missing local version manifest reference in {directory / "index.html"}')


def write_manifest(entries, site, version):
    verify_layout(entries, site, version)
    payload = json.dumps(public_manifest(entries), ensure_ascii=False, indent=2) + '\n'
    (Path(site) / 'versions.json').write_text(payload, encoding='utf8', newline='\n')


def verify_manifest(entries, site, version):
    verify_layout(entries, site, version)
    actual = json.loads((Path(site) / 'versions.json').read_text(encoding='utf8'))
    if actual != public_manifest(entries):
        raise ValueError('Published versions.json does not match versions.json config')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='action', required=True)
    commands.add_parser('check-current')
    commands.add_parser('list-archives')
    for name in ('manifest', 'verify'):
        command = commands.add_parser(name)
        command.add_argument('--site', type=Path, default=ROOT / 'site')
    args = parser.parse_args(argv)
    entries = load()
    version = current_version()
    if args.action == 'check-current':
        check_current(entries, version)
    elif args.action == 'list-archives':
        for entry in archives(entries):
            print(f"{entry['ref']}\t{entry['path']}\t{entry['version']}")
    elif args.action == 'manifest':
        write_manifest(entries, args.site, version)
    else:
        verify_manifest(entries, args.site, version)


if __name__ == '__main__':
    main()
