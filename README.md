# OpenCode Go for Home Assistant

Monitor one OpenCode Go subscription on Home Assistant Core 2026.10.4 or later.
This independent custom integration reads the [Go usage API](https://opencode.ai/docs/go/#usage).
It sends no prompts and makes no inference requests.

## Install

**HACS (recommended):** In HACS, open **⋮ → Custom repositories**, add
`https://github.com/srakrn/ha-opencode-go` as an **Integration**. Open
**OpenCode Go**, pick the release version you want (the latest published
release is selected by default), download it and restart Home Assistant.

**Manual:** Download `opencode_go.zip` from the matching
[GitHub release](https://github.com/srakrn/ha-opencode-go/releases) and extract
it into `/config/custom_components/opencode_go/`. Alternatively, copy
`custom_components/opencode_go` from the tagged source into your configuration's
`custom_components` folder. Check that `manifest.json` is directly inside
`opencode_go/`, then restart Home Assistant.

## Configure

1. Open **Settings → Devices & services → Add integration → OpenCode Go**.
2. Enter a dedicated API key from the [OpenCode Console](https://opencode.ai/console)
   covered by your Go plan. Go Teams requires a member's personal key.
3. Open the service device to see all nine sensors. Use **Configure** to change
   polling from the default 5 minutes (range: 1–1440 minutes).

Home Assistant stores the key in its config entry. Protect your configuration
and backups. Diagnostics include only polling interval and update success.
No `.env` file is needed in Home Assistant.

## Sensors

| Limit | Used (%) | Remaining (%) | Reset timestamp |
| --- | --- | --- | --- |
| 5-hour | `sensor.opencode_go_5_hour_used` | `sensor.opencode_go_5_hour_remaining` | `sensor.opencode_go_5_hour_reset` |
| Weekly | `sensor.opencode_go_weekly_used` | `sensor.opencode_go_weekly_remaining` | `sensor.opencode_go_weekly_reset` |
| Monthly | `sensor.opencode_go_monthly_used` | `sensor.opencode_go_monthly_remaining` | `sensor.opencode_go_monthly_reset` |

One request updates all windows. Remaining is 100 minus used. Percentages support
long-term statistics. Reset timestamps come directly from Go and display in your
local time zone. Before the first request in a 5-hour window, Go returns a reset
five hours from now, so that timestamp can move with each refresh.

### Example automation

Paste into a new automation's YAML editor. Adjust the entity ID if you renamed it.

```yaml
alias: OpenCode Go weekly quota low
triggers:
  - trigger: numeric_state
    entity_id: sensor.opencode_go_weekly_remaining
    below: 10
actions:
  - action: persistent_notification.create
    data:
      title: OpenCode Go
      message: Less than 10% of your weekly allowance remains.
```

## Troubleshooting

- **Authentication required:** Check the key (401) and active subscription (403).
  Follow the reauthentication prompt for the same account. Go usage responses
  contain no account identifier, so switching keys can mix history. Remove the
  integration before changing accounts.
- **Unavailable sensors:** Check network connectivity and Go service status.
  After a timeout, rate limit or invalid response, polling retries automatically.
  Increase the polling interval if rate limits persist.
- **Remove:** Delete the entry under Devices & services, uninstall the files,
  restart Home Assistant and revoke the dedicated key in OpenCode Console.

## Development and releases

From the repository root with [uv](https://docs.astral.sh/uv/):

```sh
uvx ruff check .
uvx ruff format --check .
uv run --no-project -p 3.14 --with pytest-homeassistant-custom-component==0.13.375 pytest -q
git archive --format=zip --output=opencode_go.zip HEAD:custom_components/opencode_go
```

Optional live check: put `API=your-key` in the ignored local `.env` and run
`uv run --env-file .env --no-project -p 3.14 --with homeassistant==2026.12.4 python tests/live.py`.
This loads the ZIP into a temporary Home Assistant configuration and checks all
nine states. CI runs offline tests without the key.

For releases, update the manifest's semantic version and `CHANGELOG.md`, commit,
then push a matching `vX.Y.Z` tag. CI checks Hassfest, HACS (excluding brand
registration), lint and tests before publishing the GitHub release with the ZIP.
The published GitHub releases are what HACS shows in its version selector; the
default branch is hidden so users install tagged releases. The GitHub repository
must have a description, topics and issues enabled for HACS validation.

Licensed under the [MIT License](LICENSE).
