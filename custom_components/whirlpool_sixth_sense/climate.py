"""Climate platform for Whirlpool Sixth Sense ovens."""

from __future__ import annotations

import asyncio
from typing import Any

from homeassistant.components.climate import (
    PRESET_NONE,
    ClimateEntity,
    ClimateEntityFeature,
    HVACMode,
)
from homeassistant.const import ATTR_TEMPERATURE, UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import WhirlpoolConfigEntry
from .const import (
    DEFAULT_COOK_TIME_SECONDS,
    DEFAULT_TARGET_TEMP,
    MAX_OVEN_TEMP,
    MIN_OVEN_TEMP,
)
from .entity import WhirlpoolOvenEntity
from .oven_adapter import (
    SELECTABLE_COOK_MODES,
    TourmalineCookMode,
    TourmalineOvenAdapter,
)

_PRESET_TO_MODE: dict[str, TourmalineCookMode] = {
    mode.value: mode for mode in TourmalineCookMode
}

# (default_temp, max_valid_temp) for low-temperature special modes
_MODE_TEMP_LIMITS: dict[TourmalineCookMode, tuple[float, float]] = {
    TourmalineCookMode.RISING: (25.0, 45.0),
    TourmalineCookMode.KEEP_WARM: (65.0, 100.0),
}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: WhirlpoolConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up Whirlpool oven climate entities."""
    async_add_entities(
        WhirlpoolOvenClimate(oven) for oven in entry.runtime_data.ovens
    )


class WhirlpoolOvenClimate(WhirlpoolOvenEntity, ClimateEntity):
    """Representation of a Whirlpool W9 oven as a ClimateEntity."""

    _attr_name = None
    _attr_hvac_modes = [HVACMode.OFF, HVACMode.HEAT]
    _attr_supported_features = (
        ClimateEntityFeature.TARGET_TEMPERATURE
        | ClimateEntityFeature.PRESET_MODE
        | ClimateEntityFeature.TURN_ON
        | ClimateEntityFeature.TURN_OFF
    )
    _attr_native_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_min_temp = MIN_OVEN_TEMP
    _attr_max_temp = MAX_OVEN_TEMP
    _attr_target_temperature_step = 5.0
    _attr_preset_modes = SELECTABLE_COOK_MODES

    def __init__(self, oven: TourmalineOvenAdapter) -> None:
        super().__init__(oven, "Upper_climate")
        self._last_mode: TourmalineCookMode = TourmalineCookMode.BAKE
        self._timer_task: asyncio.Task[None] | None = None

    async def async_will_remove_from_hass(self) -> None:
        if self._timer_task is not None:
            self._timer_task.cancel()
            self._timer_task = None
        await super().async_will_remove_from_hass()

    def _schedule_timer_apply(self, seconds: int) -> None:
        """Apply cook duration shortly after Start (W9 ignores TimeSetCookTimeSet in Start)."""
        if self._timer_task is not None:
            self._timer_task.cancel()

        async def _apply() -> None:
            try:
                await asyncio.sleep(2.5)
                await self._oven.set_cook_duration(seconds)
            except asyncio.CancelledError:
                return
            finally:
                self._timer_task = None

        self._timer_task = self.hass.async_create_task(_apply())

    @property
    def native_current_temperature(self) -> float | None:
        """Return actual internal cavity temperature."""
        return self._oven.current_temperature

    @property
    def native_target_temperature(self) -> float | None:
        """Return target temperature (or default when idle so controls stay usable)."""
        target = self._oven.target_temperature
        if target is not None:
            return target
        return DEFAULT_TARGET_TEMP

    @property
    def hvac_mode(self) -> HVACMode:
        """Derive HVAC mode directly from real appliance state."""
        return HVACMode.HEAT if self._oven.is_active else HVACMode.OFF

    @property
    def preset_mode(self) -> str:
        """Return current cooking mode from the appliance."""
        if not self._oven.is_active:
            return PRESET_NONE
        mode = self._oven.cook_mode
        if mode is not None and mode is not TourmalineCookMode.STANDBY:
            self._last_mode = mode
            return mode.value
        return self._last_mode.value

    async def async_turn_on(self) -> None:
        """Turn on the oven with the last used cooking mode."""
        await self.async_set_hvac_mode(HVACMode.HEAT)

    async def async_turn_off(self) -> None:
        """Stop cooking."""
        await self.async_set_hvac_mode(HVACMode.OFF)

    async def async_set_hvac_mode(self, hvac_mode: HVACMode) -> None:
        """Start or stop cooking."""
        if hvac_mode == HVACMode.OFF:
            if self._timer_task is not None:
                self._timer_task.cancel()
                self._timer_task = None
            self._ensure_ok(await self._oven.stop_cook())
        elif hvac_mode == HVACMode.HEAT:
            await self.async_set_preset_mode(self._last_mode.value)
        self.async_write_ha_state()

    def _check_remote_control(self) -> None:
        if self._oven.remote_control_enabled is False:
            raise HomeAssistantError(
                "Controllo remoto disattivato sul forno: abilitalo dal pannello "
                "fisico del forno prima di avviare o modificare la cottura."
            )

    async def async_set_preset_mode(self, preset_mode: str) -> None:
        """Select a cooking mode (or 'none' to stop)."""
        mode = _PRESET_TO_MODE.get(preset_mode)
        if mode is None or mode is TourmalineCookMode.STANDBY:
            self._ensure_ok(await self._oven.stop_cook())
            self.async_write_ha_state()
            return

        self._check_remote_control()

        target_temp = self.native_target_temperature or DEFAULT_TARGET_TEMP
        if limits := _MODE_TEMP_LIMITS.get(mode):
            default_temp, max_valid = limits
            if target_temp > max_valid:
                target_temp = default_temp

        cook_time = (
            self._oven.cook_time_remaining_seconds
            if self._oven.cook_time_set_seconds > 0
            else DEFAULT_COOK_TIME_SECONDS
        )

        # Whirlpool ovens ignore mode changes while running: cancel first cleanly.
        if self._oven.is_active and self._oven.cook_mode is not mode:
            self._ensure_ok(await self._oven.stop_cook())
            await asyncio.sleep(0.5)

        self._last_mode = mode
        self._ensure_ok(
            await self._oven.set_cook(
                mode=mode,
                target_temp=target_temp,
                cook_time_seconds=cook_time,
                modify=False,
            )
        )
        if cook_time and cook_time > 0:
            self._schedule_timer_apply(cook_time)
        self.async_write_ha_state()

    async def async_set_temperature(self, **kwargs: Any) -> None:
        """Set target temperature, modifying an active cook or starting one."""
        temp = kwargs.get(ATTR_TEMPERATURE)
        if temp is None:
            return

        self._check_remote_control()

        is_active = self._oven.is_active
        mode = (
            self._oven.cook_mode
            if is_active and self._oven.cook_mode not in (None, TourmalineCookMode.STANDBY)
            else self._last_mode
        )
        cook_time = (
            None
            if is_active
            else (
                self._oven.cook_time_remaining_seconds
                if self._oven.cook_time_set_seconds > 0
                else DEFAULT_COOK_TIME_SECONDS
            )
        )

        self._ensure_ok(
            await self._oven.set_cook(
                mode=mode,
                target_temp=float(temp),
                cook_time_seconds=cook_time,
                modify=is_active,
            )
        )
        if not is_active and cook_time and cook_time > 0:
            self._schedule_timer_apply(cook_time)
        self.async_write_ha_state()
