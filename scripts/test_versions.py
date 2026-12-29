"""Tests for version manifest validation and multi-version site layout."""
import json
import tempfile
import unittest
from pathlib import Path

import versions


SHA = '02f5057fcbb9f7d85605bac0f16386305cbef2bc'


def entries():
    return [
        {'name': 'current', 'version': '2.16', 'url': 'https://pytorch.xallor.com/docs/2.16/',
         'preferred': True, 'ref': 'main', 'path': 'docs/2.16/'},
        {'name': 'old', 'version': '2.15', 'url': 'https://pytorch.xallor.com/docs/2.15/',
         'ref': SHA, 'path': 'docs/2.15/'},
    ]


def write_page(site, version, match=None):
    directory = site / 'docs' / version
    directory.mkdir(parents=True, exist_ok=True)
    (directory / 'index.html').write_text(
        f"DOCUMENTATION_OPTIONS.theme_switcher_json_url = '/versions.json';\n"
        f"DOCUMENTATION_OPTIONS.theme_switcher_version_match = '{match or version}';\n",
        encoding='utf8',
    )
    (directory / 'search.html').write_text('search', encoding='utf8')
    (directory / 'sitemap.xml').write_text('<urlset/>', encoding='utf8')
    (directory / 'search_assets').mkdir(exist_ok=True)
    (directory / 'search_assets' / 'search-index.json').write_text('[]', encoding='utf8')
    tutorials = site / 'tutorials'
    tutorials.mkdir(exist_ok=True)
    (tutorials / 'index.html').write_text('tutorials', encoding='utf8')
    (tutorials / 'sitemap.xml').write_text('<urlset/>', encoding='utf8')
    cppdocs = site / 'cppdocs'
    cppdocs.mkdir(exist_ok=True)
    (cppdocs / 'index.html').write_text('cppdocs', encoding='utf8')
    (cppdocs / 'search.html').write_text('search', encoding='utf8')
    (cppdocs / 'sitemap.xml').write_text('<urlset/>', encoding='utf8')


class VersionManifestTests(unittest.TestCase):
    def test_public_manifest_strips_internal_fields(self):
        self.assertEqual(versions.public_manifest(entries()), [
            {'name': 'current', 'version': '2.16', 'url': 'https://pytorch.xallor.com/docs/2.16/', 'preferred': True},
            {'name': 'old', 'version': '2.15', 'url': 'https://pytorch.xallor.com/docs/2.15/'},
        ])
        self.assertEqual(versions.archives(entries())[0]['ref'], SHA)

    def test_validation_rejects_bad_versions(self):
        bad = entries()
        bad[1]['version'] = '2.16'
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            versions.validate(bad)
        bad = entries()
        bad[1]['path'] = 'other/'
        with self.assertRaisesRegex(ValueError, 'Version path'):
            versions.validate(bad)
        bad = entries()
        bad[1]['ref'] = 'release/2.15'
        with self.assertRaisesRegex(ValueError, 'full commit SHA'):
            versions.validate(bad)
        bad = entries()
        bad[1]['url'] = 'https://pytorch.xallor.com/old/docs/2.15/'
        with self.assertRaisesRegex(ValueError, 'URL path'):
            versions.validate(bad)
        bad = entries()
        bad[1]['url'] = 'https://example.com/2.15/'
        with self.assertRaisesRegex(ValueError, 'pytorch.xallor.com'):
            versions.validate(bad)
        bad = entries()
        bad[1]['url'] = 'https://pytorch.xallor.com:bad/2.15/'
        with self.assertRaisesRegex(ValueError, 'pytorch.xallor.com'):
            versions.validate(bad)
        bad = entries()
        bad[0]['preferred'] = 'true'
        with self.assertRaisesRegex(ValueError, 'boolean'):
            versions.validate(bad)
        bad = entries()
        bad[1]['preferred'] = True
        with self.assertRaisesRegex(ValueError, 'one preferred'):
            versions.validate(bad)
        with self.assertRaisesRegex(ValueError, 'mismatch'):
            versions.check_current(entries(), '2.15')

    def test_layout_and_manifest_are_checked(self):
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp)
            write_page(site, '2.16')
            write_page(site, '2.15')
            items = entries()
            versions.write_manifest(items, site, '2.16')
            versions.verify_manifest(items, site, '2.16')
            published = json.loads((site / 'versions.json').read_text(encoding='utf8'))
            self.assertEqual(published, versions.public_manifest(items))

    def test_layout_rejects_wrong_switcher_version(self):
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp)
            write_page(site, '2.16')
            write_page(site, '2.15', match='2.16')
            with self.assertRaisesRegex(ValueError, 'Version switcher mismatch'):
                versions.verify_layout(entries(), site, '2.16')

    def test_layout_rejects_nonlocal_manifest_url(self):
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp)
            write_page(site, '2.16')
            write_page(site, '2.15')
            index = site / 'docs' / '2.15' / 'index.html'
            index.write_text(
                index.read_text(encoding='utf8').replace("'/versions.json'", "'https://example.com/versions.json'"),
                encoding='utf8',
            )
            with self.assertRaisesRegex(ValueError, 'manifest reference'):
                versions.verify_layout(entries(), site, '2.16')


if __name__ == '__main__':
    unittest.main()
