"""Tests for generated site maintenance."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import build


class BuildCleanupTests(unittest.TestCase):
    def test_full_build_prunes_only_stale_html(self):
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp)
            docs = site / 'docs' / '2.16'
            docs.mkdir(parents=True)
            (docs / 'current.html').write_text('current', encoding='utf8')
            (docs / 'stale').mkdir()
            (docs / 'stale' / 'old.html').write_text('old', encoding='utf8')
            (docs / 'search.html').write_text('search', encoding='utf8')
            (docs / 'community').mkdir()
            (docs / 'community' / 'wechat.html').write_text('wechat', encoding='utf8')
            (site / 'asset.png').write_bytes(b'png')

            with patch.object(build, 'SITE', site):
                build.prune_stale_html(['current.html'])

            self.assertTrue((docs / 'current.html').is_file())
            self.assertFalse((docs / 'stale' / 'old.html').exists())
            self.assertTrue((docs / 'search.html').is_file())
            self.assertTrue((docs / 'community' / 'wechat.html').is_file())
            self.assertTrue((site / 'asset.png').is_file())


if __name__ == '__main__':
    unittest.main()
