"""
MQTT Sender module
Handles connecting to WiFi and publishing sensor data to MQTT broker
"""

import wifi
import socketpool
import adafruit_minimqtt.adafruit_minimqtt as MQTT
import ssl
import time

def connect_wifi(ssid, password, timeout=10):
    """Connect to WiFi network"""
    try:
        print(f"[WiFi] Enabling WiFi radio...")
        wifi.radio.enabled = True
        time.sleep(0.5)  # Give radio time to enable

        print(f"[WiFi] Connecting to '{ssid}'...")
        wifi.radio.connect(ssid, password, timeout=timeout)

        print(f"[WiFi] Connected successfully!")
        print(f"[WiFi] IP Address: {wifi.radio.ipv4_address}")
        print(f"[WiFi] Signal strength: {wifi.radio.ap_info.rssi} dBm")
        return True

    except Exception as e:
        print(f"[WiFi] Connection failed: {e}")
        return False

def _on_platform_response(client, topic, message):
    # Cumulocity responds on s/ds with SmartREST status codes.
    # A bare "200" means accepted; errors include a code and description.
    code = message.split(",")[0].strip()
    if code == "200":
        print(f"[MQTT] Platform accepted measurements (200 OK)")
    else:
        print(f"[MQTT] Platform error response: {message}")
        print(f"[MQTT]   Code {code}: 40=bad request, 41=unauthorized, 42=not found, 50=server error")

def send_mqtt_data(config, count, battery_voltage):
    """Send data to MQTT server"""
    if not config.mqtt_client_id:
        print(f"[MQTT] WARNING: MQTT_CLIENT_ID not set - Cumulocity requires this to match your Device ID")

    ssl_context = None
    if config.mqtt_tls:
        ssl_context = ssl.create_default_context()
    mqtt_client = None
    try:
        pool = socketpool.SocketPool(wifi.radio)

        print(f"[MQTT] Broker: {config.mqtt_server}:{config.mqtt_port}")
        print(f"[MQTT] Username: {config.mqtt_username}")
        print(f"[MQTT] Client ID: {config.mqtt_client_id}")

        mqtt_client = MQTT.MQTT(
            broker=config.mqtt_server,
            port=config.mqtt_port,
            username=config.mqtt_username,
            password=config.mqtt_password,
            client_id=config.mqtt_client_id,
            socket_pool=pool,
            ssl_context=ssl_context,
            is_ssl=config.mqtt_tls,
            connect_retries=2,
            recv_timeout=5,
        )

        mqtt_client.on_message = _on_platform_response

        print(f"[MQTT] Connecting to broker...")
        mqtt_client.connect()
        print(f"[MQTT] Connected to broker")

        # Publish sensor count and battery as Cumulocity SmartREST measurements.
        # Topic s/us is the Cumulocity static SmartREST ingestion topic.
        # Template 200: 200,<type>,<series>,<value>
        topic = "s/us"
        payload = (
            f"200,{config.sensor_name},count,{count}\n"
            f"200,battery,voltage,{battery_voltage:.2f}"
        )
        print(f"[MQTT] Publishing SmartREST to '{topic}':")
        print(f"[MQTT]   {repr(payload)}")
        mqtt_client.publish(topic, payload, qos=0, retain=False)

        mqtt_client.disconnect()
        print(f"[MQTT] Disconnected from broker")
        return True

    except OSError as e:
        print(f"[MQTT] Connection error: {e}")
        print(f"[MQTT]   Check broker address, port, and network connectivity")
        if mqtt_client:
            try:
                mqtt_client.disconnect()
            except:
                pass
        return False
    except ValueError as e:
        print(f"[MQTT] Configuration error: {e}")
        print(f"[MQTT]   Check MQTT_USERNAME, MQTT_PASSWORD, and MQTT_CLIENT_ID in settings.toml")
        if mqtt_client:
            try:
                mqtt_client.disconnect()
            except:
                pass
        return False
    except Exception as e:
        print(f"[MQTT] Error: {type(e).__name__}: {e}")
        if mqtt_client:
            try:
                mqtt_client.disconnect()
            except:
                pass
        return False

def disconnect_wifi():
    """Disconnect and disable WiFi"""
    try:
        wifi.radio.enabled = False
        print(f"[WiFi] WiFi disabled")
    except Exception as e:
        print(f"[WiFi] Warning: disconnect error: {e}")