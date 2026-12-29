"""OpenCode Go subscription usage."""

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .coordinator import GoCoordinator, GoEntry

PLATFORMS = [Platform.SENSOR]


async def async_setup_entry(hass: HomeAssistant, entry: GoEntry) -> bool:
    entry.runtime_data = coordinator = GoCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: GoEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
