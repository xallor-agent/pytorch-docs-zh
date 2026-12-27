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
            (site / 'current.html').write_text('current', encoding='utf8')
            (site / 'stale').mkdir()
            (site / 'stale' / 'old.html').write_text('old', encoding='utf8')
            (site / 'search.html').write_text('search', encoding='utf8')
            (site / 'community').mkdir()
            (site / 'community' / 'wechat.html').write_text('wechat', encoding='utf8')
            (site / 'asset.png').write_bytes(b'png')

            with patch.object(build, 'SITE', site):
                build.prune_stale_html(['current.html'])

            self.assertTrue((site / 'current.html').is_file())
            self.assertFalse((site / 'stale' / 'old.html').exists())
            self.assertTrue((site / 'search.html').is_file())
            self.assertTrue((site / 'community' / 'wechat.html').is_file())
            self.assertTrue((site / 'asset.png').is_file())


if __name__ == '__main__':
    unittest.main()
