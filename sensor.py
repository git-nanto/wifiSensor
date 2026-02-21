"""
Sensor module - supports different sensor types
Add new sensor types by adding classes to this file
"""

import board
import digitalio
import time
import asyncio

# ============================================================================
# REED SWITCH SENSOR
# ============================================================================
class ReedSwitchSensor:
    """
    Reed switch sensor - counts closures (switch to ground)
    Connected between IO6 and GND
    """
    
    def __init__(self, pin=board.IO6, debounce_delay=0.05):
        self.pin = digitalio.DigitalInOut(pin)
        self.pin.direction = digitalio.Direction.INPUT
        self.pin.pull = digitalio.Pull.UP
        
        self.debounce_delay = debounce_delay
        self.count = 0
        self.last_state = True  # True = open (pulled high)
        self.last_debounce_time = 0
        self.pixel_callback = None
        self.flash_on_batt = False

    def set_pixel_callback(self, callback):
        """Set callback function for controlling NeoPixel"""
        self.pixel_callback = callback

    def set_flash_on_batt(self, value):
        """Enable LED flash on trigger even when on battery"""
        self.flash_on_batt = value

    async def read_for_duration(self, duration=60):
        """
        Count switch closures for specified duration (seconds)
        Returns: integer count
        """
        import supervisor

        self.count = 0
        start_time = time.monotonic()

        print(f"[ReedSwitch] Starting {duration} second counting period")
        print(f"[ReedSwitch] Pin: IO6 (pulled HIGH, triggers on LOW)")
        print(f"[ReedSwitch] Debounce delay: {self.debounce_delay*1000:.0f}ms")

        usb_connected = supervisor.runtime.usb_connected
        flash_enabled = usb_connected or self.flash_on_batt
        if flash_enabled:
            source = "USB" if usb_connected else "FLASH_ON_BATT"
            print(f"[ReedSwitch] LED flash enabled ({source}) - will flash pink on each trigger")
        
        last_report_time = start_time
        
        while time.monotonic() - start_time < duration:
            current_state = self.pin.value
            current_time = time.monotonic()
            elapsed = current_time - start_time
            
            # Report progress every 10 seconds
            if current_time - last_report_time >= 10:
                remaining = duration - elapsed
                print(f"[ReedSwitch] Progress: {int(elapsed)}s / {duration}s | Count: {self.count} | Remaining: {int(remaining)}s")
                last_report_time = current_time
            
            # Detect state change with debounce
            if current_state != self.last_state:
                if (current_time - self.last_debounce_time) > self.debounce_delay:
                    self.last_debounce_time = current_time
                    self.last_state = current_state
                    
                    # Count on closure (pin goes LOW)
                    if not current_state:
                        self.count += 1
                        print(f"[ReedSwitch] *** TRIGGER *** Count = {self.count}")
                        
                        # Flash pink on trigger if enabled
                        if flash_enabled and self.pixel_callback:
                            self.pixel_callback((255, 0, 128))  # Pink flash on trigger
                            await asyncio.sleep(0.1)
                            self.pixel_callback((0, 0, 0))  # Back to off

            await asyncio.sleep(0.01)  # 10ms polling

        print(f"[ReedSwitch] ===================================")
        print(f"[ReedSwitch] Counting period complete")
        print(f"[ReedSwitch] Total triggers: {self.count}")
        print(f"[ReedSwitch] Duration: {duration}s")
        print(f"[ReedSwitch] ===================================")
        return self.count
    
    def get_sensor_type(self):
        return "reed_switch"


