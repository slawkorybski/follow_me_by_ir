"""Select platform for Follow Me by IR."""
from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_NAME, EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import CONF_TEMPERATURE_ENTITY_ID, DOMAIN
from .coordinator import DeviceUpdateCoordinator

DEFAULT_NAME = "FollowMe by IR"


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the temperature source selector."""
    coordinator = hass.data[DOMAIN][config_entry.entry_id]
    name = config_entry.options.get(CONF_NAME, DEFAULT_NAME)
    async_add_entities(
        [TemperatureSourceSelect(config_entry, coordinator, name)]
    )


class TemperatureSourceSelect(SelectEntity):
    """Select which sensor supplies the temperature to send."""

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(
        self,
        config_entry: ConfigEntry,
        coordinator: DeviceUpdateCoordinator,
        name: str,
    ) -> None:
        self._config_entry = config_entry
        self._coordinator = coordinator
        self._name = name
        self._attr_unique_id = f"{coordinator.device.id}_temperature_entity_id"

    @property
    def name(self) -> str:
        """Return the selector name."""
        return f"{self._name} temperature source"

    @property
    def device_info(self) -> dict:
        """Return device registry information."""
        return {
            "identifiers": {
                (DOMAIN, self._coordinator.device.id)
            },
        }

    @property
    def options(self) -> list[str]:
        """Return available sensor entity IDs."""
        options = self.hass.states.async_entity_ids("sensor")
        selected_entity_id = self.current_option
        if selected_entity_id and selected_entity_id not in options:
            options.append(selected_entity_id)
        return sorted(options)

    @property
    def current_option(self) -> str | None:
        """Return the configured temperature sensor."""
        return self._config_entry.options.get(CONF_TEMPERATURE_ENTITY_ID)

    async def async_select_option(self, option: str) -> None:
        """Save the selected sensor and reload the integration."""
        if option not in self.options:
            raise ValueError(f"Unknown temperature sensor: {option}")

        options = {
            **self._config_entry.options,
            CONF_TEMPERATURE_ENTITY_ID: option,
        }
        self.hass.config_entries.async_update_entry(
            self._config_entry,
            options=options,
        )
