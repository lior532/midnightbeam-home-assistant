"""Parse MidnightBeam QR links without logging credentials."""
from urllib.parse import parse_qs, urlsplit


def parse_pairing_link(value):
    """Accept only the documented HTTP QR link and return connection details."""
    try:
        url = urlsplit(value.strip())
        fragment = parse_qs(url.fragment, strict_parsing=True)
        keys = fragment.get("k", [])
        port = url.port or 8765
        if (url.scheme != "http" or not url.hostname or url.username or url.password
                or url.path not in ("", "/") or url.query or set(fragment) != {"k"}
                or len(keys) != 1 or not keys[0] or len(keys[0]) > 256):
            raise ValueError("Invalid pairing link")
        return url.hostname, port, keys[0]
    except (ValueError, TypeError) as err:
        raise ValueError("Invalid pairing link") from err
