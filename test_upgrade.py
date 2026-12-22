"""Offline release rehearsal. Never modify the checked-out documentation."""
import gzip
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import zlib

from upgrade import ROOT, article_hash, candidate, difference, segments


class UpgradeTests(unittest.TestCase):
    def test_only_published_versioned_docs(self):
        docs = [dict(name='stable', version='2.17', url='https://docs.pytorch.org/docs/2.17/')]
        release = dict(tag_name='v2.17.0', draft=False, prerelease=False)
        self.assertIsNone(candidate([release], [], '2.16'))
        self.assertIsNone(candidate([dict(release, prerelease=True)], docs, '2.16'))
        self.assertIsNone(candidate([dict(release, tag_name='v2.17.0-rc1')], docs, '2.16'))
        self.assertEqual(candidate([release], docs, '2.9'), '2.17')
        self.assertIsNone(candidate([release], docs, '2.17'))

    def test_upgrade(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for script in ('fetch', 'upgrade', 'prose', 'theme', 'build', 'review', 'review_queue'):
                shutil.copy(ROOT / (script + '.py'), root)
            for folder in ('reviews/peer', 'translations/pages', 'assets/_static/js', 'site'):
                (root / folder).mkdir(parents=True, exist_ok=True)
            for asset in ('js/theme.js', 'documentation_options.js'):
                shutil.copy(ROOT / 'assets/_static' / asset, root / 'assets/_static' / asset)
            (root / 'VERSION').write_text('2.16')
            (root / '.gitignore').write_text('.cache/\n__pycache__/\n')
            (root / 'reviews/human_decisions.jsonl').touch()

            def run(*args):
                return subprocess.check_output(args, cwd=root, text=True)

            def cli(*args):
                return run(sys.executable, '-X', 'utf8', *args)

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
            (root / 'site/delete.html').touch()
            cache = root / '.cache/2.17'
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
            run('git', 'init', '-q', '-b', 'codex/upgrade-2.17')
            run('git', 'config', 'core.autocrlf', 'false')
            run('git', 'add', '.')
            run('git', '-c', 'user.name=test', '-c', 'user.email=test@example.org', 'commit', '-qm', 'fixture')
            cli('upgrade.py', 'prepare', '2.17')
            plan = json.loads((root / 'upgrade.json').read_bytes())
            self.assertEqual(plan['summary'], dict(added=4, deleted=1, changed=2, unchanged=1, segments=5))
            self.assertIn('tutorials/index.html', plan['pages'])
            self.assertFalse((root / 'site/delete.html').exists())
            self.assertNotIn('delete.html', json.loads(translations.read_bytes()))
            cli('build.py')
            rendered = (root / 'site/op.html').read_text('utf8')
            self.assertIn('返回一个值。', rendered)
            self.assertIn('minimum allowed', rendered)
            self.assertNotIn('起始值', rendered)
            self.assertIn('2.17', (root / 'site/_static/js/theme.js').read_text('utf8'))
            cli('upgrade.py', 'inherit')
            evidence = root / 'reviews/peer/inherited.json'
            self.assertEqual(list(json.loads(evidence.read_bytes())), ['index.html'])
            (root / 'site/index.html').write_bytes(raw('modified translation'))
            cli('upgrade.py', 'inherit')
            self.assertEqual(json.loads(evidence.read_bytes()), {})
