"""
Configuration management module - READ ONLY
Simply reads settings.toml from filesystem
"""

class Config:
    def __init__(self):
        self.wifi_ssid = None
        self.wifi_password = None
        self.mqtt_server = None
        self.mqtt_port = 1883
        self.mqtt_username = None
        self.mqtt_password = None
        self.sensor_name = None
        self.sensor_type = "reed_switch"  # Default sensor type
        self.reading_duration = 60  # Default 60 seconds
        self.verbose = True  # Default verbose logging (set False to save battery)
        self.flash_on_batt = False  # Default no LED flash on battery
        self.mqtt_tls = False  # Default no TLS (use True for port 8883)
        
    def load(self):
        """Load configuration from settings.toml"""
        try:
            with open('/settings.toml', 'r') as f:
                content = f.read()
                for line in content.split('\n'):
                    line = line.strip()
                    if '=' in line and not line.startswith('#'):
                        key, value = line.split('=', 1)
                        key = key.strip()
                        value = value.strip()
                        # Strip inline comments from unquoted values
                        if not (value.startswith('"') or value.startswith("'")):
                            if '#' in value:
                                value = value[:value.index('#')].strip()
                        value = value.strip('"').strip("'")
                        
                        if key == 'WIFI_SSID':
                            self.wifi_ssid = value
                        elif key == 'WIFI_PASSWORD':
                            self.wifi_password = value
                        elif key == 'MQTT_SERVER':
                            self.mqtt_server = value
                        elif key == 'MQTT_PORT':
                            self.mqtt_port = int(value)
                        elif key == 'MQTT_USERNAME':
                            self.mqtt_username = value
                        elif key == 'MQTT_PASSWORD':
                            self.mqtt_password = value
                        elif key == 'SENSOR_NAME':
                            self.sensor_name = value
                        elif key == 'SENSOR_TYPE':
                            self.sensor_type = value
                        elif key == 'READING_DURATION':
                            self.reading_duration = int(value)
                        elif key == 'VERBOSE':
                            self.verbose = value.lower() in ('true', '1', 'yes')
                        elif key == 'FLASH_ON_BATT':
                            self.flash_on_batt = value.lower() in ('true', '1', 'yes')
                        elif key == 'MQTT_TLS':
                            self.mqtt_tls = value.lower() in ('true', '1', 'yes')
            
            print("✓ Config loaded from settings.toml")
            return True
            
        except OSError:
            print("✗ settings.toml not found - please create it!")
            return False
        except Exception as e:
            print(f"✗ Config load error: {e}")
            return False
    
    def is_configured(self):
        """Check if all required settings are present"""
        return all([
            self.wifi_ssid,
            self.wifi_password,
            self.mqtt_server,
            self.mqtt_port,
            self.mqtt_username,
            self.mqtt_password,
            self.sensor_name
        ])
