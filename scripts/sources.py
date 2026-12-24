"""Download, verify and publish pinned official source snapshots."""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import re
import shutil
import subprocess
import tarfile
import tempfile
import time
from pathlib import Path, PurePosixPath

import requests


ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "sources"
LOCK = ROOT / "sources.lock.json"
MARKER = ".archive-sha256"


def current_version() -> str:
    return (ROOT / "VERSION").read_text(encoding="utf8").strip()


def _check_version(version: str) -> None:
    if not re.fullmatch(r"\d+\.\d+", version):
        raise ValueError(f"Expected major.minor version, got {version!r}")


def load_lock() -> dict:
    if not LOCK.exists():
        return {}
    data = json.loads(LOCK.read_text(encoding="utf8"))
    if not isinstance(data, dict):
        raise ValueError(f"Invalid source lock: {LOCK}")
    return data


def _write_lock(lock: dict) -> None:
    payload = json.dumps(lock, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    LOCK.write_bytes(payload.encode("utf8"))


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _source_files(root: Path):
    paths = []
    for path in root.rglob("*"):
        if path.name == MARKER:
            continue
        if path.is_symlink():
            raise ValueError(f"Unexpected symlink in source snapshot: {path}")
        if path.is_file():
            paths.append(path)
        elif not path.is_dir():
            raise ValueError(f"Unexpected file type in source snapshot: {path}")
    return sorted(paths, key=lambda path: path.relative_to(root).as_posix())


def pack(version: str, *, source: Path | None = None, output_dir: Path | None = None) -> dict:
    """Create a deterministic tar.gz archive for one source version."""
    _check_version(version)
    source = source or SOURCES / version
    if not source.is_dir():
        raise FileNotFoundError(f"Missing source snapshot: {source}")
    for required in ("objects.inv", "tutorials/objects.inv"):
        if not (source / required).is_file():
            raise FileNotFoundError(f"Missing {required} in {source}")
    output_dir = output_dir or ROOT / ".cache" / "release"
    output_dir.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".sources-{version}-", suffix=".tmp", dir=output_dir)
    os.close(fd)
    tmp = Path(tmp_name)
    try:
        with tmp.open("wb") as raw:
            with gzip.GzipFile(filename="", mode="wb", compresslevel=9, mtime=0, fileobj=raw) as gz:
                with tarfile.open(fileobj=gz, mode="w|", format=tarfile.PAX_FORMAT) as archive:
                    for path in _source_files(source):
                        relative = path.relative_to(source).as_posix()
                        info = tarfile.TarInfo(f"{version}/{relative}")
                        stat = path.stat()
                        info.size = stat.st_size
                        info.mtime = 0
                        info.mode = 0o644
                        info.uid = info.gid = 0
                        info.uname = info.gname = ""
                        with path.open("rb") as stream:
                            archive.addfile(info, stream)
        digest = _sha256(tmp)
        filename = f"pytorch-docs-sources-{version}-{digest[:16]}.tar.gz"
        destination = output_dir / filename
        if destination.exists():
            tmp.unlink()
        else:
            tmp.replace(destination)
        return {"path": destination, "filename": filename, "sha256": digest, "size": destination.stat().st_size}
    finally:
        if tmp.exists():
            tmp.unlink()


def _extract(archive: Path, stage: Path, version: str) -> Path:
    prefix = f"{version}/"
    with tarfile.open(archive, "r:gz") as tar:
        members = tar.getmembers()
        if not members:
            raise ValueError(f"Empty source archive: {archive}")
        for member in members:
            name = PurePosixPath(member.name)
            if name.is_absolute() or ".." in name.parts or not member.name.startswith(prefix):
                raise ValueError(f"Unsafe archive member: {member.name}")
            if not member.isfile():
                raise ValueError(f"Unexpected archive member: {member.name}")
        tar.extractall(stage, members=members, filter="data")
    root = stage / version
    if not (root / "objects.inv").is_file() or not (root / "tutorials" / "objects.inv").is_file():
        raise ValueError(f"Incomplete source archive: {archive}")
    return root


def _download(entry: dict, destination: Path) -> None:
    curl = shutil.which("curl")
    if curl:
        result = subprocess.run(
            [
                curl, "-fsSL", "--retry", "3", "--retry-delay", "2",
                "--connect-timeout", "30", "--max-time", "900",
                "-o", str(destination), entry["url"],
            ],
            capture_output=True, text=True,
        )
        if result.returncode == 0:
            return
    total = entry["size"]
    offset = 0
    for attempt in range(8):
        headers = {"Range": f"bytes={offset}-"} if offset else {}
        try:
            with requests.get(entry["url"], headers=headers, stream=True, timeout=(30, 60)) as response:
                response.raise_for_status()
                if offset and response.status_code != 206:
                    offset = 0
                with destination.open("ab" if offset else "wb") as stream:
                    for chunk in response.iter_content(1024 * 1024):
                        if chunk:
                            stream.write(chunk)
                            offset += len(chunk)
                if offset == total:
                    return
                if offset > total:
                    raise ValueError(f"Source archive exceeds expected size for {entry['filename']}")
        except requests.RequestException:
            if attempt == 7:
                raise
            time.sleep(2 + attempt)
    raise RuntimeError(f"Incomplete source download for {entry['filename']}: {offset}/{total} bytes")


