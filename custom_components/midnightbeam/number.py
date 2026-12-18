"""Filter controls."""
from homeassistant.components.number import NumberEntity, NumberMode
from .entity import MidnightBeamEntity

CONTROLS = (("bright", "Brightness", 5, 100, 1, "%"), ("red", "Warm filter", 0, 100, 1, "%"), ("temp", "Color temperature", 1000, 6500, 100, "K"))


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(MidnightBeamNumber(entry.runtime_data, entry, *control) for control in CONTROLS)


class MidnightBeamNumber(MidnightBeamEntity, NumberEntity):
    _attr_mode = NumberMode.SLIDER
    def __init__(self, coordinator, entry, key, name, minimum, maximum, step, unit):
        super().__init__(coordinator, entry, key)
        self.key = key
        self._attr_name = name
        self._attr_native_min_value = minimum
        self._attr_native_max_value = maximum
        self._attr_native_step = step
        self._attr_native_unit_of_measurement = unit

    @property
    def native_value(self):
        return self.coordinator.data.get(self.key)

    async def async_set_native_value(self, value):
        await self.coordinator.set_values({self.key: int(value)})
