"""One-use callback for an external QR scanner."""
from aiohttp import web
from homeassistant.components.http import KEY_HASS, HomeAssistantView
from .const import DOMAIN
from .pairing import parse_pairing_link


class MidnightBeamScanView(HomeAssistantView):
    url = "/api/midnightbeam/scan"
    name = "api:midnightbeam:scan"
    requires_auth = False

    async def post(self, request):
        if request.headers.get("Sec-Fetch-Site") not in ("same-origin", "none"):
            return web.Response(status=403)
        if request.content_length is None or request.content_length > 4096:
            return web.Response(status=400)
        try:
            data = await request.json()
            if not isinstance(data, dict):
                raise ValueError
            link = data.get("link")
            if not isinstance(link, str) or len(link) > 2048:
                raise ValueError
            parse_pairing_link(link)
            hass = request.app[KEY_HASS]
            flow_id = hass.data[DOMAIN]["scan_sessions"].consume(data.get("token"))
            if flow_id is None:
                return web.Response(status=403)
            await hass.config_entries.flow.async_configure(flow_id, {"pairing_link": link})
        except (ValueError, TypeError, KeyError):
            return web.Response(status=400)
        return web.json_response({"ok": True}, headers={"Cache-Control": "no-store"})
