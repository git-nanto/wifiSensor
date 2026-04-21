"""
MQTT Sender module
Handles connecting to WiFi and publishing sensor data to MQTT broker
"""

import wifi
import socketpool
import ssl
import adafruit_minimqtt.adafruit_minimqtt as MQTT

def connect_wifi(ssid, password, timeout=10):
    """Connect to WiFi network"""
    try:
        print(f"[WiFi] Enabling WiFi radio...")
        wifi.radio.enabled = True
        import time
        time.sleep(0.5)  # Give radio time to enable
        
        print(f"[WiFi] Connecting to '{ssid}'...")
        print(f"[WiFi] Timeout: {timeout} seconds")
        
        wifi.radio.connect(ssid, password, timeout=timeout)
        
        print(f"[WiFi] ✓ Connected successfully!")
        print(f"[WiFi] IP Address: {wifi.radio.ipv4_address}")
        print(f"[WiFi] Signal strength: {wifi.radio.ap_info.rssi} dBm")
        return True
        
    except Exception as e:
        print(f"[WiFi] ✗ Connection failed: {e}")
        print(f"[WiFi] Error type: {type(e).__name__}")
        return False

def send_mqtt_data(config, count, battery_voltage):
    """Send data to MQTT server"""
    mqtt_client = None
    try:
        print(f"[MQTT] Creating socket pool...")
        pool = socketpool.SocketPool(wifi.radio)
        
        print(f"[MQTT] Initializing MQTT client...")
        print(f"[MQTT] Broker: {config.mqtt_server}:{config.mqtt_port}")
        print(f"[MQTT] Username: {config.mqtt_username}")
        print(f"[MQTT] TLS: {'enabled' if config.mqtt_tls else 'disabled'}")

        ssl_context = ssl.create_default_context() if config.mqtt_tls else None

        mqtt_client = MQTT.MQTT(
            broker=config.mqtt_server,
            port=config.mqtt_port,
            username=config.mqtt_username,
            password=config.mqtt_password,
            socket_pool=pool,
            is_ssl=config.mqtt_tls,
            ssl_context=ssl_context,
            connect_retries=2,
            recv_timeout=5
        )
        
        print(f"[MQTT] Connecting to broker...")
        mqtt_client.connect()
        print(f"[MQTT] ✓ Connected to broker")
        
        # Publish count
        count_topic = f"sensors/{config.sensor_name}/value"
        count_payload = str(count)
        print(f"[MQTT] Publishing count:")
        print(f"[MQTT]   Topic: '{count_topic}' ({len(count_topic)} chars)")
        print(f"[MQTT]   Payload: '{count_payload}' ({len(count_payload)} chars)")
        print(f"[MQTT]   QoS: 0, Retain: False")
        mqtt_client.publish(count_topic, count_payload, qos=0, retain=False)
        print(f"[MQTT] ✓ Published count")
        
        # Publish battery voltage
        batt_topic = f"sensors/{config.sensor_name}/batt"
        batt_payload = f"{battery_voltage:.2f}"
        print(f"[MQTT] Publishing battery:")
        print(f"[MQTT]   Topic: '{batt_topic}' ({len(batt_topic)} chars)")
        print(f"[MQTT]   Payload: '{batt_payload}' ({len(batt_payload)} chars)")
        print(f"[MQTT]   QoS: 0, Retain: False")
        mqtt_client.publish(batt_topic, batt_payload, qos=0, retain=False)
        print(f"[MQTT] ✓ Published battery voltage")
        
        print(f"[MQTT] Waiting for confirmations...")
        import time
        time.sleep(0.2)
        
        mqtt_client.disconnect()
        print(f"[MQTT] ✓ Disconnected from broker")
        print(f"[MQTT] ✓ All data sent successfully")
        return True
        
    except OSError as e:
        print(f"[MQTT] ✗ Connection error: Cannot reach broker at {config.mqtt_server}:{config.mqtt_port}")
        print(f"[MQTT]   Error details: {e}")
        print(f"[MQTT]   Check: 1) MQTT server is running, 2) IP address is correct, 3) Port is correct")
        if mqtt_client:
            try:
                mqtt_client.disconnect()
            except:
                pass
        return False
    except ValueError as e:
        print(f"[MQTT] ✗ Configuration error: {e}")
        print(f"[MQTT]   Check your MQTT username/password and server settings")
        if mqtt_client:
            try:
                mqtt_client.disconnect()
            except:
                pass
        return False
    except Exception as e:
        print(f"[MQTT] ✗ Error: {e}")
        print(f"[MQTT]   Error type: {type(e).__name__}")
        if mqtt_client:
            try:
                mqtt_client.disconnect()
            except:
                pass
        return False

def disconnect_wifi():
    """Disconnect and disable WiFi"""
    try:
        print(f"[WiFi] Disabling WiFi radio...")
        wifi.radio.enabled = False
        print(f"[WiFi] ✓ WiFi disabled")
    except Exception as e:
        print(f"[WiFi] Warning: disconnect error: {e}")
