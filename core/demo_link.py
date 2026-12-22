"""The address that phones can use to open this app (set only in demo mode)."""

_url = None


def set_url(url):
    global _url
    _url = url


def get_url():
    """Return the demo address, or None when the app is not in demo mode."""
    return _url
