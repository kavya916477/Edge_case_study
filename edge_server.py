import json, time, statistics, os
from collections import deque
import paho.mqtt.client as mqtt
import joblib
from crypto_utils import encrypt_text

BROKER, PORT = "127.0.0.1", 1883
ox_values = deque(maxlen=30)
bp_values = deque(maxlen=10)
scale_start_weight = {}
model = joblib.load("bp_model.joblib") if os.path.exists("bp_model.joblib") else None
cloud_client = mqtt.Client(client_id="edge-cloud-publisher")

def on_connect(client, userdata, flags, rc):
    print("EDGE SERVER connected to MQTT broker. Listening for virtual devices...")
    client.subscribe("devices/readings")

def publish_cloud(summary):
    try:
        payload = encrypt_text(json.dumps(summary))
        cloud_client.publish("cloud/encrypted", payload)
        print("[EDGE -> CLOUD] Encrypted summary published.")
    except Exception as e:
        print("[CLOUD PUBLISH ERROR]", e)

def heat_index_f(temp_c, humidity):
    t = temp_c * 9/5 + 32
    r = humidity
    simple = 0.5 * (t + 61 + ((t-68)*1.2) + (r*0.094))
    hi = (simple + t) / 2
    if hi >= 80:
        hi = (-42.379 + 2.04901523*t + 10.14333127*r
              - 0.22475541*t*r - 0.00683783*t*t
              - 0.05481717*r*r + 0.00122874*t*t*r
              + 0.00085282*t*r*r - 0.00000199*t*t*r*r)
        if r < 13 and 80 <= t <= 112:
            hi -= ((13-r)/4) * ((17-abs(t-95))/17)**0.5
        elif r > 85 and 80 <= t <= 87:
            hi += ((r-85)/10) * ((87-t)/5)
    return hi

def heat_category(hi):
    if hi >= 125: return 3, "EXTREME_DANGER"
    if hi >= 103: return 2, "DANGER"
    if hi >= 90: return 1, "EXTREME_CAUTION"
    if hi >= 80: return 0, "CAUTION"
    return -1, "NORMAL"

def on_message(client, userdata, msg):
    try:
        d = json.loads(msg.payload.decode())
        kind = d.get("type")
        if kind == "oximeter":
            if d.get("signal_strength", 0) < 0.5:
                print("[OXIMETER] POOR_SIGNAL - reading ignored")
                return
            ox_values.append(d)
            if len(ox_values) < 30:
                print(f"[OXIMETER] WARMING_UP ({len(ox_values)}/30 good readings)")
                return
            med_spo2 = statistics.median(x["spo2"] for x in ox_values)
            med_fio2 = statistics.median(x["fio2"] for x in ox_values)
            ratio = med_spo2 / med_fio2
            status = "MILD_RANGE" if ratio > 235 else "MODERATE_RANGE" if ratio > 148 else "SEVERE_RANGE"
            if med_spo2 > 97: status = "NO_SCREENING_ALERT"
            print(f"[CASE I] SpO2={med_spo2:.1f}% S/F={ratio:.1f} STATUS={status}")
            publish_cloud({"case":"oximeter","status":status,"sf_ratio":round(ratio,1)})
        elif kind == "bp":
            sbp, dbp = d["sbp"], d["dbp"]
            mapv = (sbp + 2*dbp)/3
            bp_values.append(mapv)
            if mapv < 65:
                status = "HYPOTENSION_NOW"
                probability = 1.0
            elif len(bp_values) >= 10 and model is not None:
                vals = list(bp_values)
                slope = (vals[-1] - vals[0]) / max(1, len(vals)-1)
                features = [[vals[-1], statistics.mean(vals), min(vals),
                             max(vals)-min(vals), slope, vals[-1]-vals[-2]]]
                probability = float(model.predict_proba(features)[0][1])
                status = "RISK_NEXT_5_MIN" if probability >= 0.5 or slope < -1.5 else "STABLE"
            else:
                probability = 0.0
                status = "WARMING_UP"
            print(f"[CASE II] SBP={sbp} DBP={dbp} MAP={mapv:.1f} STATUS={status} risk={probability:.2f}")
            publish_cloud({"case":"bp","status":status,"map":round(mapv,1)})
        elif kind == "scale":
            pid = d.get("patient","P001")
            weight = d["weight"]
            scale_start_weight.setdefault(pid, weight)
            loss = max(0, (scale_start_weight[pid]-weight)/scale_start_weight[pid]*100)
            hi = heat_index_f(d["temperature_c"], d["humidity"])
            level, category = heat_category(hi)
            if loss >= 2 or d["body_water"] < 50 or d["bmi"] >= 30:
                level = min(3, level+1)
                category = ["CAUTION","EXTREME_CAUTION","DANGER","EXTREME_DANGER"][level] if level >= 0 else category
            print(f"[CASE III] {pid} HeatIndex={hi:.1f}F weight_loss={loss:.1f}% STATUS={category}")
            publish_cloud({"case":"scale","patient":pid,"status":category,"heat_index_f":round(hi,1)})
    except Exception as e:
        print("[EDGE ERROR]", repr(e))

def main():
    try:
        cloud_client.connect(BROKER, PORT, 60)
        cloud_client.loop_start()
        client = mqtt.Client(client_id="edge-server")
        client.on_connect = on_connect
        client.on_message = on_message
        client.connect(BROKER, PORT, 60)
        print("Starting edge analytics locally. Press Ctrl+C to stop.")
        client.loop_forever()
    except KeyboardInterrupt:
        print("Edge server stopped.")
    except Exception as e:
        print("Could not connect. Start the MQTT broker first.", repr(e))

if __name__ == "__main__":
    main()
