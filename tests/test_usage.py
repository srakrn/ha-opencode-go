from datetime import UTC
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from aiohttp import ClientSession

from custom_components.opencode_go import config_flow
from custom_components.opencode_go.api import AccessError, UsageError, fetch
from custom_components.opencode_go.const import WINDOWS
from custom_components.opencode_go.sensor import async_setup_entry


@pytest.fixture
def session():
    session = MagicMock(spec=ClientSession)
    response = session.get.return_value.__aenter__.return_value
    response.status = 200
    response.json.return_value = {
        "usage": {
            w: {"percent": p, "resetsAt": "2027-01-01T01:00:00+01:00"}
            for w, p in zip(WINDOWS, [0, 37, 100], strict=True)
        }
    }
    return session


async def test_sensors(session):
    assert config_flow.GoConfigFlow.VERSION == 1
    data = await fetch(session, "test")
    session.get.assert_called_once()
    entry = SimpleNamespace(entry_id="abc", runtime_data=SimpleNamespace(data=data))
    sensors = []
    await async_setup_entry(None, entry, sensors.extend)
    assert len({s.unique_id for s in sensors}) == 9
    for i, percent in enumerate([0, 37, 100]):
        used, remaining, reset = sensors[i * 3 : i * 3 + 3]
        assert used.native_value == percent
        assert remaining.native_value == 100 - percent
        assert reset.native_value.tzinfo == UTC
        assert reset.native_value.hour == 0


@pytest.mark.parametrize("status", [401, 403, 429, 500])
async def test_errors(session, status):
    session.get.return_value.__aenter__.return_value.status = status
    with pytest.raises(AccessError if status in (401, 403) else UsageError):
        await fetch(session, "test")


@pytest.mark.parametrize(
    "meter",
    [
        {},
        {"percent": 101, "resetsAt": "2027-01-01T00:00Z"},
        {"percent": 30, "resetsAt": "2027-01-01"},
        {"percent": True, "resetsAt": "2027-01-01T00:00Z"},
    ],
)
async def test_invalid(session, meter):
    response = session.get.return_value.__aenter__.return_value
    response.json.return_value["usage"]["weekly"] = meter
    with pytest.raises(UsageError):
        await fetch(session, "test")
