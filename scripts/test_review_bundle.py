"""Tests for structured review rows and protected-node contracts."""
import unittest
from lxml import html

import glossary
import review_bundle


def article(markup):
    return html.fromstring(f'<article>{markup}</article>')


class ReviewBundleTests(unittest.TestCase):
    def test_structured_rows_include_children_tags_and_protection(self):
        rows = review_bundle.build_rows(
            article('<p>Use <code>x()</code> here.</p>'),
            article('<p>在此使用 <code>x()</code>。</p>'),
        )
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual(row['source'], 'Use {0} here.')
        self.assertEqual(row['target'], '在此使用 {0}。')
        self.assertEqual(row['source_children'], ['x()'])
        self.assertEqual(row['target_children'], ['x()'])
        self.assertEqual(row['source_tags'], ['code'])
        self.assertEqual(row['protected_children'], [True])
        self.assertTrue(row['placeholders']['match'])

    def test_protected_child_cannot_change(self):
        with self.assertRaisesRegex(ValueError, 'Protected child changed'):
            review_bundle.build_rows(
                article('<p>Use <code>x()</code> here.</p>'),
                article('<p>在此使用 <code>y()</code>。</p>'),
            )

    def test_placeholder_contract_fails_before_model_review(self):
        with self.assertRaisesRegex(ValueError, 'Placeholder mismatch'):
            review_bundle.build_rows(
                article('<p>Use <code>x()</code> here.</p>'),
                article('<p>在此使用 {1} <code>x()</code>。</p>'),
            )

    def test_glossary_is_loaded_into_shared_prompt(self):
        text = glossary.prompt_text()
        for token in ('rendezvous', 'pre-review', 'optional', 'or -> 或', '非统一内存访问'):
            self.assertIn(token, text)


if __name__ == '__main__':
    unittest.main()
