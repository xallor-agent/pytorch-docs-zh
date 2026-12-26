"""Tests for shared official-link localization and review normalization."""
from unittest import TestCase
from unittest.mock import patch

import fetch
import review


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


class LinkLocalizationTests(TestCase):
    def setUp(self):
        self.addCleanup(patch.stopall)
        patch.object(fetch, 'docs_pages', return_value=DOCS).start()
        patch.object(fetch, 'tutorials', return_value=TUTORIALS).start()

    def test_maps_current_docs_and_tutorial_links(self):
        cases = [
            ('https://docs.pytorch.org/docs/stable/generated/torch.Tensor.to.html#torch.Tensor.to',
             'generated/torch.Tensor.to.html'),
            ('https://pytorch.org/docs/stable/nn.html?highlight=conv2d#torch.nn.Module',
             'nn.html'),
            (f'https://docs.pytorch.org/docs/{fetch.VERSION}/tensors.html', 'tensors.html'),
            ('https://docs.pytorch.org/docs/stable/', 'index.html'),
            ('https://docs.pytorch.org/docs/stable', 'index.html'),
            ('https://pytorch.org/tutorials/beginner/basics/intro.html',
             'tutorials/beginner/basics/intro.html'),
            ('https://pytorch.org/tutorials/beginner/basics/intro%2Ehtml',
             'tutorials/beginner/basics/intro.html'),
            ('//docs.pytorch.org/docs/stable/nn.html', 'nn.html'),
            ('https://docs.pytorch.org/tutorials/', 'tutorials/index.html'),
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
        ]
        for url in cases:
            with self.subTest(url=url):
                self.assertIsNone(fetch.local_target(url))

    def test_local_href_keeps_query_and_fragment(self):
        self.assertEqual(
            fetch.local_href('https://pytorch.org/docs/stable/nn.html?highlight=conv2d#torch.nn.Module', 'nn.html'),
            '/nn.html?highlight=conv2d#torch.nn.Module',
        )
        self.assertEqual(
            fetch.local_href('https://docs.pytorch.org/docs/stable/nn.html#torch.nn.Module', 'nn.html'),
            '/nn.html#torch.nn.Module',
        )

    def test_local_base_maps_directory_indexes_only(self):
        self.assertEqual(fetch.local_base('https://docs.pytorch.org/tutorials/'), '/tutorials/')
        self.assertEqual(fetch.local_base('https://docs.pytorch.org/docs/stable/'), '/')
        self.assertIsNone(fetch.local_base('https://docs.pytorch.org/docs/stable/nn.html'))
        self.assertIsNone(fetch.local_base('https://docs.pytorch.org/tutorials/genindex.html'))

    def test_review_treats_localized_and_official_links_as_equivalent(self):
        tutorial_source = (
            b'<article><p><a href="https://docs.pytorch.org/docs/stable/generated/'
            b'torch.Tensor.to.html#torch.Tensor.to">to()</a></p>'
            b'<pre><a href="https://docs.pytorch.org/docs/stable/generated/'
            b'torch.Tensor.to.html#torch.Tensor.to">torch</a></pre></article>'
        )
        tutorial_target = (
            b'<article><p><a href="/generated/torch.Tensor.to.html#torch.Tensor.to">to()</a></p>'
            b'<pre><a href="/generated/torch.Tensor.to.html#torch.Tensor.to">torch</a></pre></article>'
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
            b'<article><p><a href="/nn.html?highlight=x#torch.nn.Module">Module</a></p></article>'
        )
        page = 'generated/torch.nn.Module.html'
        source, _ = review.inspect(review.body(docs_source), page)
        target, _ = review.inspect(review.body(docs_target), page)
        self.assertEqual(source['links'], target['links'])


if __name__ == '__main__':
    import unittest
    unittest.main()
