"""Deployment path helpers for root and versioned static builds."""
import os
from posixpath import dirname, relpath


def base_path():
    value = (os.environ.get('DOC_BASE') or '/').strip()
    if not value:
        value = '/'
    if not value.startswith('/'):
        value = '/' + value
    if not value.endswith('/'):
        value += '/'
    if '..' in value.split('/'):
        raise ValueError(f'Invalid DOC_BASE: {value!r}')
    return value


def site_url_path(path):
    """Return a root-relative site path under the configured deployment base."""
    return base_path() + path.lstrip('/')


def page_relative(page, destination):
    """Return a relative link from a page to a site-root inventory path."""
    return relpath(destination, dirname(page) or '.')
