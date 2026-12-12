"""Config flow for Whirlpool Sixth Sense integration."""

from __future__ import annotations

from collections.abc import Mapping
import logging
from typing import Any

from aiohttp import ClientError
import voluptuous as vol
from whirlpool.auth import AccountLockedError, Auth
from whirlpool.backendselector import BackendSelector

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_EMAIL, CONF_PASSWORD, CONF_REGION
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)

from .const import BRANDS_MAP, CONF_BRAND, DEFAULT_BRAND, DEFAULT_REGION, DOMAIN, REGIONS_MAP

LOGGER = logging.getLogger(__name__)

USER_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_EMAIL): TextSelector(
            TextSelectorConfig(type=TextSelectorType.EMAIL)
        ),
        vol.Required(CONF_PASSWORD): TextSelector(
            TextSelectorConfig(type=TextSelectorType.PASSWORD)
        ),
        vol.Required(CONF_REGION, default=DEFAULT_REGION): SelectSelector(
            SelectSelectorConfig(
                options=list(REGIONS_MAP.keys()),
                mode=SelectSelectorMode.DROPDOWN,
            )
        ),
        vol.Required(CONF_BRAND, default=DEFAULT_BRAND): SelectSelector(
            SelectSelectorConfig(
                options=list(BRANDS_MAP.keys()),
                mode=SelectSelectorMode.DROPDOWN,
            )
        ),
    }
)


async def _validate_credentials(hass: Any, data: Mapping[str, Any]) -> str | None:
    """Validate credentials against Whirlpool cloud; return error key or None."""
    region = REGIONS_MAP.get(data.get(CONF_REGION, DEFAULT_REGION), REGIONS_MAP[DEFAULT_REGION])
    brand = BRANDS_MAP.get(data.get(CONF_BRAND, DEFAULT_BRAND), BRANDS_MAP[DEFAULT_BRAND])
    session = async_get_clientsession(hass)
    auth = Auth(BackendSelector(brand, region), data[CONF_EMAIL], data[CONF_PASSWORD], session)

    try:
        await auth.do_auth(store=False)
    except AccountLockedError:
        return "account_locked"
    except (ClientError, TimeoutError):
        return "cannot_connect"
    except Exception:
        LOGGER.exception("Unexpected error authenticating with Whirlpool")
        return "unknown"

    if not auth.is_access_token_valid():
        return "invalid_auth"
    return None


class WhirlpoolConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Whirlpool Sixth Sense."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}
        if user_input is not None:
            unique = f"{user_input[CONF_EMAIL].strip().lower()}_{user_input[CONF_REGION]}"
            await self.async_set_unique_id(unique)
            self._abort_if_unique_id_configured()

            if error := await _validate_credentials(self.hass, user_input):
                errors["base"] = error
            else:
                return self.async_create_entry(
                    title=user_input[CONF_EMAIL],
                    data=user_input,
                )

        return self.async_show_form(
            step_id="user",
            data_schema=USER_SCHEMA,
            errors=errors,
        )

    async def async_step_reauth(
        self, entry_data: Mapping[str, Any]
    ) -> ConfigFlowResult:
        """Handle reauthentication when credentials expire or change."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Prompt user for updated password."""
        errors: dict[str, str] = {}
        reauth_entry = self._get_reauth_entry()

        if user_input is not None:
            merged = {**reauth_entry.data, CONF_PASSWORD: user_input[CONF_PASSWORD]}
            if error := await _validate_credentials(self.hass, merged):
                errors["base"] = error
            else:
                return self.async_update_reload_and_abort(reauth_entry, data=merged)

        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_PASSWORD): TextSelector(
                        TextSelectorConfig(type=TextSelectorType.PASSWORD)
                    )
                }
            ),
            errors=errors,
        )
