"""Switch platform for Whirlpool Sixth Sense ovens."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import WhirlpoolConfigEntry
from .entity import WhirlpoolOvenEntity
from .oven_adapter import TourmalineOvenAdapter


async def async_setup_entry(
    hass: HomeAssistant,
    entry: WhirlpoolConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up Whirlpool oven switch entities."""
    async_add_entities(
        WhirlpoolControlLockSwitch(oven) for oven in entry.runtime_data.ovens
    )


class WhirlpoolControlLockSwitch(WhirlpoolOvenEntity, SwitchEntity):
    """Control panel lock switch for a Whirlpool oven."""

    _attr_translation_key = "control_lock"
    _attr_icon = "mdi:lock"

    def __init__(self, oven: TourmalineOvenAdapter) -> None:
        super().__init__(oven, "control_lock")

    @property
    def is_on(self) -> bool | None:
        return self._oven.control_locked

    async def async_turn_on(self, **kwargs: Any) -> None:
        self._ensure_ok(await self._oven.set_control_locked(True))

    async def async_turn_off(self, **kwargs: Any) -> None:
        self._ensure_ok(await self._oven.set_control_locked(False))
