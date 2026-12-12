# Whirlpool Sixth Sense for Home Assistant (v2.0.0)

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://github.com/hacs/integration)

Clean Home Assistant custom integration for European **Whirlpool 6th Sense W9** smart ovens (developed and tested on **Whirlpool W9 OS2 4S1 P**, `DDM_COOKING_BIO_SELF_CLEAN_STEAM_TOURMALINE_V1`), built cleanly on top of upstream [`whirlpool-sixth-sense==2.2.0`](https://github.com/abmantis/whirlpool-sixth-sense) without vendoring the library.

> [!WARNING]
> This is NOT an official integration. Use at your own risk regarding appliance control and safety. Remember that EU Whirlpool ovens require **Remote Control** to be enabled on the physical oven panel before accepting remote cook start commands.

## Credits
Built on top of [`abmantis/whirlpool-sixth-sense`](https://github.com/abmantis/whirlpool-sixth-sense) by [@abmantis](https://github.com/abmantis) and contributors — inheriting OAuth reauth, WebSocket push, and the 5-minute REST keepalive directly from the upstream PyPI package.

## What's New in v2.0.0
- **Zero vendoring:** depends directly on `whirlpool-sixth-sense==2.2.0` (already shipped in Home Assistant Core 2026.12+).
- **Stable connection:** automatic 5-minute REST keepalive, clean WebSocket disconnect on unload, `ConfigEntryNotReady` / `ConfigEntryAuthFailed` handling, and `reauth` flow.
- **Full Tourmaline W9 entity set (Italian & English translations):**
  - `climate` — oven temperature (`20–250 °C`), on/off, and EU cooking modes (*Statico*, *Cottura ventilata*, *Grill*, *Turbo grill*, *Maxi cooking*, *Mantenere in caldo*, *Termoventilato*, *Vapore*, *Speciale lievitazione*, *Preriscaldamento veloce*), including 1-hour default timer on HA start and real state sync even when started from the oven panel.
  - `light` — interior cavity light.
  - `switch` — control panel lock (*Blocco tasti*).
  - `sensor` — cavity state, internal temperature (`OpStatusRawTemp`), remaining minutes (`TimeStatusCookTimeRemaining`), formatted `HH:MM:SS` timer display, timer status, estimated completion timestamp, water tank level (%).
  - `binary_sensor` — door open, pyrolytic door lock, remote control enabled (`XCat_RemoteSetRemoteControlEnable`), meat probe (disabled by default).
  - `number` — cooking timer (minutes) and display brightness (%).
  - `button` — immediate stop + quick timer adjustments (`-30m`, `-15m`, `+15m`, `+30m`).
  - Redacted **Diagnostics** download from HA UI.

## Installation
1. Add this repository as a custom repository in HACS / Marketplace.
2. Install **Whirlpool Sixth Sense** and restart Home Assistant.
3. Go to **Settings → Devices & Services → Add Integration** and search for **Whirlpool Sixth Sense**.
4. Enter your Whirlpool account email, password, region (`EU`/`US`), and brand (`Whirlpool`).
