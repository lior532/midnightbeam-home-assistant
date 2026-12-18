"""Configure a MidnightBeam television."""
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers import selector
from homeassistant.helpers.http import current_request
from homeassistant.helpers.network import NoURLAvailableError, get_url
from homeassistant.setup import async_setup_component
from .api import MidnightBeamAPI, MidnightBeamAuthError, MidnightBeamError, MidnightBeamPairingError
from .const import CONF_KEY, DEFAULT_PORT, DOMAIN
from .pairing import parse_pairing_link
from .frontend_url import https_frontend_origin


class MidnightBeamConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        return self.async_show_menu(step_id="user", menu_options=["pin", "qr_scan", "qr_link", "manual"])

    async def async_step_qr_scan(self, user_input=None):
        """Open a temporary camera page as part of the configuration flow."""
        if user_input is not None:
            self._scanned_link = user_input.get("pairing_link", "")
            return self.async_external_step_done(next_step_id="qr_finish")
        if not await async_setup_component(self.hass, DOMAIN, {}):
            return self.async_abort(reason="scan_unavailable")
        request = current_request.get()
        base_url = None
        if request is not None:
            base_url = https_frontend_origin(request.headers.get("HA-Frontend-Base"), request.headers.get("Origin"))
        if base_url is None:
            try:
                base_url = get_url(self.hass, prefer_external=True, require_ssl=True)
            except NoURLAvailableError:
                return self.async_abort(reason="scan_requires_https")
        token = self.hass.data[DOMAIN]["scan_sessions"].issue(self.flow_id)
        return self.async_external_step(step_id="qr_scan", url=f"{base_url}/midnightbeam/scan.html#{token}")

    async def async_step_qr_finish(self, user_input=None):
        link = getattr(self, "_scanned_link", "")
        self._scanned_link = ""
        return await self.async_step_qr_link({"name": "MidnightBeam", "pairing_link": link})

    def _address_exists(self, host, port):
        return any(entry.data.get("host", "").lower() == host.lower() and entry.data.get("port") == port for entry in self._async_current_entries())

    async def async_step_zeroconf(self, discovery_info):
        """Offer pairing for a device advertised on the local network."""
        host = str(discovery_info.host)
        port = discovery_info.port or DEFAULT_PORT
        if self._address_exists(host, port):
            return self.async_abort(reason="already_configured")
        self._discovered = {"host": host, "port": port, "name": discovery_info.name.split("._midnightbeam", 1)[0]}
        self.context["title_placeholders"] = {"name": self._discovered["name"]}
        return await self.async_step_pin()

    async def async_step_pin(self, user_input=None):
        errors = {}
        discovered = getattr(self, "_discovered", {})
        if user_input is not None:
            host = user_input["host"].strip().lower()
            port = user_input["port"]
            if self._address_exists(host, port):
                return self.async_abort(reason="already_configured")
            pin = user_input["pin"]
            if len(pin) != 4 or not pin.isascii() or not pin.isdigit():
                errors["base"] = "invalid_pin_format"
            else:
                try:
                    client = MidnightBeamAPI(async_get_clientsession(self.hass), host, port, "")
                    key = await client.pair(pin)
                    client.headers["X-Key"] = key
                    await client.state()
                except MidnightBeamPairingError as err:
                    errors["base"] = {"pin": "invalid_pin", "closed": "pairing_closed", "locked": "pairing_locked"}.get(err.reason, "cannot_connect")
                except (MidnightBeamError, ValueError):
                    errors["base"] = "cannot_connect"
                else:
                    await self.async_set_unique_id(f"{host}:{port}")
                    self._abort_if_unique_id_configured()
                    return self.async_create_entry(title=user_input["name"], data={"name": user_input["name"], "host": host, "port": port, CONF_KEY: key})
        schema = vol.Schema({vol.Required("name", default=discovered.get("name", "MidnightBeam")): str, vol.Required("host", default=discovered.get("host", "")): str, vol.Required("port", default=discovered.get("port", DEFAULT_PORT)): vol.All(vol.Coerce(int), vol.Range(min=1, max=65535)), vol.Required("pin"): selector.TextSelector(selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD))})
        return self.async_show_form(step_id="pin", data_schema=schema, errors=errors)

    async def async_step_qr_link(self, user_input=None):
        errors = {}
        if user_input is not None:
            try:
                host, port, key = parse_pairing_link(user_input["pairing_link"])
                if self._address_exists(host, port):
                    return self.async_abort(reason="already_configured")
                await MidnightBeamAPI(async_get_clientsession(self.hass), host, port, key).state()
            except ValueError:
                errors["base"] = "invalid_link"
            except MidnightBeamAuthError:
                errors["base"] = "invalid_auth"
            except MidnightBeamError:
                errors["base"] = "cannot_connect"
            else:
                await self.async_set_unique_id(f"{host}:{port}")
                self._abort_if_unique_id_configured()
                return self.async_create_entry(title=user_input["name"], data={"name": user_input["name"], "host": host, "port": port, CONF_KEY: key})
        schema = vol.Schema({vol.Required("name", default="MidnightBeam"): str, vol.Required("pairing_link"): selector.TextSelector(selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD))})
        return self.async_show_form(step_id="qr_link", data_schema=schema, errors=errors)

    async def async_step_reauth(self, entry_data):
        self._reauth_entry = self.hass.config_entries.async_get_entry(self.context["entry_id"])
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input=None):
        errors = {}
        if user_input is not None:
            data = {**self._reauth_entry.data, CONF_KEY: user_input[CONF_KEY]}
            try:
                await MidnightBeamAPI(async_get_clientsession(self.hass), data["host"], data["port"], data[CONF_KEY]).state()
            except MidnightBeamAuthError:
                errors["base"] = "invalid_auth"
            except MidnightBeamError:
                errors["base"] = "cannot_connect"
            else:
                return self.async_update_reload_and_abort(self._reauth_entry, data=data)
        schema = vol.Schema({vol.Required(CONF_KEY): selector.TextSelector(selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD))})
        return self.async_show_form(step_id="reauth_confirm", data_schema=schema, errors=errors)

    async def async_step_manual(self, user_input=None):
        errors = {}
        if user_input is not None:
            host = user_input["host"].strip().lower()
            user_input["host"] = host
            await self.async_set_unique_id(f"{host}:{user_input['port']}")
            self._abort_if_unique_id_configured()
            try:
                await MidnightBeamAPI(async_get_clientsession(self.hass), host, user_input["port"], user_input[CONF_KEY]).state()
            except MidnightBeamAuthError:
                errors["base"] = "invalid_auth"
            except (MidnightBeamError, ValueError):
                errors["base"] = "cannot_connect"
            else:
                return self.async_create_entry(title=user_input["name"], data=user_input)
        schema = vol.Schema({vol.Required("name", default="MidnightBeam"): str, vol.Required("host"): str, vol.Required("port", default=DEFAULT_PORT): vol.All(vol.Coerce(int), vol.Range(min=1, max=65535)), vol.Required(CONF_KEY): selector.TextSelector(selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD))})
        return self.async_show_form(step_id="manual", data_schema=schema, errors=errors)
