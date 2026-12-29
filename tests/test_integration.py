from datetime import UTC, datetime
from unittest.mock import patch

import pytest
from homeassistant.const import CONF_API_KEY

from custom_components.opencode_go.api import AccessError, Meter, UsageError
from custom_components.opencode_go.const import DOMAIN, WINDOWS
from custom_components.opencode_go.diagnostics import async_get_config_entry_diagnostics

pytestmark = pytest.mark.usefixtures("enable_custom_integrations")


async def test_lifecycle(hass):
    data = {w: Meter(30, datetime(2027, 1, 1, tzinfo=UTC)) for w in WINDOWS}
    with (
        patch("custom_components.opencode_go.config_flow.fetch") as validate,
        patch(
            "custom_components.opencode_go.coordinator.fetch", return_value=data
        ) as poll,
    ):
        flow = hass.config_entries.flow
        result = await flow.async_init(DOMAIN, context={"source": "user"})
        assert result["type"] == "form"
        validate.side_effect = AccessError("invalid_auth")
        result = await flow.async_configure(result["flow_id"], {CONF_API_KEY: "bad"})
        assert result["errors"]["base"] == "invalid_auth"
        validate.side_effect = None
        result = await flow.async_configure(result["flow_id"], {CONF_API_KEY: "secret"})
        await hass.async_block_till_done()
        entry = result["result"]
        assert len(hass.states.async_all("sensor")) == 9
        entity = "sensor.opencode_go_weekly_remaining"
        assert hass.states.get(entity).state == "70"
        assert "secret" not in str(
            await async_get_config_entry_diagnostics(hass, entry)
        )
        poll.side_effect = UsageError("offline")
        await entry.runtime_data.async_refresh()
        assert hass.states.get(entity).state == "unavailable"
        poll.side_effect = None
        options = hass.config_entries.options
        form = await options.async_init(entry.entry_id)
        await options.async_configure(form["flow_id"], {"poll_minutes": 10})
        await hass.async_block_till_done()
        assert entry.runtime_data.update_interval.total_seconds() == 600
        assert hass.states.get(entity).state == "70"
        poll.side_effect = AccessError("invalid_auth")
        await entry.runtime_data.async_refresh()
        await hass.async_block_till_done()
        (reauth,) = flow.async_progress_by_handler(DOMAIN)
        poll.side_effect = None
        result = await flow.async_configure(reauth["flow_id"], {CONF_API_KEY: "new"})
        await hass.async_block_till_done()
        assert result["reason"] == "reauth_successful"
        assert entry.data[CONF_API_KEY] == "new"
        assert hass.states.get(entity).state == "70"
        assert await hass.config_entries.async_unload(entry.entry_id)
