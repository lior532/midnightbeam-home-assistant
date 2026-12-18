"""Redacted integration diagnostics."""
async def async_get_config_entry_diagnostics(hass, entry):
    """Return state flags only, without network details or credentials."""
    data = entry.runtime_data.data or {}
    return {"available": entry.runtime_data.last_update_success, "clamped": data.get("clamped"), "blocked": data.get("blocked")}
