# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

TinyPico-S3 (ESP32-S3) modular sensor system running CircuitPython. Reads sensors, publishes data via MQTT, and indicates status via NeoPixel LED. Files are deployed by copying directly to the CIRCUITPY USB drive — there is no build system, package manager, or test framework.

## Deployment

Copy project files (`code.py`, `config.py`, `sensor.py`, `mqtt_sender.py`, `settings.toml`) to the root of the CIRCUITPY drive. Libraries go in `/lib/`. The device auto-reloads when any file is saved.

## Architecture

**Execution flow:** `code.py` (async main loop) → reads `settings.toml` via `config.py` → initializes sensor via factory in `sensor.py` → reads sensor for configured duration → sends data via `mqtt_sender.py` → repeats.

**Key modules:**
- `code.py` — Entry point. Runs async event loop, manages NeoPixel status colors (yellow=loading, green=WiFi OK, blue=MQTT sending, red=error, off=reading), handles fatal errors with `microcontroller.reset()`.
- `config.py` — `Config` class that parses `settings.toml` (key=value format). Defaults: MQTT port 1883, sensor type `reed_switch`, reading duration 60s, TLS disabled.
- `sensor.py` — Sensor classes with factory pattern via `get_sensor(sensor_type)`. All sensors implement `async read_for_duration(duration)` and `get_sensor_type()`. ReedSwitchSensor and HallEffectSensor are fully implemented; TemperatureSensor and MotionSensor are templates.
- `mqtt_sender.py` — Three functions: `connect_wifi()`, `send_mqtt_data()`, `disconnect_wifi()`. Publishes to topics `sensors/<SENSOR_NAME>/value` and `sensors/<SENSOR_NAME>/batt`. WiFi is disabled between send cycles to save power. When `config.mqtt_tls` is `True`, creates an SSL context via `ssl.create_default_context()` and passes it to the MQTT client (`is_ssl=True`); broker certificate must be CA-signed.

**Async pattern:** `code.py` uses `asyncio.create_task()` to send MQTT data concurrently while the next sensor reading cycle begins.

## Adding a New Sensor

1. Create a class in `sensor.py` with `__init__()`, `async read_for_duration(duration)`, and `get_sensor_type()`
2. Add it to the `sensors` dictionary in `get_sensor()`
3. Set `SENSOR_TYPE` in `settings.toml`

## Hardware Details

- Target: TinyPico-S3 (ESP32-S3)
- NeoPixel uses GRB pixel order (not RGB)
- Reed switch default pin: `board.IO6` with internal pullup, triggers on LOW
- A3213 Hall Effect sensor pin: `board.IO1` with internal pullup (open-drain, triggers on LOW)
- Battery voltage read via `tinys3.get_battery_voltage()`
- USB detection via `supervisor.runtime.usb_connected` — controls verbose logging

## Configuration (settings.toml)

Required fields: `WIFI_SSID`, `WIFI_PASSWORD`, `SENSOR_NAME`, `SENSOR_TYPE`, `MQTT_SERVER`, `MQTT_PORT`, `MQTT_USERNAME`, `MQTT_PASSWORD`. Optional: `READING_DURATION` (int, seconds), `VERBOSE` (true/false), `FLASH_ON_BATT` (true/false — flash NeoPixel on sensor trigger even when on battery; default false), `MQTT_TLS` (true/false — enable TLS for MQTT connection; default false, use with port 8883; broker must have a CA-signed certificate). Config is read from `/settings.toml` on the device filesystem.

## Constraints

- CircuitPython subset of Python — no pip, no standard library modules beyond what CircuitPython provides
- Libraries in `/lib/` include both `.py` source and precompiled `.mpy` binaries — do not edit `.mpy` files
- WiFi is 2.4GHz only (ESP32 limitation)
- Memory-constrained embedded environment — keep allocations minimal
