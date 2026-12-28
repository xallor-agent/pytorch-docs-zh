"""Tests for review queue gating."""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import review_queue


def report(page, program='pass'):
    return dict(
        page=page,
        source={'sha256': 'source-' + page},
        target={'sha256': 'target-' + page},
        program_review={'status': program},
        language_review={'signals': []},
    )


def record(page, decision='pass', target=None):
    return dict(
        decision=decision,
        source_sha256='source-' + page,
        target_sha256=target or ('target-' + page),
        comment='复核通过。',
    )


class ReviewQueueTests(unittest.TestCase):
    def run_queue(self, reports, decisions, args=()):
        with tempfile.TemporaryDirectory() as tmp:
            rev = Path(tmp)
            coverage = {r['page']: {'possible_untranslated': 0, 'mode': 'page'} for r in reports}
            (rev / 'coverage.json').write_text(json.dumps(coverage), encoding='utf8')
            with patch.object(review_queue, 'REV', rev), \
                    patch.object(review_queue, 'VERSION', '2.16'), \
                    patch.object(review_queue, 'read_jsonl', return_value=reports), \
                    patch.object(review_queue, 'records', return_value=decisions):
                out = io.StringIO()
                err = io.StringIO()
                with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                    try:
                        review_queue.main(list(args))
                    except SystemExit as exc:
                        return exc.code, err.getvalue()
                return 0, err.getvalue()

    def test_check_passes_only_when_all_pages_are_current_and_passing(self):
        reports = [report('ok.html')]
        decisions = {'ok.html': record('ok.html')}
        code, err = self.run_queue(reports, decisions, ['--check'])
        self.assertEqual(code, 0)
        self.assertEqual(err, '')

    def test_check_reports_pending_stale_revise_and_program_failures(self):
        reports = [
            report('ok.html'),
            report('pending.html'),
            report('stale.html'),
            report('revise.html'),
            report('program.html', program='warn'),
        ]
        decisions = {
            'ok.html': record('ok.html'),
            'stale.html': record('stale.html', target='old-target'),
            'revise.html': record('revise.html', decision='revise'),
            'program.html': record('program.html'),
        }
        code, err = self.run_queue(reports, decisions, ['--check'])
        self.assertEqual(code, 1)
        self.assertIn('pending.html\tprogram=pass\tlanguage=pending', err)
        self.assertIn('stale.html\tprogram=pass\tlanguage=stale', err)
        self.assertIn('revise.html\tprogram=pass\tlanguage=revise', err)
        self.assertIn('program.html\tprogram=warn\tlanguage=pass', err)

    def test_default_mode_remains_a_queue_report(self):
        reports = [report('pending.html')]
        code, _ = self.run_queue(reports, {})
        self.assertEqual(code, 0)

    def test_cppdocs_requires_three_independent_reviews(self):
        with tempfile.TemporaryDirectory() as tmp:
            rev = Path(tmp)
            peer = rev / 'peer'
            peer.mkdir()
            page = 'cppdocs/index.html'
            (rev / 'pages.jsonl').write_text(json.dumps(report(page)) + '\n', encoding='utf8')
            (rev / 'human_decisions.jsonl').write_text('', encoding='utf8')
            for index in range(2):
                (peer / f'reviewer_{index}.json').write_text(
                    json.dumps({page: record(page)}), encoding='utf8'
                )
            with patch.object(review_queue, 'REV', rev):
                self.assertEqual(review_queue.records()[page]['decision'], 'pending')
                (peer / 'reviewer_2.json').write_text(
                    json.dumps({page: record(page)}), encoding='utf8'
                )
                accepted = review_queue.records()[page]
                self.assertEqual(accepted['decision'], 'pass')
                self.assertIn('reviewer_0', accepted['reviewer'])
                self.assertIn('reviewer_1', accepted['reviewer'])
                self.assertIn('reviewer_2', accepted['reviewer'])
                (peer / 'reviewer_3.json').write_text(
                    json.dumps({page: record(page, decision='revise')}), encoding='utf8'
                )
                self.assertEqual(review_queue.records()[page]['decision'], 'revise')


if __name__ == '__main__':
    unittest.main()
