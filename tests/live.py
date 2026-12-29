"""Run against a temporary installation with a real Go API key."""

import asyncio
import os
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from homeassistant import bootstrap, loader
from homeassistant.const import CONF_API_KEY
from homeassistant.core import HomeAssistant

DOMAIN = "opencode_go"


async def check_live_entities(hass):
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": "user"}, data={CONF_API_KEY: os.environ["API"]}
    )
    await hass.async_block_till_done()
    assert result["type"] == "create_entry"
    states = [
        state
        for state in hass.states.async_all("sensor")
        if state.entity_id.startswith("sensor.opencode_go_")
    ]
    print("Live Home Assistant entities:", sorted(s.entity_id for s in states))
    assert len(states) == 9
    for window in ("5_hour", "weekly", "monthly"):
        prefix = f"sensor.opencode_go_{window}_"
        assert (
            sum(int(hass.states.get(prefix + m).state) for m in ("used", "remaining"))
            == 100
        )
        assert datetime.fromisoformat(hass.states.get(prefix + "reset").state).tzinfo
    assert await hass.config_entries.async_unload(result["result"].entry_id)


async def main(directory):
    hass = HomeAssistant(directory)
    loader.async_setup(hass)
    try:
        assert await bootstrap.async_from_config_dict({}, hass)
        await hass.async_start()
        await check_live_entities(hass)
    finally:
        await hass.async_stop(force=True)


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        with ZipFile("opencode_go.zip") as package:
            package.extractall(Path(directory) / "custom_components" / DOMAIN)
        asyncio.run(main(directory))
