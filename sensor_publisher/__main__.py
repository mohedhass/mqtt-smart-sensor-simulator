import argparse
import json
import random
import time
from datetime import datetime, timezone

import paho.mqtt.client as mqtt

def make_payload(device_id: str):
    # Simulate typical industrial measurements
    temp = round(random.uniform(22.0, 45.0), 2)
    vib = round(random.uniform(0.05, 2.5), 3)          # g
    current = round(random.uniform(0.8, 12.0), 2)      # A
    rpm = random.randint(900, 3200)

    return {
        "ts": datetime.now(timezone.utc).isoformat(),
        "device_id": device_id,
        "temperature_c": temp,
        "vibration_g": vib,
        "motor_current_a": current,
        "motor_rpm": rpm
    }

def main():
    ap = argparse.ArgumentParser(description="MQTT Smart Sensor Publisher")
    ap.add_argument("--broker", required=True)
    ap.add_argument("--port", type=int, default=1883)
    ap.add_argument("--site", default="demo_site")
    ap.add_argument("--devices", type=int, default=3)
    ap.add_argument("--interval", type=float, default=1.0)
    args = ap.parse_args()

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.connect(args.broker, args.port, keepalive=60)

    device_ids = [f"device_{i+1:02d}" for i in range(args.devices)]
    print(f"[PUB] Connected to {args.broker}:{args.port} | site={args.site} | devices={device_ids}")

    while True:
        for dev in device_ids:
            payload = make_payload(dev)
            topic = f"factory/{args.site}/telemetry/{dev}"
            client.publish(topic, json.dumps(payload), qos=0, retain=False)

            # Simple alarm rule
            if payload["temperature_c"] > 40.0 or payload["vibration_g"] > 2.0:
                alarm_topic = f"factory/{args.site}/alarms/{dev}"
                alarm = {
                    "ts": payload["ts"],
                    "device_id": dev,
                    "severity": "HIGH",
                    "reason": "TEMP_HIGH" if payload["temperature_c"] > 40.0 else "VIB_HIGH",
                    "snapshot": payload
                }
                client.publish(alarm_topic, json.dumps(alarm), qos=0, retain=False)

        time.sleep(args.interval)

if __name__ == "__main__":
    main()
