"""MidnightBeam integration."""
from pathlib import Path
import voluptuous as vol
from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from .api import MidnightBeamAPI
from .const import CONF_KEY, DOMAIN, PLATFORMS
from .coordinator import MidnightBeamCoordinator
from .qr_view import MidnightBeamScanView
from .scan_session import ScanSessions


async def async_setup(hass, config):
    await hass.http.async_register_static_paths([
        StaticPathConfig("/midnightbeam/card.js", str(Path(__file__).parent / "frontend" / "midnightbeam-card.js"), False),
        StaticPathConfig("/midnightbeam/scan.html", str(Path(__file__).parent / "frontend" / "scan.html"), False),
        StaticPathConfig("/midnightbeam/scan.js", str(Path(__file__).parent / "frontend" / "scan.js"), False),
    ])
    hass.data.setdefault(DOMAIN, {})["scan_sessions"] = ScanSessions()
    hass.http.register_view(MidnightBeamScanView())
    add_extra_js_url(hass, "/midnightbeam/card.js?v=0.2.2")

    async def apply_preset(call):
        entry = hass.config_entries.async_get_entry(call.data["entry_id"])
        if not entry or entry.domain != DOMAIN or not hasattr(entry, "runtime_data"):
            raise HomeAssistantError("MidnightBeam device is not available")
        presets = {"day": {"on": True, "bright": 100, "red": 0, "temp": 6500}, "evening": {"on": True, "bright": 60, "red": 15, "temp": 3000}, "night": {"on": True, "bright": 25, "red": 35, "temp": 1800}}
        await entry.runtime_data.set_values(presets[call.data["preset"]])

    hass.services.async_register(DOMAIN, "apply_preset", apply_preset, schema=vol.Schema({vol.Required("entry_id"): str, vol.Required("preset"): vol.In(["day", "evening", "night"])}))
    return True


async def async_setup_entry(hass, entry):
    api = MidnightBeamAPI(async_get_clientsession(hass), entry.data["host"], entry.data["port"], entry.data[CONF_KEY])
    coordinator = MidnightBeamCoordinator(hass, api)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
