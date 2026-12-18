"""Short-lived, one-use capabilities for the QR setup screen."""
import secrets
import time


class ScanSessions:
    def __init__(self):
        self._sessions = {}

    def issue(self, flow_id):
        now = time.monotonic()
        self._sessions = {key: item for key, item in self._sessions.items() if item[1] > now and item[0] != flow_id}
        token = secrets.token_urlsafe(32)
        self._sessions[token] = (flow_id, now + 300)
        return token

    def consume(self, token):
        if not isinstance(token, str) or len(token) > 128:
            return None
        session = self._sessions.pop(token, None)
        if not session or session[1] <= time.monotonic():
            return None
        return session[0]
