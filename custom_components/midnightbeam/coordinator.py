"""Shared device polling."""
from datetime import timedelta
import logging
from homeassistant.config_entries import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from .api import MidnightBeamAuthError, MidnightBeamError
from .const import DOMAIN


class MidnightBeamCoordinator(DataUpdateCoordinator):
    def __init__(self, hass, api):
        super().__init__(hass, logger=logging.getLogger(__name__), name=DOMAIN, update_interval=timedelta(seconds=10))
        self.api = api

    async def _async_update_data(self):
        try:
            return await self.api.state()
        except MidnightBeamAuthError as err:
            raise ConfigEntryAuthFailed("Pairing key rejected") from err
        except MidnightBeamError as err:
            raise UpdateFailed("Cannot reach MidnightBeam") from err

    async def set_values(self, values):
        await self.api.set(values)
        await self.async_request_refresh()
