"""Screen filter switch."""
from homeassistant.components.switch import SwitchEntity
from .entity import MidnightBeamEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([MidnightBeamSwitch(entry.runtime_data, entry)])


class MidnightBeamSwitch(MidnightBeamEntity, SwitchEntity):
    _attr_name = "Screen filter"
    _attr_icon = "mdi:monitor-shimmer"
    def __init__(self, coordinator, entry):
        super().__init__(coordinator, entry, "filter")

    @property
    def is_on(self):
        return self.coordinator.data.get("on")

    async def async_turn_on(self, **kwargs):
        await self.coordinator.set_values({"on": True})

    async def async_turn_off(self, **kwargs):
        await self.coordinator.set_values({"on": False})
