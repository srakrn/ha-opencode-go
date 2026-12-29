"""Read the three Go quota windows in one request."""

from dataclasses import dataclass
from datetime import UTC, datetime

from aiohttp import ClientError, ClientSession, ClientTimeout

from .const import WINDOWS

URL = "https://opencode.ai/inference/go/v1/usage"


class AccessError(Exception):
    """Invalid key or missing Go entitlement."""


class UsageError(Exception):
    """Temporary service or response error."""


@dataclass(frozen=True)
class Meter:
    used: int
    reset: datetime


def parse_meter(raw: dict) -> Meter:
    used = raw["percent"]
    reset = datetime.fromisoformat(raw["resetsAt"])
    if type(used) is not int or not 0 <= used <= 100 or reset.tzinfo is None:
        raise ValueError
    return Meter(used, reset.astimezone(UTC))


async def fetch(session: ClientSession, key: str) -> dict[str, Meter]:
    if not key or not key.isascii() or not key.isprintable() or " " in key:
        raise AccessError("invalid_auth")
    try:
        async with session.get(
            URL,
            headers={"Authorization": f"Bearer {key}", "User-Agent": "HA-OpenCode-Go"},
            timeout=ClientTimeout(total=15),
            allow_redirects=False,
        ) as response:
            if response.status == 401:
                raise AccessError("invalid_auth")
            if response.status == 403:
                raise AccessError("no_subscription")
            if response.status != 200:
                raise UsageError(f"Usage endpoint returned HTTP {response.status}")
            usage = (await response.json())["usage"]
            return {window: parse_meter(usage[window]) for window in WINDOWS}
    except ClientError, TimeoutError, ValueError, TypeError, KeyError:
        raise UsageError("Could not read OpenCode Go usage") from None
