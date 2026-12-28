"""Fallback missing archive tutorial links to the official tutorial URL."""
import argparse
from pathlib import Path
from posixpath import dirname, normpath
from urllib.parse import urlsplit, urlunsplit

from lxml import html


ROOT = Path(__file__).resolve().parents[1]


def finalize(site):
    site = Path(site)
    changed = 0
    for path in sorted((site / 'docs').rglob('*.html')):
        rel = path.relative_to(site).as_posix()
        data = path.read_bytes()
        doc = html.fromstring(data, parser=html.HTMLParser(huge_tree=True))
        replacements = {}
        for element in doc.xpath('//*[@href or @src]'):
            for attr in ('href', 'src'):
                value = element.get(attr)
                if not value or value.startswith(('#', 'http:', 'https:', '//', 'data:', 'mailto:', 'javascript:')):
                    continue
                parts = urlsplit(value)
                link = parts.path
                if not link:
                    continue
                target = link.lstrip('/') if link.startswith('/') else normpath('/' + dirname(rel) + '/' + link).lstrip('/')
                if target.startswith('tutorials/') and not (site / target).is_file():
                    replacements[value] = urlunsplit(('https', 'docs.pytorch.org', '/' + target, parts.query, parts.fragment))
        if not replacements:
            continue
        text = data.decode('utf8')
        for old, new in replacements.items():
            for attr in ('href', 'src'):
                text = text.replace(f'{attr}="{old}"', f'{attr}="{new}"')
                text = text.replace(f"{attr}='{old}'", f"{attr}='{new}'")
        updated = text.encode('utf8')
        if updated != data:
            path.write_bytes(updated)
            changed += len(replacements)
    return changed


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--site', type=Path, default=ROOT / 'site')
    args = parser.parse_args(argv)
    count = finalize(args.site)
    print(f'pointed {count} missing archive tutorial links to the official site')


if __name__ == '__main__':
    main()
