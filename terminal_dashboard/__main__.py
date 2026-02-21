import argparse
import json
import time
from collections import defaultdict, deque
from datetime import datetime

import paho.mqtt.client as mqtt

def now_local():
    return datetime.now().strftime("%H:%M:%S")

def render(latest, alarms):
    # Clear screen (ANSI)
    print("\033[2J\033[H", end="")
    print(f"MQTT Terminal Dashboard  |  {now_local()}")
    print("-" * 72)

    if not latest:
        print("Waiting for telemetry...")
        return

    print(f"{'DEVICE':<10} {'TEMP(C)':>8} {'VIB(g)':>8} {'CUR(A)':>8} {'RPM':>8}   LAST_TS")
    for dev, payload in sorted(latest.items()):
        print(
            f"{dev:<10} "
            f"{payload.get('temperature_c',0):>8} "
            f"{payload.get('vibration_g',0):>8} "
            f"{payload.get('motor_current_a',0):>8} "
            f"{payload.get('motor_rpm',0):>8}   "
            f"{payload.get('ts','')[:19]}"
        )

    print("\nRecent alarms (latest 10)")
    print("-" * 72)
    if not alarms:
        print("No alarms yet.")
    else:
        for a in list(alarms)[-10:]:
            print(f"[{a.get('ts','')[:19]}] {a.get('device_id')} | {a.get('severity')} | {a.get('reason')}")

def main():
    ap = argparse.ArgumentParser(description="Terminal MQTT Dashboard Subscriber")
    ap.add_argument("--broker", required=True)
    ap.add_argument("--port", type=int, default=1883)
    ap.add_argument("--site", default="demo_site")
    args = ap.parse_args()

    latest = {}
    alarms = deque(maxlen=200)

    def on_message(client, userdata, msg):
        try:
            payload = json.loads(msg.payload.decode("utf-8"))
        except Exception:
            return
        topic = msg.topic
        if "/telemetry/" in topic:
            latest[payload.get("device_id","unknown")] = payload
        elif "/alarms/" in topic:
            alarms.append(payload)

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.on_message = on_message
    client.connect(args.broker, args.port, keepalive=60)

    client.subscribe(f"factory/{args.site}/telemetry/#")
    client.subscribe(f"factory/{args.site}/alarms/#")

    client.loop_start()
    print(f"[SUB] Subscribed to site={args.site} on {args.broker}:{args.port}")
    try:
        while True:
            render(latest, alarms)
            time.sleep(0.5)
    except KeyboardInterrupt:
        pass
    finally:
        client.loop_stop()
        client.disconnect()

if __name__ == "__main__":
    main()
