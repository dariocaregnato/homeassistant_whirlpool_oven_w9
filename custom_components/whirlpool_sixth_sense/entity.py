"""Base entity class for Whirlpool Sixth Sense."""

from __future__ import annotations

from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import Entity

from .const import DOMAIN, MANUFACTURER
from .oven_adapter import TourmalineOvenAdapter


class WhirlpoolOvenEntity(Entity):
    """Shared base class for all Whirlpool Sixth Sense oven entities."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, oven: TourmalineOvenAdapter, unique_id_suffix: str) -> None:
        self._oven = oven
        self._attr_unique_id = f"{oven.said}_{unique_id_suffix}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, oven.said)},
            name=oven.name,
            manufacturer=MANUFACTURER,
            model=oven.data_model,
            model_id=oven.model_number,
            serial_number=oven.serial_number,
        )

    @property
    def available(self) -> bool:
        """Return True if the appliance is online."""
        return self._oven.online

    def _handle_oven_update(self) -> None:
        """Push state update into Home Assistant."""
        self.schedule_update_ha_state()

    async def async_added_to_hass(self) -> None:
        """Register WebSocket/API update callback."""
        self._oven.register_callback(self._handle_oven_update)

    async def async_will_remove_from_hass(self) -> None:
        """Cleanly unregister callback on unload/removal."""
        self._oven.unregister_callback(self._handle_oven_update)

    @staticmethod
    def _ensure_ok(result: bool) -> None:
        if not result:
            raise HomeAssistantError(
                "Comando rifiutato o fallito dal cloud Whirlpool."
            )
