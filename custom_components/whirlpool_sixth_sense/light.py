"""Light platform for Whirlpool Sixth Sense ovens."""

from __future__ import annotations

from typing import Any

from homeassistant.components.light import ColorMode, LightEntity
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
    """Set up Whirlpool oven light entities."""
    async_add_entities(
        WhirlpoolOvenLight(oven) for oven in entry.runtime_data.ovens
    )


class WhirlpoolOvenLight(WhirlpoolOvenEntity, LightEntity):
    """Interior cavity light for a Whirlpool oven."""

    _attr_translation_key = "oven_light"
    _attr_color_mode = ColorMode.ONOFF
    _attr_supported_color_modes = {ColorMode.ONOFF}

    def __init__(self, oven: TourmalineOvenAdapter) -> None:
        super().__init__(oven, "light")

    @property
    def is_on(self) -> bool | None:
        return self._oven.light_on

    async def async_turn_on(self, **kwargs: Any) -> None:
        self._ensure_ok(await self._oven.set_light(True))

    async def async_turn_off(self, **kwargs: Any) -> None:
        self._ensure_ok(await self._oven.set_light(False))
