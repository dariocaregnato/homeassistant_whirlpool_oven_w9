"""Constants for the Whirlpool Sixth Sense integration."""

from __future__ import annotations

from whirlpool.types import Brand, Region

DOMAIN = "whirlpool_sixth_sense"
MANUFACTURER = "Whirlpool"

CONF_BRAND = "brand"

REGIONS_MAP: dict[str, Region] = {
    "EU": Region.EU,
    "US": Region.US,
}

BRANDS_MAP: dict[str, Brand] = {
    "Whirlpool": Brand.Whirlpool,
    "KitchenAid": Brand.KitchenAid,
    "Maytag": Brand.Maytag,
    "Consul": Brand.Consul,
}

DEFAULT_REGION = "EU"
DEFAULT_BRAND = "Whirlpool"
DEFAULT_TARGET_TEMP = 180.0
DEFAULT_COOK_TIME_SECONDS = 3600
MIN_OVEN_TEMP = 20.0
MAX_OVEN_TEMP = 250.0
