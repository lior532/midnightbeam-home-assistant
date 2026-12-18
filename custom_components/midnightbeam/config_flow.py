"""Configure a MidnightBeam television."""
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers import selector
from .api import MidnightBeamAPI, MidnightBeamAuthError, MidnightBeamError
from .const import CONF_KEY, DEFAULT_PORT, DOMAIN


class MidnightBeamConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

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

    async def async_step_user(self, user_input=None):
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
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)
