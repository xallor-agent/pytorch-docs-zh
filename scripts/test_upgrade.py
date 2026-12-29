"""Offline release rehearsal. Never modify the checked-out documentation."""
import gzip
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch
import zlib

import upgrade
import cloud_translate
from review import article_hash
from upgrade import ROOT, difference, segments, update_id, upstream


class UpgradeTests(unittest.TestCase):
    def test_snapshot_only_clears_review_batches_after_acceptance(self):
        source = b'<article><p>Example</p></article>'
        sha = article_hash(source)
        page = 'tutorials/index.html'
        report = dict(page=page, source={'sha256': sha}, target={'sha256': sha},
                      program_review={'status': 'pass'})
        record = dict(decision='revise', reviewer='reviewer', comment='check heading',
                      source_sha256=sha, target_sha256=sha)
        with (tempfile.TemporaryDirectory() as tmp, patch('upgrade.REV', Path(tmp)),
              patch('upgrade.BASELINE', Path(tmp) / 'baseline.json.gz'),
              patch('upgrade.pages', return_value=[page]),
              patch('upgrade.raw_pair', return_value=(source, b'<nav>New link</nav>' + source)),
              patch('upgrade.records', return_value={page: record})):
            peer = Path(tmp) / 'peer'
            peer.mkdir()
            (Path(tmp) / 'pages.jsonl').write_text(json.dumps(report))
            batch = peer / 'cloud.json'
            batch.write_text(json.dumps({page: record}))
            with self.assertRaisesRegex(ValueError, 'Not reviewed'):
                upgrade.snapshot()
            self.assertTrue(batch.exists())
            record.update(decision='pass', comment='heading checked')
            upgrade.snapshot()
            self.assertFalse(batch.exists())
            self.assertEqual(json.loads((peer / 'tutorials.json').read_bytes()), {page: record})
            self.assertEqual(json.loads((peer / 'docs.json').read_bytes()), {})

    def test_model_output_cannot_remove_inline_api(self):
        raw = b'<article><p>Use <code>new_api</code> here.</p></article>'
        delta = dict(en=article_hash(raw), translate=list(segments(raw)))
        with (patch('cloud_translate.read', return_value=raw),
              patch('cloud_translate.article', return_value=upgrade.body(raw)),
              patch('cloud_translate.page_text', return_value={}),
              patch('cloud_translate.ask', return_value={'text': ['在此使用新函数。']}),
              patch('cloud_translate.save_json') as save):
            with self.assertRaisesRegex(ValueError, 'Invalid translation'):
                cloud_translate.translate('translator', 'index.html', delta)
            save.assert_not_called()

    @patch('upgrade.github')
    @patch('upgrade.LOCK')
    def test_follow_published_refs(self, lock, api):
        refs = dict(release='v2.16.0', tutorials_commit='a'*40, cppdocs_commit='c'*40)
        lock.read_bytes.return_value = json.dumps(refs)
        def check(tag, sha, prerelease=False, cppdocs='c'):
            api.side_effect = [dict(tag_name=tag, draft=False, prerelease=prerelease),
                               {'object': {'sha': sha * 40}},
                               {'sha': cppdocs * 40}]
            return upstream()[1]
        self.assertEqual(check('v2.17.0-rc1', 'a', True), refs)
        self.assertEqual(check('v2.15.9', 'a'), refs)
        self.assertEqual(check('v2.16.1', 'a')['release'], 'v2.16.1')
        self.assertNotEqual(update_id(check('v2.16.0', 'b')), update_id(refs))
        self.assertNotEqual(update_id(check('v2.16.0', 'a', cppdocs='d')), update_id(refs))

    def test_explicit_target_refs(self):
        old = dict(release='v2.16.0', tutorials_commit='a' * 40)
        with tempfile.TemporaryDirectory() as tmp:
            lock = Path(tmp) / 'upstream.json'
            lock.write_text(json.dumps(old), encoding='utf8')
            with patch('upgrade.LOCK', lock):
                previous, refs = upgrade.target_refs('v2.15.0', 'b' * 40)
                self.assertEqual(previous, old)
                self.assertEqual(refs, dict(release='v2.15.0', tutorials_commit='b' * 40))
                _, explicit = upgrade.target_refs('v2.15.0', 'b' * 40, 'c' * 40)
                self.assertEqual(explicit, dict(release='v2.15.0', tutorials_commit='b' * 40,
                                               cppdocs_commit='c' * 40))
                with self.assertRaises(ValueError):
                    upgrade.target_refs('v2.15.0')
                with self.assertRaises(ValueError):
                    upgrade.target_refs('v2.15.0-rc1', 'b' * 40)
                with self.assertRaises(ValueError):
                    upgrade.target_refs('v2.15.0', 'not-a-sha')

    def test_same_version_publication(self):
        # A paragraph can change while both inventory and release stay identical.
        names = ['index.html', '404.html', 'genindex.html', 'beginner/example.html']
        tree = dict.fromkeys(names, 'original')
        new = {**tree, 'beginner/example.html': 'changed'}
        listing = b'index std:doc -1 index.html -\nexample std:doc -1 beginner/example.html -\n'
        manifest = b'# inventory\n# Project: PyTorch Tutorials\n# Version: v2.16.0\n# compressed\n' + zlib.compress(listing)
        path = 'tutorials/beginner/example.html'
        changed = b'<article><p>Changed paragraph.</p></article>'
        with (tempfile.TemporaryDirectory() as tmp, patch('upgrade.ROOT', Path(tmp)),
              patch('upgrade.VERSION', '2.16'), patch('upgrade.requests.get', return_value=Mock(content=manifest)),
              patch('upgrade.published_tree', side_effect=[new, tree]),
              patch('upgrade.tutorials', return_value={'tutorials/' + n for n in names}),
              patch('upgrade.cache', return_value=Path(tmp) / 'page.gz'),
              patch('upgrade.fetch_html', return_value=changed) as fetch):
            _, jobs = upgrade.refresh_tutorials({'tutorials_commit': 'a'*40}, {'tutorials_commit': 'b'*40}, '2.16')
            self.assertEqual(jobs, [path])
            fetch.assert_called_once_with(path, '2.16', 'https://raw.githubusercontent.com/pytorch/tutorials/' + 'b'*40 + '/')
            self.assertEqual(gzip.decompress((Path(tmp) / 'page.gz').read_bytes()), changed)
            with patch('upgrade.requests.get', side_effect=AssertionError('network')):
                _, cached = upgrade.refresh_tutorials({'tutorials_commit': 'a'*40}, {'tutorials_commit': 'b'*40}, '2.16')
            self.assertEqual(cached, [])

    def test_upgrade(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'scripts').mkdir()
            for script in ('fetch', 'upgrade', 'prose', 'theme', 'build', 'search', 'review', 'review_queue', 'sources', 'site_path'):
                shutil.copy(ROOT / 'scripts' / (script + '.py'), root / 'scripts')
            for folder in ('reviews/peer', 'translations/pages', 'assets/_static/js', 'site'):
                (root / folder).mkdir(parents=True, exist_ok=True)
            (root / 'assets/tutorials').mkdir(parents=True, exist_ok=True)
            for asset in ('js/theme.js', 'documentation_options.js'):
                shutil.copy(ROOT / 'assets/_static' / asset, root / 'assets/_static' / asset)
            (root / 'VERSION').write_text('2.16')
            (root / '.gitignore').write_text('.cache/\n__pycache__/\n')
            (root / 'reviews/human_decisions.jsonl').touch()

            def run(*args):
                return subprocess.check_output(args, cwd=root, text=True)

            def cli(*args):
                return subprocess.check_output([sys.executable, '-X', 'utf8', *args], cwd=root / 'scripts', text=True)

            def raw(content, title='new'):
                return f'<html lang="en"><head><title>{title}</title></head><body><article>{content}</article></body></html>'.encode()

            one = '<p>Returns a value.</p>'
            two = '<p>The starting value.</p>'
            api = '<section id="api">' + one + two + '<pre>x = 1</pre></section>'
            old = raw(api, 'old')
            info = dict(en=article_hash(old), zh=article_hash(raw(api.replace('Returns a value.', '返回一个值。').replace('The starting value.', '起始值。'))),
                        segments=list(segments(old)), reviewer='test', comment='Checked both sentences')
            self.assertFalse(difference(info, raw(api.replace(one + two, two + one)))['translate'])
            self.assertEqual(len(difference(info, raw(api.replace('"api"', '"different"')))['translate']), 2)
            previous = ['index.html', 'op.html', 'delete.html', 'example.html']
            baseline = dict(version='2.16', pages=dict.fromkeys(previous, info))
            (root / 'reviews/baseline.json.gz').write_bytes(gzip.compress(json.dumps(baseline).encode()))
            zh = {'p: Returns a value.': '返回一个值。', 'p: The starting value.': '起始值。'}
            translations = root / 'translations/pages/reference.json'
            translations.write_text(json.dumps(dict.fromkeys(previous, zh)))
            (root / 'site/docs/2.16').mkdir(parents=True, exist_ok=True)
            (root / 'site/docs/2.16/delete.html').touch()
            cache = root / 'sources/2.17'
            (cache / 'en').mkdir(parents=True)
            files = {'index.html': api, 'op.html': api.replace('starting', 'minimum allowed'),
                     'example.html': api.replace('x = 1', 'x = 2'), 'new.html': '<p>New text.</p>'}
            manifest = ''.join(f'{p} std:doc -1 {p} -\n' for p in files)
            (cache / 'objects.inv').write_bytes(b'# inventory\n# Project: PyTorch\n# Version: 2.17\n# compressed\n' + zlib.compress(manifest.encode()))
            for page, content in {**files, 'genindex.html': '', 'py-modindex.html': ''}.items():
                (cache / 'en' / (page + '.gz')).write_bytes(gzip.compress(raw(content)))
            # The tutorials site publishes a separate inventory, even for unchanged docs.
            tutorials = root / 'sources/2.17/tutorials'
            tutorials.mkdir(parents=True)
            (tutorials / 'objects.inv').write_bytes(
                b'# inventory\n# Project: PyTorch Tutorials\n# Version: v2.17.0+cu132\n# compressed\n'
                + zlib.compress(b'index std:doc -1 index.html -\n'))
            for name in ('index', '404', 'genindex'):
                page = raw('<p>New tutorial.</p>', 'PyTorch Tutorials 2.17.0+cu132')
                (tutorials / (name + '.html.gz')).write_bytes(gzip.compress(page))
            old_refs = dict(release='v2.16.0', tutorials_commit='a'*40)
            refs = dict(release='v2.17.0', tutorials_commit='b'*40)
            (root / 'upstream.json').write_text(json.dumps(old_refs))
            run('git', 'init', '-q', '-b', 'codex/upgrade-' + update_id(refs))
            run('git', 'config', 'core.autocrlf', 'false')
            run('git', 'add', '.')
            run('git', '-c', 'user.name=test', '-c', 'user.email=test@example.org', 'commit', '-qm', 'fixture')
            cli('-c', """import upgrade, json, sys
from unittest.mock import patch
refs = json.loads(sys.argv[1])
with (patch('upgrade.upstream',return_value=(json.loads(upgrade.LOCK.read_bytes()),refs)),
      patch('upgrade.refresh_tutorials',return_value=(upgrade.tutorials('2.17'), []))):
    upgrade.prepare(upgrade.update_id(refs))
""", json.dumps(refs))
            plan = json.loads((root / 'upgrade.json').read_bytes())
            self.assertEqual(plan['summary'], dict(added=4, deleted=1, changed=2, unchanged=1, segments=5))
            self.assertIn('tutorials/index.html', plan['pages'])
            self.assertFalse((root / 'site/docs/2.16/delete.html').exists())
            self.assertNotIn('delete.html', json.loads(translations.read_bytes()))
            cli('build.py')
            rendered = (root / 'site/docs/2.17/op.html').read_text('utf8')
            self.assertIn('返回一个值。', rendered)
            self.assertIn('minimum allowed', rendered)
            self.assertNotIn('起始值', rendered)
            self.assertIn('2.17', (root / 'site/docs/2.17/_static/documentation_options.js').read_text('utf8'))
            cli('upgrade.py', 'inherit')
            evidence = root / 'reviews/peer/inherited.json'
            self.assertEqual(list(json.loads(evidence.read_bytes())), ['index.html'])
            (root / 'site/docs/2.17/index.html').write_bytes(raw('modified translation'))
            cli('upgrade.py', 'inherit')
            self.assertEqual(json.loads(evidence.read_bytes()), {})
