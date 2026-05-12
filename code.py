"""
TinyPico-S3 Reed Switch Sensor - Simple Version
Reads config from settings.toml, counts reed switches, sends to MQTT
"""

import microcontroller
import asyncio
import tinys3
import board
import neopixel
import time
import supervisor

# Import our custom modules
from config import Config
from mqtt_sender import connect_wifi, send_mqtt_data, disconnect_wifi
from sensor import get_sensor

# Check if USB is connected - disable verbose logging to save battery
USB_CONNECTED = supervisor.runtime.usb_connected

def debug_print(*args, **kwargs):
    """Only print if USB is connected to save battery"""
    if USB_CONNECTED:
        print(*args, **kwargs)

# Initialize NeoPixel
# TinyPico-S3 uses GRB order, not RGB!
pixel = neopixel.NeoPixel(board.NEOPIXEL, 1, brightness=0.3, auto_write=True, pixel_order=neopixel.GRB)
tinys3.set_pixel_power(True)

# Color definitions (R, G, B) - but pixel_order determines actual order sent
COLOR_OFF = (0, 0, 0)
COLOR_RED = (255, 0, 0)      # Error / not configured
COLOR_GREEN = (0, 255, 0)    # WiFi connected
COLOR_BLUE = (0, 0, 255)     # MQTT sending
COLOR_YELLOW = (255, 255, 0) # Loading config

def set_pixel(color):
    """Set the NeoPixel color"""
    pixel[0] = color

async def send_data_async(config, sensor_data):
    """Send data via WiFi/MQTT asynchronously"""
    try:
        print("\n" + "="*50)
        print(f"Sending data: {sensor_data}")
        print("="*50)
        
        # Try to connect to WiFi (no LED yet)
        if not connect_wifi(config.wifi_ssid, config.wifi_password):
            print("✗ Failed to connect to WiFi, will retry next cycle")
            disconnect_wifi()
            set_pixel(COLOR_OFF)
            return
        
        # GREEN - WiFi connected successfully!
        set_pixel(COLOR_GREEN)
        print("[LED] Green - WiFi connected")
        await asyncio.sleep(1.0)
        
        # Get battery voltage
        try:
            battery_voltage = tinys3.get_battery_voltage()
        except Exception as e:
            print(f"Warning: Could not read battery voltage: {e}")
            battery_voltage = 0.0
        
        # BLUE - Sending MQTT
        set_pixel(COLOR_BLUE)
        print("[LED] Blue - MQTT sending")
        
        # Send to MQTT (sensor_data could be int, float, dict, etc.)
        success = send_mqtt_data(config, sensor_data, battery_voltage)
        
        if success:
            print("✓ Data sent successfully")
        else:
            print("✗ Data send failed, will retry next cycle")
        
        # Disconnect WiFi
        disconnect_wifi()
        
        # Turn OFF after sending
        set_pixel(COLOR_OFF)
        print("[LED] Off - back to counting")
        print("="*50 + "\n")
        
    except Exception as e:
        print(f"✗ Send error: {e}")
        import traceback
        traceback.print_exception(e)
        disconnect_wifi()
        set_pixel(COLOR_OFF)

async def main_loop(config, sensor):
    """Main application loop"""
    # Set pixel callback for sensor (for USB connection indicator)
    if hasattr(sensor, 'set_pixel_callback'):
        sensor.set_pixel_callback(set_pixel)
    if hasattr(sensor, 'set_flash_on_batt'):
        sensor.set_flash_on_batt(config.flash_on_batt)
    
    while True:
        # OFF while reading sensor
        set_pixel(COLOR_OFF)
        
        print("\n" + "="*60)
        print(f"[Main] Starting new sensor reading cycle")
        print(f"[Main] Duration: {config.reading_duration} seconds")
        print("="*60)
        
        # Read sensor for configured duration
        sensor_data = await sensor.read_for_duration(duration=config.reading_duration)
        
        print(f"[Main] Sensor reading complete: {sensor_data}")
        
        # Send data (WiFi starts async, sensor reading continues)
        asyncio.create_task(send_data_async(config, sensor_data))
        
        # Small delay before next cycle
        await asyncio.sleep(0.1)

async def main():
    """Main entry point"""
    print("\n" + "="*50)
    print("TinyPico-S3 Sensor System")
    print("="*50 + "\n")
    
    # YELLOW - Loading config
    set_pixel(COLOR_YELLOW)
    
    config = Config()
    
    # Load config from settings.toml
    print("Loading settings.toml...")
    if not config.load():
        print("\n" + "="*50)
        print("ERROR: Cannot load settings.toml")
        print("="*50)
        print("\nPlease create settings.toml with:")
        print('WIFI_SSID = "YourWiFiName"')
        print('WIFI_PASSWORD = "YourPassword"')
        print('SENSOR_NAME = "Sensor1"')
        print('SENSOR_TYPE = "reed_switch"')
        print('MQTT_SERVER = "192.168.0.1"')
        print('MQTT_PORT = 1883')
        print('MQTT_USERNAME = "username"')
        print('MQTT_PASSWORD = "password"')
        print("\nWaiting 30 seconds before retry...")
        set_pixel(COLOR_RED)
        await asyncio.sleep(30)
        microcontroller.reset()
    
    # Check if all settings present
    if not config.is_configured():
        print("\n" + "="*50)
        print("ERROR: Configuration incomplete!")
        print("="*50)
        print("Missing settings in settings.toml:")
        if not config.wifi_ssid: print("  - WIFI_SSID")
        if not config.wifi_password: print("  - WIFI_PASSWORD")
        if not config.sensor_name: print("  - SENSOR_NAME")
        if not config.mqtt_server: print("  - MQTT_SERVER")
        if not config.mqtt_username: print("  - MQTT_USERNAME")
        if not config.mqtt_password: print("  - MQTT_PASSWORD")
        print("\nWaiting 30 seconds before retry...")
        set_pixel(COLOR_RED)
        await asyncio.sleep(30)
        microcontroller.reset()
    
    # Initialize sensor
    try:
        sensor = get_sensor(config.sensor_type)
        print(f"✓ Sensor initialized: {config.sensor_type}")
    except Exception as e:
        print(f"✗ Failed to initialize sensor: {e}")
        print("Check SENSOR_TYPE in settings.toml")
        set_pixel(COLOR_RED)
        await asyncio.sleep(30)
        microcontroller.reset()
    
    print("\n" + "="*50)
    print("Configuration loaded successfully!")
    print("="*50)
    print(f"Sensor Name: {config.sensor_name}")
    print(f"Sensor Type: {config.sensor_type}")
    print(f"Reading Duration: {config.reading_duration} seconds")
    print(f"MQTT: {config.mqtt_server}:{config.mqtt_port}")
    print("Starting main loop...\n")
    
    # Brief green flash to show config OK
    set_pixel(COLOR_GREEN)
    await asyncio.sleep(0.5)
    
    # Run main loop
    await main_loop(config, sensor)

print("\nInitializing...")
try:
    asyncio.run(main())
except Exception as e:
    print(f"\nFatal error: {e}")
    import traceback
    traceback.print_exception(e)
    set_pixel(COLOR_RED)
    print("\nRestarting in 10 seconds...")
    time.sleep(10)
    microcontroller.reset()
