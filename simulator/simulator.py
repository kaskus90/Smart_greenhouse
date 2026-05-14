import json
import math
import os
import random
import time

import paho.mqtt.client as mqtt

BROKER = os.getenv("MQTT_BROKER", "localhost")
PORT = int(os.getenv("MQTT_PORT", "1883"))
INTERVAL = float(os.getenv("PUBLISH_INTERVAL", "5"))

NODES = [
    {"id": "node1", "temp_offset": 0.0, "soil_offset": 0.0},
    {"id": "node2", "temp_offset": 1.8, "soil_offset": -8.0},
]

THRESHOLDS = {
    "temperature": {"warn": 28, "critical": 32},
    "humidity": {"warn": 75, "critical": 85},
    "soil_moisture": {"low_warn": 35, "low_critical": 25},
}


def wave(t, base, amplitude, period, noise_std):
    return base + amplitude * math.sin(2 * math.pi * t / period) + random.gauss(0, noise_std)


def get_readings(t, node):
    temp = wave(t, 24.0, 6.0, 3600, 0.3) + node["temp_offset"]
    humidity = wave(t, 58.0, 18.0, 7200, 1.0)
    soil = wave(t, 52.0, 24.0, 14400, 1.5) + node["soil_offset"]
    light = max(0.0, wave(t, 480.0, 420.0, 86400, 15.0))

    return {
        "temperature": round(temp, 2),
        "humidity": round(min(max(humidity, 10), 99), 2),
        "soil_moisture": round(min(max(soil, 0), 100), 2),
        "light": round(light, 1),
        "timestamp": int(time.time()),
    }


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print(f"Connected to {BROKER}:{PORT}", flush=True)
    else:
        print(f"Connection failed: reason_code={reason_code}", flush=True)


def on_disconnect(client, userdata, flags, reason_code, properties):
    print(f"Disconnected (rc={reason_code})", flush=True)


def main():
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="greenhouse-simulator")
    client.on_connect = on_connect
    client.on_disconnect = on_disconnect

    while True:
        try:
            client.connect(BROKER, PORT, keepalive=60)
            break
        except Exception as exc:
            print(f"Cannot connect to {BROKER}:{PORT} — {exc}. Retrying in 5s…", flush=True)
            time.sleep(5)

    client.loop_start()
    t_start = time.time()

    try:
        while True:
            t = time.time() - t_start
            for node in NODES:
                readings = get_readings(t, node)
                topic = f"greenhouse/{node['id']}/sensors"
                client.publish(topic, json.dumps(readings), qos=0)
                print(f"[{node['id']}] T={readings['temperature']}°C  "
                      f"H={readings['humidity']}%  "
                      f"Soil={readings['soil_moisture']}%  "
                      f"Light={readings['light']} lux", flush=True)
            time.sleep(INTERVAL)
    except KeyboardInterrupt:
        print("Stopping simulator…", flush=True)
    finally:
        client.loop_stop()
        client.disconnect()


if __name__ == "__main__":
    main()
