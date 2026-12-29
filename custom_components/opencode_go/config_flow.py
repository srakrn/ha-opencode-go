"""UI setup and credential replacement."""

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_API_KEY
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)

from .api import AccessError, UsageError, fetch
from .const import DEFAULT_INTERVAL, DOMAIN, INTERVAL, NAME


class GoConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    async def async_step_user(self, user_input=None):
        self._async_abort_entries_match()
        return await self._key_form("user", user_input)

    async def async_step_reauth(self, entry_data):
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input=None):
        return await self._key_form("reauth_confirm", user_input)

    async def _key_form(self, step, data):
        errors = {}
        if data is not None:
            key = data[CONF_API_KEY].strip()
            try:
                await fetch(async_get_clientsession(self.hass), key)
            except AccessError as err:
                errors["base"] = str(err)
            except UsageError:
                errors["base"] = "cannot_connect"
            else:
                if step == "reauth_confirm":
                    return self.async_update_reload_and_abort(
                        self._get_reauth_entry(),
                        data_updates={CONF_API_KEY: key},
                        reload_even_if_entry_is_unchanged=True,
                    )
                return self.async_create_entry(title=NAME, data={CONF_API_KEY: key})
        return self.async_show_form(
            step_id=step,
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_API_KEY): TextSelector(
                        TextSelectorConfig(type=TextSelectorType.PASSWORD)
                    )
                }
            ),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return OptionsFlow()


class OptionsFlow(config_entries.OptionsFlowWithReload):
    async def async_step_init(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(data=user_input)
        minutes = self.config_entry.options.get(INTERVAL, DEFAULT_INTERVAL)
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(INTERVAL, default=minutes): vol.All(
                        vol.Coerce(int), vol.Range(min=1, max=1440)
                    )
                }
            ),
        )
