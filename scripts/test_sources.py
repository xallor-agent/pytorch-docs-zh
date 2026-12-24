"""Tests for pinned source archives and the local source cache."""
import gzip
import functools
import http.server
import io
import json
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile
import threading
import unittest
from unittest.mock import patch

import sources


def make_snapshot(root: Path, version: str = "2.16") -> Path:
    source = root / "seed" / version
    (source / "tutorials").mkdir(parents=True)
    (source / "en").mkdir()
    (source / "objects.inv").write_bytes(b"main-inventory")
    (source / "tutorials" / "objects.inv").write_bytes(b"tutorial-inventory")
    (source / "en" / "index.html.gz").write_bytes(gzip.compress(b"<article>example</article>", mtime=0))
    return source


class SourceArchiveTests(unittest.TestCase):
    def test_pack_is_deterministic_and_ensure_verifies_and_extracts(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = make_snapshot(root)
            output = root / "output"
            first = sources.pack("2.16", source=source, output_dir=output)
            second = sources.pack("2.16", source=source, output_dir=output)
            self.assertEqual(first["sha256"], second["sha256"])
            self.assertEqual(first["size"], second["size"])
            self.assertEqual(first["tree_sha256"], second["tree_sha256"])
            entry = {
                "url": "https://example.invalid/sources.tar.gz",
                "filename": first["filename"],
                "sha256": first["sha256"],
                "tree_sha256": first["tree_sha256"],
                "size": first["size"],
            }
            lock = root / "sources.lock.json"
            lock.write_text(json.dumps({"2.16": entry}), encoding="utf8")

            def download(_entry, destination):
                shutil.copyfile(first["path"], destination)

            with patch.object(sources, "SOURCES", root / "cache"), \
                    patch.object(sources, "LOCK", lock), \
                    patch.object(sources, "_download", side_effect=download):
                cache = sources.ensure("2.16")
                self.assertEqual((cache / "objects.inv").read_bytes(), b"main-inventory")
                with patch.object(sources, "_download") as fetch:
                    sources.ensure("2.16")
                    fetch.assert_not_called()
                (cache / "objects.inv").write_bytes(b"tampered")
                with patch.object(sources, "_download", side_effect=download) as fetch:
                    sources.ensure("2.16")
                    fetch.assert_called_once()
                self.assertEqual((cache / "objects.inv").read_bytes(), b"main-inventory")

    def test_ensure_rejects_bad_size_and_checksum(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            lock = root / "sources.lock.json"
            entry = {
                "url": "https://example.invalid/sources.tar.gz",
                "filename": "sources.tar.gz",
                "sha256": "0" * 64,
                "size": 999,
            }
            lock.write_text(json.dumps({"2.16": entry}), encoding="utf8")
            with patch.object(sources, "SOURCES", root / "cache"), \
                    patch.object(sources, "LOCK", lock), \
                    patch.object(sources, "_download", side_effect=lambda _entry, path: path.write_bytes(b"bad")):
                with self.assertRaisesRegex(ValueError, "size mismatch"):
                    sources.ensure("2.16")
                self.assertFalse((root / "cache" / "2.16").exists())

    def test_ensure_downloads_from_http(self):
        class QuietHandler(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *_args):
                pass

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = make_snapshot(root)
            output = root / "output"
            packed = sources.pack("2.16", source=source, output_dir=output)
            handler = functools.partial(QuietHandler, directory=str(output))
            server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                entry = {
                    "url": f"http://127.0.0.1:{server.server_port}/{packed['filename']}",
                    "filename": packed["filename"],
                    "sha256": packed["sha256"],
                    "tree_sha256": packed["tree_sha256"],
                    "size": packed["size"],
                }
                lock = root / "sources.lock.json"
                lock.write_text(json.dumps({"2.16": entry}), encoding="utf8")
                with patch.object(sources, "SOURCES", root / "cache"), patch.object(sources, "LOCK", lock):
                    cache = sources.ensure("2.16")
                self.assertEqual((cache / "en" / "index.html.gz").read_bytes(), gzip.compress(b"<article>example</article>", mtime=0))
            finally:
                server.shutdown()
                server.server_close()
                thread.join()

    def test_extract_rejects_path_traversal(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            archive = root / "bad.tar.gz"
            with tarfile.open(archive, "w:gz") as tar:
                info = tarfile.TarInfo("../escape")
                info.size = 1
                tar.addfile(info, io.BytesIO(b"x"))
            with self.assertRaisesRegex(ValueError, "Unsafe archive member"):
                sources._extract(archive, root / "stage", "2.16")

    def test_publish_records_verified_asset(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = make_snapshot(root)
            lock = root / "sources.lock.json"
            preview = sources.pack("2.16", source=source, output_dir=root / "preview")
            asset = {
                "name": preview["filename"], "state": "uploaded",
                "size": preview["size"], "digest": "sha256:" + preview["sha256"],
            }
            missing = subprocess.CompletedProcess([], 1, "", "not found")
            created = subprocess.CompletedProcess([], 0, "", "")
            found = subprocess.CompletedProcess([], 0, json.dumps({"assets": [asset]}), "")
            with patch.object(sources, "SOURCES", root / "cache"), \
                    patch.object(sources, "LOCK", lock), \
                    patch.object(sources, "_gh", side_effect=[missing, created, found]) as gh:
                entry = sources.publish("2.16", repo="owner/repo", source=source, output_dir=root / "output")
            self.assertEqual(entry, json.loads(lock.read_text(encoding="utf8"))["2.16"])
            self.assertIn("/releases/download/", entry["url"])
            self.assertEqual(entry["tree_sha256"], preview["tree_sha256"])
            self.assertEqual(gh.call_args_list[0].args[:2], ("api", "repos/owner/repo/releases/tags/" + "sources-2.16-" + entry["sha256"][:16]))

    def test_publish_rejects_mismatched_existing_asset(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = make_snapshot(root)
            lock = root / "sources.lock.json"
            preview = sources.pack("2.16", source=source, output_dir=root / "preview")
            asset = {
                "name": preview["filename"], "state": "uploaded",
                "size": preview["size"], "digest": "sha256:" + "0" * 64,
            }
            existing = subprocess.CompletedProcess([], 0, json.dumps({"assets": [asset]}), "")
            with patch.object(sources, "LOCK", lock), patch.object(sources, "_gh", return_value=existing) as gh:
                with self.assertRaisesRegex(ValueError, "metadata mismatch"):
                    sources.publish("2.16", repo="owner/repo", source=source, output_dir=root / "output")
            gh.assert_called_once()
            self.assertFalse(lock.exists())


if __name__ == "__main__":
    unittest.main()
