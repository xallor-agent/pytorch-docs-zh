"""Tests for shared official-link localization and review normalization."""
import os
import tempfile
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

import finalize_archive_links
import fetch
import review
import site_path
import theme
from lxml import html


DOCS = frozenset({
    'index.html',
    'generated/torch.Tensor.to.html',
    'generated/torch.nn.Module.html',
    'nn.html',
    'tensors.html',
})
TUTORIALS = frozenset({
    'tutorials/index.html',
    'tutorials/beginner/basics/intro.html',
    'tutorials/intermediate/pinmem_nonblock.html',
})
CPPDOCS = frozenset({
    'cppdocs/index.html',
    'cppdocs/api/aten/tensor.html',
    'cppdocs/installing.html',
})


class LinkLocalizationTests(TestCase):
    def setUp(self):
        self.addCleanup(patch.stopall)
        patch.object(fetch, 'docs_pages', return_value=DOCS).start()
        patch.object(fetch, 'tutorials', return_value=TUTORIALS).start()
        patch.object(fetch, 'cppdocs_pages', return_value=CPPDOCS).start()
        patch.dict(os.environ, {'DOC_BASE': '/docs/2.16/'}).start()

    def test_maps_current_docs_and_tutorial_links(self):
        cases = [
            ('https://docs.pytorch.org/docs/stable/generated/torch.Tensor.to.html#torch.Tensor.to',
             'generated/torch.Tensor.to.html'),
            ('https://pytorch.org/docs/stable/nn.html?highlight=conv2d#torch.nn.Module',
             'nn.html'),
            ('https://docs.pytorch.org/docs/2.16/tensors.html', 'tensors.html'),
            ('https://docs.pytorch.org/docs/stable/', 'index.html'),
            ('https://docs.pytorch.org/docs/stable', 'index.html'),
            ('https://pytorch.org/tutorials/beginner/basics/intro.html',
             'tutorials/beginner/basics/intro.html'),
            ('https://pytorch.org/tutorials/beginner/basics/intro%2Ehtml',
             'tutorials/beginner/basics/intro.html'),
            ('//docs.pytorch.org/docs/stable/nn.html', 'nn.html'),
            ('https://docs.pytorch.org/tutorials/', 'tutorials/index.html'),
            ('https://docs.pytorch.org/cppdocs/', 'cppdocs/index.html'),
            ('https://pytorch.org/cppdocs/api/aten/tensor.html#class', 'cppdocs/api/aten/tensor.html'),
            ('https://docs.pytorch.org/cppdocs/installing.html', 'cppdocs/installing.html'),
        ]
        for url, dest in cases:
            with self.subTest(url=url):
                self.assertEqual(fetch.local_target(url), dest)

    def test_leaves_unmirrored_or_non_official_links_alone(self):
        cases = [
            'https://docs.pytorch.org/docs/2.1/nn.html',
            'https://docs.pytorch.org/docs/main/nn.html',
            'https://docs.pytorch.org/docs/stable/missing.html',
            'https://example.com/docs/stable/nn.html',
            '/nn.html',
            '../nn.html',
            '#section',
            'https://docs.pytorch.org/tutorials/beginner/missing.html',
            'https://docs.pytorch.org/cppdocs/api/missing.html',
            'https://docs.pytorch.org/cppdocs/2.16/index.html',
        ]
        for url in cases:
            with self.subTest(url=url):
                self.assertIsNone(fetch.local_target(url))

    def test_local_href_keeps_query_and_fragment(self):
        self.assertEqual(
            fetch.local_href('https://pytorch.org/docs/stable/nn.html?highlight=conv2d#torch.nn.Module', 'nn.html', 'index.html'),
            'nn.html?highlight=conv2d#torch.nn.Module',
        )
        self.assertEqual(
            fetch.local_href('https://docs.pytorch.org/docs/stable/nn.html#torch.nn.Module', 'nn.html', 'generated/torch.nn.Module.html'),
            '../nn.html#torch.nn.Module',
        )

    def test_local_base_maps_directory_indexes_only(self):
        self.assertEqual(fetch.local_base('https://docs.pytorch.org/tutorials/'), '/tutorials/')
        self.assertEqual(fetch.local_base('https://docs.pytorch.org/cppdocs/'), '/cppdocs/')
        self.assertEqual(fetch.local_base('https://docs.pytorch.org/docs/stable/'), '/docs/2.16/')
        self.assertIsNone(fetch.local_base('https://docs.pytorch.org/docs/stable/nn.html'))
        self.assertIsNone(fetch.local_base('https://docs.pytorch.org/tutorials/genindex.html'))

    def test_doc_base_prefixes_shell_urls(self):
        with patch.dict(os.environ, {'DOC_BASE': '/docs/2.15/'}):
            self.assertEqual(site_path.base_path(), '/docs/2.15/')
            self.assertEqual(site_path.site_url_path('_static/app.js'), '/docs/2.15/_static/app.js')
            self.assertEqual(site_path.public_path('index.html'), 'docs/2.15/index.html')
            self.assertEqual(site_path.public_path('tutorials/index.html'), 'tutorials/index.html')
            self.assertEqual(site_path.public_path('cppdocs/index.html'), 'cppdocs/index.html')
            self.assertEqual(fetch.local_base('https://docs.pytorch.org/tutorials/'), '/tutorials/')
            self.assertEqual(fetch.local_base('https://docs.pytorch.org/docs/stable/'), '/docs/2.15/')
            self.assertEqual(theme.canonical_url('nn.html'), 'https://pytorch.xallor.com/docs/2.15/nn.html')
            self.assertEqual(theme.canonical_url('tutorials/index.html'), 'https://pytorch.xallor.com/tutorials/index.html')
            self.assertEqual(theme.canonical_url('cppdocs/index.html'), 'https://pytorch.xallor.com/cppdocs/index.html')

    def test_doc_base_rejects_non_path_values(self):
        for value in ('//evil.example/', '/docs/2.15/?x=1', '/docs/2.15/#frag', '/..', '/a\\b'):
            with self.subTest(value=value), patch.dict(os.environ, {'DOC_BASE': value}):
                with self.assertRaises(ValueError):
                    site_path.base_path()

    def test_localize_points_switcher_to_local_manifest(self):
        doc = html.fromstring(
            '<html><head><title>t</title><script>'
            "DOCUMENTATION_OPTIONS.theme_version = '0.15.4';"
            "DOCUMENTATION_OPTIONS.theme_switcher_json_url = 'https://docs.pytorch.org/docs/pytorch-versions.json';"
            "DOCUMENTATION_OPTIONS.theme_switcher_version_match = '2.0';"
            "DOCUMENTATION_OPTIONS.show_version_warning_banner = true;"
            '</script></head><body><article><p>x</p></article>'
            '<button class="version-switcher__button">Choose version</button></body></html>'
        )
        theme.localize(doc, 'index.html')
        rendered = html.tostring(doc, encoding='unicode')
        self.assertIn("DOCUMENTATION_OPTIONS.theme_switcher_json_url = '/versions.json';", rendered)
        self.assertIn(f"DOCUMENTATION_OPTIONS.theme_switcher_version_match = '{fetch.VERSION}';", rendered)
        self.assertIn('DOCUMENTATION_OPTIONS.show_version_warning_banner = false;', rendered)

    def test_finalize_archive_links_falls_back_only_for_missing_tutorials(self):
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp)
            page = site / 'docs' / '2.15' / 'rpc.html'
            page.parent.mkdir(parents=True)
            (site / 'tutorials').mkdir()
            (site / 'tutorials' / 'present.html').write_text('ok', encoding='utf8')
            page.write_text(
                '<a href="../../tutorials/present.html">ok</a>'
                '<a href="../../tutorials/missing.html#x">missing</a>',
                encoding='utf8',
            )
            self.assertEqual(finalize_archive_links.finalize(site), 1)
            rendered = page.read_text(encoding='utf8')
            self.assertIn('href="../../tutorials/present.html"', rendered)
            self.assertIn('href="https://docs.pytorch.org/tutorials/missing.html#x"', rendered)

    def test_finalize_archive_links_localizes_existing_cppdocs(self):
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp)
            page = site / 'docs' / '2.15' / 'cpp_index.html'
            page.parent.mkdir(parents=True)
            target = site / 'cppdocs' / 'api' / 'aten' / 'tensor.html'
            target.parent.mkdir(parents=True)
            target.write_text('ok', encoding='utf8')
            page.write_text(
                '<a href="https://docs.pytorch.org/cppdocs/api/aten/tensor.html#class">ok</a>'
                '<a href="https://pytorch.org/cppdocs/missing.html">missing</a>',
                encoding='utf8',
            )
            self.assertEqual(finalize_archive_links.finalize(site), 1)
            rendered = page.read_text(encoding='utf8')
            self.assertIn('href="../../cppdocs/api/aten/tensor.html#class"', rendered)
            self.assertIn('href="https://pytorch.org/cppdocs/missing.html"', rendered)

    def test_review_treats_localized_and_official_links_as_equivalent(self):
        tutorial_source = (
            b'<article><p><a href="https://docs.pytorch.org/docs/stable/generated/'
            b'torch.Tensor.to.html#torch.Tensor.to">to()</a></p>'
            b'<pre><a href="https://docs.pytorch.org/docs/stable/generated/'
            b'torch.Tensor.to.html#torch.Tensor.to">torch</a></pre></article>'
        )
        tutorial_target = (
            b'<article><p><a href="../../docs/2.16/generated/torch.Tensor.to.html#torch.Tensor.to">to()</a></p>'
            b'<pre><a href="../../docs/2.16/generated/torch.Tensor.to.html#torch.Tensor.to">torch</a></pre></article>'
        )
        page = 'tutorials/intermediate/pinmem_nonblock.html'
        source, _ = review.inspect(review.body(tutorial_source), page)
        target, _ = review.inspect(review.body(tutorial_target), page)
        self.assertTrue(source['links'])
        self.assertEqual(source['links'], target['links'])
        self.assertEqual(source['examples'], target['examples'])

        docs_source = (
            b'<article><p><a href="https://pytorch.org/docs/stable/nn.html?highlight=x#torch.nn.Module">'
            b'Module</a></p></article>'
        )
        docs_target = (
            b'<article><p><a href="../nn.html?highlight=x#torch.nn.Module">Module</a></p></article>'
        )
        page = 'generated/torch.nn.Module.html'
        source, _ = review.inspect(review.body(docs_source), page)
        target, _ = review.inspect(review.body(docs_target), page)
        self.assertEqual(source['links'], target['links'])


if __name__ == '__main__':
    import unittest
    unittest.main()
