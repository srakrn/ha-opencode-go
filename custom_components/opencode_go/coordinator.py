"""Shared quota polling."""

import logging
from datetime import timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_API_KEY
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import AccessError, Meter, UsageError, fetch
from .const import DEFAULT_INTERVAL, DOMAIN, INTERVAL


class GoCoordinator(DataUpdateCoordinator[dict[str, Meter]]):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(
            hass,
            logging.getLogger(__name__),
            name=DOMAIN,
            config_entry=entry,
            update_interval=timedelta(
                minutes=entry.options.get(INTERVAL, DEFAULT_INTERVAL)
            ),
            always_update=False,
        )
        self.key = entry.data[CONF_API_KEY]

    async def _async_update_data(self) -> dict[str, Meter]:
        try:
            return await fetch(async_get_clientsession(self.hass), self.key)
        except AccessError as err:
            raise ConfigEntryAuthFailed(str(err)) from err
        except UsageError as err:
            raise UpdateFailed(str(err)) from err


type GoEntry = ConfigEntry[GoCoordinator]
