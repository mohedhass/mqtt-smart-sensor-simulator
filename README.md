# MQTT Smart Sensor Simulator + Terminal Dashboard

Simulates multiple industrial sensors publishing telemetry over **MQTT** and provides a simple terminal dashboard
subscriber that shows live updates and alarms.

## What it demonstrates
- MQTT pub/sub patterns (topic design, JSON payloads)
- Lightweight “edge device” simulation
- Streaming telemetry consumer (dash in terminal)

## Prereqs
You need an MQTT broker. Easiest options:
- Local Mosquitto (recommended)
- Any reachable broker IP (lab / cloud)

## Quick start (with local Mosquitto)

### 1) Install Mosquitto
- macOS (Homebrew): `brew install mosquitto`
- Ubuntu/Debian: `sudo apt-get install mosquitto mosquitto-clients`

Start broker:
```bash
mosquitto -v
```

### 2) Create venv + install deps
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3) Run sensor publisher
```bash
python -m sensor_publisher --broker 127.0.0.1 --port 1883 --site nairobi_lab --devices 3
```

### 4) Run terminal dashboard subscriber
```bash
python -m terminal_dashboard --broker 127.0.0.1 --port 1883 --site nairobi_lab
```

## Topic design
- Telemetry: `factory/<site>/telemetry/<device_id>`
- Alarms:    `factory/<site>/alarms/<device_id>`

## Payloads
JSON with timestamp + measurements.

## License
MIT
