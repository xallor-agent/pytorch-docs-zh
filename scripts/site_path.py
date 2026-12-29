"""Deployment path helpers for official docs, tutorial, and C++ API URLs."""
import os
import re
from pathlib import Path
from posixpath import dirname, relpath


ROOT = Path(__file__).resolve().parents[1]


def version():
    return (ROOT / 'VERSION').read_text(encoding='utf8').strip()


def base_path():
    value = (os.environ.get('DOC_BASE') or f'/docs/{version()}/').strip()
    if not value:
        value = f'/docs/{version()}/'
    if not value.startswith('/'):
        value = '/' + value
    if not value.endswith('/'):
        value += '/'
    if not re.fullmatch(r'/(?:[A-Za-z0-9][A-Za-z0-9._-]*/)*', value):
        raise ValueError(f'Invalid DOC_BASE: {value!r}')
    return value


def site_url_path(path):
    """Return a root-relative docs path under the configured deployment base."""
    return base_path() + path.lstrip('/')


def tutorial_base():
    return '/tutorials/'


def cppdocs_base():
    return '/cppdocs/'


def public_path(path):
    """Return a site-root-relative output path for an inventory path."""
    path = path.lstrip('/')
    if path.startswith(('tutorials/', 'cppdocs/')):
        return path
    return base_path().lstrip('/') + path


def public_url_path(path):
    return '/' + public_path(path)


def page_relative(page, destination):
    """Return a relative link from a page to another inventory path's output."""
    return relpath(public_path(destination), dirname(public_path(page)) or '.')


def archive_build():
    return os.environ.get('DOC_ARCHIVE') == '1'
