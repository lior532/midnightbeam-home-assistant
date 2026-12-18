"""Validate the browser-provided Home Assistant frontend origin."""
from urllib.parse import urlsplit


def https_frontend_origin(value, origin=None):
    """Accept an HTTPS origin, and compare Origin when the browser supplies it."""
    try:
        parsed = urlsplit(value)
        if (parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password
                or parsed.path not in ("", "/") or parsed.query or parsed.fragment
                or parsed.port == 0):
            return None
        if origin:
            other = urlsplit(origin)
            if (other.scheme != "https" or other.username or other.password
                    or other.path not in ("", "/") or other.query or other.fragment
                    or other.hostname != parsed.hostname or (other.port or 443) != (parsed.port or 443)):
                return None
        return value.rstrip("/")
    except (ValueError, TypeError):
        return None
