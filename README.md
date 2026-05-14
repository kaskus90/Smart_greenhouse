# Smart Greenhouse

A simulated IoT greenhouse: fake ESP32 sensor data flows through MQTT → Node-RED → InfluxDB → Grafana. No physical hardware needed to start.

## Stack

| Service | Port | Purpose |
|---------|------|---------|
| Mosquitto | 1883 | MQTT broker |
| Node-RED | 1880 | Control logic (thresholds → actuators) |
| InfluxDB | 8086 | Time-series storage |
| Grafana | 3000 | Live dashboard |
| Simulator | — | Python script publishing fake sensor data |

## Quick start

```bash
docker compose up --build
```

Then open:
- Grafana dashboard → http://localhost:3000 (admin / greenhouse123)
- Node-RED editor → http://localhost:1880
- InfluxDB UI → http://localhost:8086 (admin / greenhouse123)

The simulator starts automatically and publishes readings for **node1** and **node2** every 5 seconds.

## MQTT topics

| Topic | Direction | Payload |
|-------|-----------|---------|
| `greenhouse/<node>/sensors` | simulator → Node-RED | `{"temperature":24.5,"humidity":58.2,"soil_moisture":51.0,"light":480.0}` |
| `greenhouse/<node>/actuators/fan` | Node-RED → ESP32 | `{"state":"ON","reason":"high_temp"}` |
| `greenhouse/<node>/actuators/pump` | Node-RED → ESP32 | `{"state":"ON","reason":"dry_soil"}` |
| `greenhouse/<node>/actuators/light` | Node-RED → ESP32 | `{"state":"ON","reason":"low_light"}` |

## Thresholds (Node-RED)

| Sensor | ON trigger | OFF trigger |
|--------|-----------|------------|
| Fan | temp > 30 °C | temp < 20 °C |
| Pump | soil < 30 % | soil > 65 % |
| Grow light | light < 200 lux | light > 600 lux |

Edit thresholds in Node-RED at http://localhost:1880 → **Threshold Logic** function node.

## Run simulator standalone (without Docker)

```bash
cd simulator
pip install -r requirements.txt
MQTT_BROKER=localhost python simulator.py
```

## Project structure

```
├── docker-compose.yml
├── .env                          # credentials (do not commit to public repos)
├── mosquitto/config/
│   └── mosquitto.conf
├── simulator/
│   ├── simulator.py
│   ├── requirements.txt
│   └── Dockerfile
├── node-red/
│   └── flows.json                # imported automatically on startup
└── grafana/
    └── provisioning/
        ├── datasources/influxdb.yml
        └── dashboards/
            ├── dashboard.yml
            └── greenhouse.json
```

## Next steps

- Connect a real ESP32: flash MicroPython or Arduino, publish the same JSON schema to the same MQTT topics
- Add Grafana alerts (Alerting → Alert rules) to send email/Slack when temperature exceeds a threshold
- Add a Node-RED dashboard (install `node-red-dashboard`) for a simple browser UI with gauges
