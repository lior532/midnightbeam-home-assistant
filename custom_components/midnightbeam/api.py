"""Local MidnightBeam API client."""
import asyncio
import aiohttp
from yarl import URL


class MidnightBeamError(Exception):
    """Communication or response error."""


class MidnightBeamAuthError(MidnightBeamError):
    """Pairing key rejected."""


class MidnightBeamPairingError(MidnightBeamError):
    """Pairing failed with a known reason."""

    def __init__(self, reason):
        self.reason = reason if reason in ("pin", "closed", "locked") else "unknown"
        super().__init__(self.reason)


class MidnightBeamAPI:
    def __init__(self, session, host, port, key):
        self.session = session
        self.url = URL.build(scheme="http", host=host, port=port)
        self.headers = {"X-Key": key}

    async def _request(self, method, path, payload=None):
        try:
            async with asyncio.timeout(5):
                async with self.session.request(method, self.url / "api" / path, headers=self.headers, json=payload, allow_redirects=False) as response:
                    if response.status in (401, 403):
                        raise MidnightBeamAuthError("Pairing key rejected")
                    if 300 <= response.status < 400:
                        raise MidnightBeamError("Unexpected redirect")
                    response.raise_for_status()
                    data = await response.json(content_type=None)
                    if not isinstance(data, dict):
                        raise MidnightBeamError("Unexpected response")
                    return data
        except MidnightBeamError:
            raise
        except (aiohttp.ClientError, asyncio.TimeoutError, ValueError) as err:
            raise MidnightBeamError("Cannot communicate with MidnightBeam") from err

    async def state(self):
        data = await self._request("GET", "state")
        if not all(k in data for k in ("on", "bright", "red", "temp")):
            raise MidnightBeamError("Invalid state response")
        return data

    async def set(self, values):
        return await self._request("POST", "set", values)

    async def pair(self, pin):
        """Exchange a four-digit PIN once, without retrying it."""
        try:
            async with asyncio.timeout(5):
                async with self.session.post(self.url / "api" / "pair", json={"pin": pin}, allow_redirects=False) as response:
                    if 300 <= response.status < 400:
                        raise MidnightBeamError("Unexpected redirect")
                    if response.status == 403:
                        data = await response.json(content_type=None)
                        raise MidnightBeamPairingError(data.get("error", "unknown") if isinstance(data, dict) else "unknown")
                    response.raise_for_status()
                    data = await response.json(content_type=None)
                    key = data.get("k") if isinstance(data, dict) else None
                    if not isinstance(key, str) or not key or len(key) > 256:
                        raise MidnightBeamError("Invalid pairing response")
                    return key
        except MidnightBeamError:
            raise
        except (aiohttp.ClientError, asyncio.TimeoutError, ValueError) as err:
            raise MidnightBeamError("Cannot communicate with MidnightBeam") from err
