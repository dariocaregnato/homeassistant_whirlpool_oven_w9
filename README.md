# Whirlpool Sixth Sense W9 Oven for Home Assistant

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://github.com/hacs/integration)
[![GitHub Release](https://img.shields.io/github/v/release/dariocaregnato/homeassistant_whirlpool_oven_w9)](https://github.com/dariocaregnato/homeassistant_whirlpool_oven_w9/releases)

Home Assistant custom integration for European **Whirlpool 6th Sense W9** smart ovens — developed and tested on **Whirlpool W9 OS2 4S1 P** (`MODEL_NO: 859991551170`, `DATA_MODEL_KEY: DDM_COOKING_BIO_SELF_CLEAN_STEAM_TOURMALINE_V1`), built cleanly on top of upstream [`whirlpool-sixth-sense==2.2.0`](https://github.com/abmantis/whirlpool-sixth-sense) with **zero vendored library code**.

> [!WARNING]
> This is NOT an official Whirlpool or Home Assistant integration. Use at your own risk regarding appliance control and safety.

> [!IMPORTANT]
> **EU Remote Control requirement:** Due to EU appliance safety regulations, Whirlpool W9 ovens silently ignore remote cook-start commands until **Remote Control** is enabled on the physical oven panel (it automatically resets when the door is opened or after a cycle ends). This integration exposes `binary_sensor.forno_controllo_remoto` and shows a clear error in Home Assistant if you try to start cooking while Remote Control is off.

---

## Credits
Built directly on top of [`abmantis/whirlpool-sixth-sense`](https://github.com/abmantis/whirlpool-sixth-sense) by [@abmantis](https://github.com/abmantis) and contributors — inheriting OAuth reauth, WebSocket push, and the 5-minute REST keepalive directly from PyPI.

Upstream tracking issue for official `ddm_cooking_bio_self_clean_steam_tourmaline_v1` support: [abmantis/whirlpool-sixth-sense#267](https://github.com/abmantis/whirlpool-sixth-sense/issues/267).

---

## Features (v2.0.0)
- **Zero vendoring:** uses `whirlpool-sixth-sense==2.2.0` (pre-installed in Home Assistant Core 2026.12+).
- **Reliable cloud connection:** 5-minute REST keepalive, clean WebSocket shutdown on reload/unload, `ConfigEntryNotReady` / `ConfigEntryAuthFailed` handling, and `reauth` flow.
- **Real state sync:** reflects oven state and active mode immediately even when started from the physical touchscreen or Whirlpool app.
- **Full Tourmaline W9 entity set (Italian & English translations):**
  - `climate` — oven temperature (`20–250 °C`), on/off, and 10 EU cooking modes (*Statico*, *Cottura ventilata*, *Grill*, *Turbo grill*, *Maxi cooking*, *Mantenere in caldo*, *Termoventilato*, *Vapore*, *Speciale lievitazione* down to 20 °C, *Preriscaldamento veloce*), with a 1-hour default timer applied automatically on HA start.
  - `light` — interior cavity light.
  - `switch` — control panel lock (*Blocco tasti*).
  - `sensor` — cavity state, real internal temperature (`OpStatusRawTemp`), remaining minutes (`TimeStatusCookTimeRemaining`), formatted `HH:MM:SS` timer display, timer status, estimated completion timestamp, water tank level (%).
  - `binary_sensor` — door open, pyrolytic door lock, remote control enabled, meat probe (disabled by default).
  - `number` — cooking timer (minutes, `0–720`) and display brightness (`%`).
  - `button` — immediate stop + quick timer adjustments (`-30m`, `-15m`, `+15m`, `+30m`).
  - Redacted **Diagnostics** download directly from the Home Assistant UI.

---

## Installation

### Option 1 — Home Assistant Marketplace (HA 2026.11+)
1. Open **Settings → Marketplace** in Home Assistant (ensure your GitHub account is connected).
2. Click the menu (**⋮**) → **Add from link** and paste:
   ```text
   https://github.com/dariocaregnato/homeassistant_whirlpool_oven_w9
   ```
3. Install **Whirlpool Sixth Sense** and restart Home Assistant.

### Option 2 — HACS (HA ≤ 2026.10)
1. Open **HACS → Integrations → ⋮ → Custom repositories**.
2. Add `https://github.com/dariocaregnato/homeassistant_whirlpool_oven_w9` as category **Integration**.
3. Search for **Whirlpool Sixth Sense**, download it, and restart Home Assistant.

### Option 3 — Manual Installation
Copy `custom_components/whirlpool_sixth_sense` into your Home Assistant `/config/custom_components/` directory and restart Home Assistant.

---

## Configuration
1. Go to **Settings → Devices & Services → Add Integration**.
2. Search for **Whirlpool Sixth Sense**.
3. Enter your Whirlpool account **Email**, **Password**, **Region** (`EU` or `US`), and **Brand** (`Whirlpool`, `KitchenAid`, `Maytag`, `Consul`).

---

## Dashboard Card Example (Lovelace)

Requires the community cards **Mushroom**, **button-card**, and **vertical-stack-in-card** (adjust entity IDs if your oven is not named `Forno`).

```yaml
type: custom:vertical-stack-in-card
title: Forno
cards:
  - type: custom:button-card
    entity: climate.forno
    show_icon: false
    show_name: false
    show_state: false
    tap_action:
      action: none
    hold_action:
      action: none
    styles:
      card:
        - padding: 0 12px 0 0
        - background: none
        - border: none
        - box-shadow: none
      grid:
        - grid-template-areas: '"status power"'
        - grid-template-columns: 1fr 82px
        - column-gap: 8px
        - align-items: center
    custom_fields:
      status:
        card:
          type: custom:mushroom-template-card
          entity: climate.forno
          multiline_secondary: true
          icon: >-
            {% if is_state('binary_sensor.forno_porta', 'on') %}mdi:door-open
            {% elif is_state('climate.forno', 'heat') %}mdi:fire
            {% else %}mdi:stove{% endif %}
          color: >-
            {% if is_state('climate.forno', 'heat') %}orange
            {% elif is_state('binary_sensor.forno_porta', 'on') %}amber
            {% else %}grey{% endif %}
          primary: >-
            {% set t_att = states('sensor.forno_temperatura') | float(0) | round(0) %}
            {% set t_set = state_attr('climate.forno', 'temperature') | float(0) | round(0) %}
            {% if is_state('climate.forno', 'heat') %}{{ state_translated('sensor.forno_stato') }} · {{ t_att }} °C → {{ t_set }} °C
            {% else %}Standby · {{ t_att }} °C{% endif %}
          secondary: >-
            {% set end_ts = states('sensor.forno_fine_cottura') %}
            {% set preset = state_attr('climate.forno', 'preset_mode') %}
            {% if is_state('binary_sensor.forno_controllo_remoto', 'off') %}Controllo remoto disattivato sul forno
            {% elif is_state('climate.forno', 'heat') %}{{ preset }}{% if end_ts not in ['unknown', 'unavailable', 'none', ''] %} · Fine alle {{ as_local(as_datetime(end_ts)).strftime('%H:%M') }}{% endif %}
            {% elif is_state('binary_sensor.forno_porta', 'on') %}Porta aperta · Acqua {{ states('sensor.forno_livello_acqua') }}%
            {% else %}Pronto · Acqua {{ states('sensor.forno_livello_acqua') }}%{% endif %}
          tap_action:
            action: more-info
      power:
        card:
          type: custom:button-card
          entity: climate.forno
          icon: mdi:power
          show_icon: true
          show_name: true
          show_state: false
          name: "[[[ return entity.state === 'heat' ? 'Spegni' : 'Accendi'; ]]]"
          tap_action:
            action: perform-action
            perform_action: climate.toggle
            target:
              entity_id: climate.forno
          styles:
            card:
              - border-radius: 12px
              - height: 58px
              - padding: 4px 6px
              - background: "[[[ return entity.state === 'heat' ? 'rgba(244, 67, 54, 0.16)' : 'rgba(255, 152, 0, 0.14)'; ]]]"
              - border: "[[[ return entity.state === 'heat' ? '1px solid rgba(244, 67, 54, 0.35)' : '1px solid rgba(255, 152, 0, 0.3)'; ]]]"
              - box-shadow: none
            icon:
              - width: 20px
              - color: "[[[ return entity.state === 'heat' ? 'var(--red-color, #f44336)' : 'var(--amber-color, #ff9800)'; ]]]"
            name:
              - font-size: 11px
              - font-weight: 600
              - margin-top: 2px
              - color: "[[[ return entity.state === 'heat' ? 'var(--red-color, #f44336)' : 'var(--amber-color, #ff9800)'; ]]]"
  - type: custom:mushroom-climate-card
    entity: climate.forno
    name: Temperatura target
    primary_info: name
    secondary_info: none
    show_temperature_control: true
    collapsible_controls: false
    hvac_modes: []
    tap_action:
      action: more-info
  - type: tile
    entity: climate.forno
    name: Modalità
    icon: mdi:chef-hat
    hide_state: true
    vertical: false
    features_position: inline
    features:
      - type: climate-preset-modes
        style: dropdown
        preset_modes:
          - Statico
          - Cottura ventilata
          - Grill
          - Turbo grill
          - Maxi cooking
          - Mantenere in caldo
          - Termoventilato
          - Vapore
          - Speciale lievitazione
          - Preriscaldamento veloce
          - none
  - type: custom:button-card
    entity: sensor.forno_minuti_rimanenti
    show_icon: false
    show_name: false
    show_state: false
    tap_action:
      action: none
    hold_action:
      action: none
    styles:
      card:
        - padding: 4px 12px 8px
        - background: none
        - border: none
        - box-shadow: none
      grid:
        - grid-template-areas: '"m30 m15 val p15 p30"'
        - grid-template-columns: repeat(2, 1fr) 1.8fr repeat(2, 1fr)
        - column-gap: 6px
        - align-items: center
    custom_fields:
      m30:
        card:
          type: custom:button-card
          name: −30
          tap_action:
            action: perform-action
            perform_action: button.press
            target:
              entity_id: button.forno_timer_30m_subtract
          styles:
            card:
              - border-radius: 10px
              - padding: 8px 0
              - background: var(--secondary-background-color)
              - box-shadow: none
            name:
              - color: var(--red-color, #f44336)
              - font-size: 13px
              - font-weight: 600
      m15:
        card:
          type: custom:button-card
          name: −15
          tap_action:
            action: perform-action
            perform_action: button.press
            target:
              entity_id: button.forno_timer_15m_subtract
          styles:
            card:
              - border-radius: 10px
              - padding: 8px 0
              - background: var(--secondary-background-color)
              - box-shadow: none
            name:
              - color: var(--red-color, #f44336)
              - font-size: 13px
              - font-weight: 600
      val:
        card:
          type: custom:button-card
          entity: sensor.forno_minuti_rimanenti
          show_icon: false
          show_name: true
          show_state: false
          name: >-
            [[[ const t = parseInt(entity.state) || 0; if (t <= 0) return '0m';
            const h = Math.floor(t / 60), m = t % 60;
            return h > 0 ? h + 'h ' + String(m).padStart(2, '0') + 'm' : m + 'm'; ]]]
          label: "[[[ return (parseInt(entity.state) || 0) > 0 ? 'rimanenti' : 'timer'; ]]]"
          tap_action:
            action: more-info
            entity: number.forno_timer
          hold_action:
            action: none
          styles:
            card:
              - padding: 2px 0
              - background: none
              - border: none
              - box-shadow: none
            name:
              - font-size: 18px
              - font-weight: 700
            label:
              - font-size: 11px
              - color: var(--secondary-text-color)
      p15:
        card:
          type: custom:button-card
          name: "+15"
          tap_action:
            action: perform-action
            perform_action: button.press
            target:
              entity_id: button.forno_timer_15m_add
          styles:
            card:
              - border-radius: 10px
              - padding: 8px 0
              - background: var(--secondary-background-color)
              - box-shadow: none
            name:
              - color: var(--green-color, #4caf50)
              - font-size: 13px
              - font-weight: 600
      p30:
        card:
          type: custom:button-card
          name: "+30"
          tap_action:
            action: perform-action
            perform_action: button.press
            target:
              entity_id: button.forno_timer_30m_add
          styles:
            card:
              - border-radius: 10px
              - padding: 8px 0
              - background: var(--secondary-background-color)
              - box-shadow: none
            name:
              - color: var(--green-color, #4caf50)
              - font-size: 13px
              - font-weight: 600
  - type: horizontal-stack
    cards:
      - type: custom:mushroom-light-card
        entity: light.forno_luce
        name: Luce
        use_light_color: true
      - type: tile
        entity: switch.forno_blocco_tasti
        name: Blocco tasti
        icon: mdi:lock
        tap_action:
          action: toggle
```
