"""Quota sensors."""

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.const import PERCENTAGE
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, NAME, WINDOWS
from .coordinator import GoCoordinator, GoEntry

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: GoEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    async_add_entities(
        QuotaSensor(entry, window, metric)
        for window in WINDOWS
        for metric in ("used", "remaining", "reset")
    )


class QuotaSensor(CoordinatorEntity[GoCoordinator], SensorEntity):
    _attr_has_entity_name = True

    def __init__(self, entry: GoEntry, window: str, metric: str) -> None:
        super().__init__(entry.runtime_data)
        self.window = window
        self.metric = metric
        self._attr_translation_key = f"{window}_{metric}"
        self._attr_unique_id = f"{entry.entry_id}_{window}_{metric}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=NAME,
            entry_type=DeviceEntryType.SERVICE,
            manufacturer="OpenCode",
            configuration_url="https://opencode.ai/console",
        )
        if metric == "reset":
            self._attr_device_class = SensorDeviceClass.TIMESTAMP
        else:
            self._attr_native_unit_of_measurement = PERCENTAGE
            self._attr_state_class = SensorStateClass.MEASUREMENT

    @property
    def native_value(self):
        meter = self.coordinator.data[self.window]
        if self.metric == "reset":
            return meter.reset
        return meter.used if self.metric == "used" else 100 - meter.used