def ensure(version: str | None = None, *, force: bool = False) -> Path:
    """Return a verified local source directory, downloading its pinned archive if needed."""
    version = version or current_version()
    _check_version(version)
    lock = load_lock()
    entry = lock.get(version)
    destination = SOURCES / version
    marker = destination / MARKER
    if destination.is_dir() and not force:
        if entry is None:
            return destination
        if marker.is_file() and marker.read_text(encoding="ascii").strip() == entry["sha256"]:
            return destination
    if entry is None:
        raise FileNotFoundError(f"No pinned source archive for {version} in {LOCK}")
    SOURCES.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=SOURCES, prefix=f".download-{version}-") as tmp_name:
        tmp = Path(tmp_name)
        archive = tmp / "sources.tar.gz"
        _download(entry, archive)
        if archive.stat().st_size != entry["size"]:
            raise ValueError(f"Source archive size mismatch for {version}")
        if _sha256(archive) != entry["sha256"]:
            raise ValueError(f"Source archive checksum mismatch for {version}")
        stage = tmp / "extract"
        stage.mkdir()
        extracted = _extract(archive, stage, version)
        previous = tmp / "previous"
        if destination.exists():
            destination.replace(previous)
        try:
            extracted.replace(destination)
            (destination / MARKER).write_bytes((entry["sha256"] + "\n").encode("ascii"))
        except Exception:
            if destination.exists():
                shutil.rmtree(destination)
            if previous.exists():
                previous.replace(destination)
            raise
    return destination


def _repository(override: str | None = None) -> str:
    if override:
        return override
    remote = subprocess.check_output(["git", "config", "--get", "remote.origin.url"], cwd=ROOT, text=True).strip()
    match = re.search(r"github\.com[:/]([^/]+/[^/]+?)(?:\.git)?$", remote)
    if not match:
        raise ValueError(f"Cannot infer GitHub repository from {remote!r}; pass --repo")
    return match.group(1)


def _gh(*args: str, check: bool = True, capture: bool = False):
    return subprocess.run(["gh", *args], cwd=ROOT, text=True, check=check, capture_output=capture)


def publish(version: str, *, repo: str | None = None, source: Path | None = None, output_dir: Path | None = None) -> dict:
    """Upload an immutable source archive to a GitHub Release and update the lock file."""
    _check_version(version)
    repo = _repository(repo)
    source = source or SOURCES / version
    packed = pack(version, source=source, output_dir=output_dir)
    path = packed["path"]
    digest = packed["sha256"]
    tag = f"sources-{version}-{digest[:16]}"
    existing = _gh("api", f"repos/{repo}/releases/tags/{tag}", check=False, capture=True)
    if existing.returncode == 0:
        assets = json.loads(existing.stdout).get("assets", [])
        if not any(asset["name"] == packed["filename"] for asset in assets):
            _gh("release", "upload", tag, str(path), "--repo", repo)
    else:
        _gh(
            "release", "create", tag, str(path),
            "--repo", repo,
            "--title", f"PyTorch {version} documentation sources",
            "--notes", f"Immutable official documentation source archive for PyTorch {version}. SHA-256: {digest}",
            "--latest=false",
        )
    url = f"https://github.com/{repo}/releases/download/{tag}/{packed['filename']}"
    lock = load_lock()
    lock[version] = {
        "url": url,
        "filename": packed["filename"],
        "sha256": digest,
        "size": packed["size"],
    }
    _write_lock(lock)
    (source / MARKER).write_bytes((digest + "\n").encode("ascii"))
    return lock[version]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    ensure_parser = commands.add_parser("ensure", help="download and verify the pinned source archive")
    ensure_parser.add_argument("version", nargs="?", default=current_version())
    ensure_parser.add_argument("--force", action="store_true")
    pack_parser = commands.add_parser("pack", help="build a deterministic source archive locally")
    pack_parser.add_argument("version")
    pack_parser.add_argument("--source", type=Path)
    pack_parser.add_argument("--output-dir", type=Path)
    publish_parser = commands.add_parser("publish", help="upload a source archive and update sources.lock.json")
    publish_parser.add_argument("version")
    publish_parser.add_argument("--source", type=Path)
    publish_parser.add_argument("--output-dir", type=Path)
    publish_parser.add_argument("--repo")
    args = parser.parse_args(argv)
    if args.action == "ensure":
        print(ensure(args.version, force=args.force))
    elif args.action == "pack":
        result = pack(args.version, source=args.source, output_dir=args.output_dir)
        print(json.dumps({**result, "path": str(result["path"])}, ensure_ascii=False))
    else:
        result = publish(args.version, repo=args.repo, source=args.source, output_dir=args.output_dir)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
