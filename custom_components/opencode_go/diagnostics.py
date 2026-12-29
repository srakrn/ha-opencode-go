"""Only include non-sensitive polling metadata."""

from homeassistant.core import HomeAssistant

from .coordinator import GoEntry


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: GoEntry
) -> dict:
    coordinator = entry.runtime_data
    return {
        "last_update_success": coordinator.last_update_success,
        "interval_seconds": coordinator.update_interval.total_seconds(),
    }
