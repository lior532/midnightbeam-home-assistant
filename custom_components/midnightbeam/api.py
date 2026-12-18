"""Local MidnightBeam API client."""
import asyncio
import aiohttp
from yarl import URL


class MidnightBeamError(Exception):
    """Communication or response error."""


class MidnightBeamAuthError(MidnightBeamError):
    """Pairing key rejected."""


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
