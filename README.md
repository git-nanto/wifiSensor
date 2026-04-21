# TinyPico-S3 Modular Sensor System

A flexible sensor system for ESP32-S3 (TinyPico-S3) that reads sensors, sends data via MQTT, and supports multiple sensor types.

## Features

- ✅ Modular sensor support (easy to add new sensors)
- ✅ Simple text-based configuration (settings.toml)
- ✅ MQTT data publishing with optional TLS
- ✅ Battery voltage monitoring
- ✅ NeoPixel status indicator
- ✅ WiFi connectivity with error handling
- ✅ USB drive always accessible for easy file management

## Hardware Setup

### Reed Switch
- One wire to **IO6**
- Other wire to **GND**
- Internal pullup enabled in code

### A3213 Hall Effect Sensor
- Signal to **IO1**
- GND to **GND**
- VCC to **VBAT**
- Internal pullup on IO1 (external 10k recommended for production)

### NeoPixel Status LED
- Built-in on TinyPico-S3
- Automatic status indication

## Installation

### Required CircuitPython Libraries

Download from: https://circuitpython.org/libraries

Copy these to `/lib/` folder on CIRCUITPY:
1. `adafruit_minimqtt/` (folder)
2. `adafruit_asyncio/` (folder)
3. `adafruit_connection_manager.py` (file)
4. `adafruit_ticks.py` (file)
5. `tinys3.py` (file - TinyPico library)

### Required Project Files

Copy these to the root of CIRCUITPY:
1. `code.py` (main application)
2. `config.py` (configuration loader)
3. `sensor.py` (sensor implementations)
4. `mqtt_sender.py` (WiFi and MQTT)
5. `settings.toml` (YOUR configuration - edit this!)

### File Structure
```
CIRCUITPY/
├── code.py              # Main application (auto-runs)
├── config.py            # Config loader
├── sensor.py            # All sensor code
├── mqtt_sender.py       # WiFi/MQTT handler
├── settings.toml        # YOUR CONFIGURATION
└── lib/
    ├── adafruit_minimqtt/
    ├── adafruit_asyncio/
    ├── adafruit_connection_manager.py
    ├── adafruit_ticks.py
    └── tinys3.py
```

## Configuration

### Edit settings.toml

Open `settings.toml` in any text editor (Notepad, VSCode, etc.) and set your values:

```toml
# WiFi Settings
WIFI_SSID = "YourWiFiName"
WIFI_PASSWORD = "YourWiFiPassword"

# Sensor Configuration
SENSOR_NAME = "door_sensor_1"
SENSOR_TYPE = "reed_switch"

# MQTT Broker Settings
MQTT_SERVER = "192.168.1.100"
MQTT_PORT = 1883
MQTT_USERNAME = "mqtt_user"
MQTT_PASSWORD = "mqtt_password"
#MQTT_TLS = false    # Set to true for TLS (typically with port 8883)

# Optional
FLASH_ON_BATT = true
```

**Save the file** - the device will automatically reload and use the new settings!

## Available Sensor Types

Change `SENSOR_TYPE` in settings.toml to switch sensors:

### Currently Implemented:
- **`reed_switch`** - Reed switch counter
  - Counts switch closures over reading duration
  - Pin: IO6, internal pullup
  - Publishes count to MQTT
- **`hall_effect`** - A3213 Hall Effect switch
  - Counts magnet detections over reading duration
  - Pin: IO1, internal pullup (open-drain output)
  - Publishes count to MQTT

### Example Templates (modify in sensor.py):
- **`temperature`** - Temperature sensor template
- **`motion`** - PIR motion sensor template

## MQTT Topics

Data is published to:
- `/sensors/<SENSOR_NAME>/value` - Sensor reading
- `/sensors/<SENSOR_NAME>/batt` - Battery voltage

Example:
- `/sensors/door_sensor_1/value` → "5" (5 switch closures)
- `/sensors/door_sensor_1/batt` → "3.87" (3.87V)

## NeoPixel Status Indicator

- 🟡 **YELLOW** - Loading configuration
- 🟢 **GREEN** - WiFi connected / Config OK
- 🔵 **BLUE** - Sending MQTT data
- 🔴 **RED** - Error / missing configuration
- 🩷 **PINK** - Sensor trigger flash (USB connected, or `FLASH_ON_BATT = true`)
- ⚫ **OFF** - Reading sensor (normal operation)

## Operation

1. **Power on** - Yellow LED (loading config)
2. **Config loaded** - Brief green flash
3. **Sensor reading** - LED off, reads for configured duration (default 60s)
4. **Send data** - Green (WiFi) → Blue (MQTT) → Off
5. **Repeat** - Back to step 3

## Adding a New Sensor

### Step 1: Edit sensor.py

Add a new class following this template:

```python
class MySensor:
    def __init__(self, pin=board.IO6):
        # Initialize your sensor hardware
        pass
    
    async def read_for_duration(self, duration=60):
        # Read sensor for specified duration
        # Return: sensor value (int, float, dict, etc.)
        return sensor_value
    
    def get_sensor_type(self):
        return "my_sensor"
```

### Step 2: Register in Factory

Add to the `get_sensor()` function dictionary:

```python
sensors = {
    "reed_switch": ReedSwitchSensor,
    "my_sensor": MySensor,  # Add this line
}
```

### Step 3: Update settings.toml

```toml
SENSOR_TYPE = "my_sensor"
```

Save and the device will use your new sensor!

## Troubleshooting

### "settings.toml not found"
- Create `settings.toml` in the root of CIRCUITPY drive
- Copy the example from this README
- Edit with your actual values

### "Configuration incomplete"
- Check all required fields are in settings.toml:
  - WIFI_SSID, WIFI_PASSWORD
  - SENSOR_NAME, SENSOR_TYPE
  - MQTT_SERVER, MQTT_PORT, MQTT_USERNAME, MQTT_PASSWORD
- Optional fields: READING_DURATION, VERBOSE, FLASH_ON_BATT, MQTT_TLS

### WiFi won't connect
- Verify SSID and password are correct
- Ensure quotes around string values
- Check WiFi is 2.4GHz (ESP32 doesn't support 5GHz)

### MQTT fails
- Verify MQTT server IP is correct and reachable
- Check MQTT username/password
- Ensure MQTT broker is running
- Check port (default 1883 plaintext, 8883 for TLS)
- If using `MQTT_TLS = true`, broker must have a valid certificate signed by a trusted CA; self-signed certs will fail certificate verification

### USB drive not appearing
- This is normal! USB is always writable
- If you previously disabled it, device may need reset
- Check serial output for errors

### Device keeps restarting
- Check serial console for error messages
- Verify all required files are present
- Check settings.toml syntax (quotes around strings, no quotes for numbers)

## Serial Console

Connect via serial terminal (PuTTY, screen, etc.) at 115200 baud to see:
- Startup messages
- Configuration status
- Sensor readings
- WiFi/MQTT status
- Error messages

## Technical Details

- **Sensor Reading Period**: 60 seconds default (configurable via `READING_DURATION`)
- **Config Storage**: settings.toml (filesystem)
- **WiFi Timeout**: 10 seconds
- **MQTT Retry**: 2 attempts with 5s timeout
- **Auto-reload**: Yes (on file save)

## File Modification

Since USB is always writable, you can:
1. Edit files directly on CIRCUITPY drive
2. Save changes
3. Device auto-reloads with new code

**No REPL commands needed!**

## Credits

- TinyPico-S3 by Unexpected Maker
- CircuitPython by Adafruit
- Libraries: Adafruit CircuitPython Bundle

## License

MIT License - modify and use as needed!