# ============================================================================
# HALL EFFECT SENSOR (A3213)
# ============================================================================
class HallEffectSensor:
    """
    A3213 Hall Effect switch - counts magnet detections
    Open-drain output goes LOW when south-pole magnet is near
    Connected: IO1 (signal), GND, VBAT
    """

    def __init__(self, pin=board.IO1, debounce_delay=0.05):
        self.pin = digitalio.DigitalInOut(pin)
        self.pin.direction = digitalio.Direction.INPUT
        self.pin.pull = digitalio.Pull.UP

        self.debounce_delay = debounce_delay
        self.count = 0
        self.last_state = True  # True = no magnet (pulled high)
        self.last_debounce_time = 0
        self.pixel_callback = None
        self.flash_on_batt = False

    def set_pixel_callback(self, callback):
        """Set callback function for controlling NeoPixel"""
        self.pixel_callback = callback

    def set_flash_on_batt(self, value):
        """Enable LED flash on trigger even when on battery"""
        self.flash_on_batt = value

    async def read_for_duration(self, duration=60):
        """
        Count magnet detections for specified duration (seconds)
        Returns: integer count
        """
        import supervisor

        self.count = 0
        start_time = time.monotonic()

        print(f"[HallEffect] Starting {duration} second counting period")
        print(f"[HallEffect] Pin: IO1 (pulled HIGH, triggers on LOW)")
        print(f"[HallEffect] Debounce delay: {self.debounce_delay*1000:.0f}ms")

        usb_connected = supervisor.runtime.usb_connected
        flash_enabled = usb_connected or self.flash_on_batt
        if flash_enabled:
            source = "USB" if usb_connected else "FLASH_ON_BATT"
            print(f"[HallEffect] LED flash enabled ({source}) - will flash pink on each trigger")

        last_report_time = start_time

        while time.monotonic() - start_time < duration:
            current_state = self.pin.value
            current_time = time.monotonic()
            elapsed = current_time - start_time

            # Report progress every 10 seconds
            if current_time - last_report_time >= 10:
                remaining = duration - elapsed
                print(f"[HallEffect] Progress: {int(elapsed)}s / {duration}s | Count: {self.count} | Remaining: {int(remaining)}s")
                last_report_time = current_time

            # Detect state change with debounce
            if current_state != self.last_state:
                if (current_time - self.last_debounce_time) > self.debounce_delay:
                    self.last_debounce_time = current_time
                    self.last_state = current_state

                    # Count on magnet detected (pin goes LOW)
                    if not current_state:
                        self.count += 1
                        print(f"[HallEffect] *** TRIGGER *** Count = {self.count}")

                        # Flash pink on trigger if enabled
                        if flash_enabled and self.pixel_callback:
                            self.pixel_callback((255, 0, 128))  # Pink flash on trigger
                            await asyncio.sleep(0.1)
                            self.pixel_callback((0, 0, 0))  # Back to off

            await asyncio.sleep(0.01)  # 10ms polling

        print(f"[HallEffect] ===================================")
        print(f"[HallEffect] Counting period complete")
        print(f"[HallEffect] Total triggers: {self.count}")
        print(f"[HallEffect] Duration: {duration}s")
        print(f"[HallEffect] ===================================")
        return self.count

    def get_sensor_type(self):
        return "hall_effect"


# ============================================================================
# TEMPERATURE SENSOR (Example for future use)
# ============================================================================
class TemperatureSensor:
    """
    Temperature sensor example (e.g., DHT22, DS18B20, etc.)
    Uncomment and modify when you need it
    """
    
    def __init__(self):
        # Initialize your temperature sensor here
        # Example: self.sensor = adafruit_dht.DHT22(board.IO6)
        pass
    
    async def read_for_duration(self, duration=60):
        """
        Read temperature at intervals for specified duration
        Returns: dictionary with temperature data
        """
        print(f"Temperature: Reading for {duration} seconds...")
        
        # Take reading at start and end, or average multiple readings
        await asyncio.sleep(duration)
        
        # Example return:
        # temperature = self.sensor.temperature
        # return {"value": temperature, "unit": "C"}
        
        return {"value": 25.5, "unit": "C"}  # Placeholder
    
    def get_sensor_type(self):
        return "temperature"


# ============================================================================
# PIR MOTION SENSOR (Example for future use)
# ============================================================================
class MotionSensor:
    """
    PIR motion sensor - counts motion events
    """
    
    def __init__(self, pin=board.IO6):
        self.pin = digitalio.DigitalInOut(pin)
        self.pin.direction = digitalio.Direction.INPUT
        self.count = 0
        self.last_state = False
    
    async def read_for_duration(self, duration=60):
        """
        Count motion events for specified duration
        Returns: integer count
        """
        self.count = 0
        start_time = time.monotonic()
        
        print(f"Motion: Counting for {duration} seconds...")
        
        while time.monotonic() - start_time < duration:
            current_state = self.pin.value
            
            # Count on motion detected (LOW to HIGH transition)
            if current_state and not self.last_state:
                self.count += 1
                print(f"Motion: Count = {self.count}")
            
            self.last_state = current_state
            await asyncio.sleep(0.1)
        
        print(f"Motion: Total count = {self.count}")
        return self.count
    
    def get_sensor_type(self):
        return "motion"


# ============================================================================
# SENSOR FACTORY - ADD NEW SENSORS HERE
# ============================================================================
def get_sensor(sensor_type):
    """
    Factory function to create the appropriate sensor instance
    
    Args:
        sensor_type: string identifier for sensor type
        
    Returns:
        Sensor instance
        
    To add a new sensor:
    1. Create a new class above (like ReedSwitchSensor)
    2. Add it to this dictionary
    3. Update settings.toml with SENSOR_TYPE = "your_sensor"
    """
    sensors = {
        "reed_switch": ReedSwitchSensor,
        "hall_effect": HallEffectSensor,
        "temperature": TemperatureSensor,
        "motion": MotionSensor,
        # Add new sensors here:
        # "pressure": PressureSensor,
        # "humidity": HumiditySensor,
    }
    
    sensor_class = sensors.get(sensor_type.lower())
    if sensor_class:
        return sensor_class()
    else:
        raise ValueError(f"Unknown sensor type: {sensor_type}. Available: {list(sensors.keys())}")


# ============================================================================
# CONVENIENCE FUNCTION (backwards compatible)
# ============================================================================
async def count_reed_switches(duration=60):
    """
    Backwards compatible function for reed switch counting
    """
    sensor = ReedSwitchSensor()
    return await sensor.read_for_duration(duration)
