import argparse, json, random, time
import paho.mqtt.client as mqtt

def send(client, data):
    client.publish("devices/readings", json.dumps(data))
    time.sleep(1)

def oximeter(client):
    print("Virtual pulse oximeter started. Simulating falling SpO2 on 40% oxygen.")
    for i in range(75):
        spo2 = max(78, 99 - i*0.25 + random.uniform(-0.5,0.5))
        signal = 0.25 if i in (8, 21, 39) else random.uniform(0.65,1.0)
        send(client, {"type":"oximeter","spo2":round(spo2,1),"fio2":0.40,
                      "signal_strength":signal})
    print("Oximeter simulation completed.")

def bp(client):
    print("Virtual BP monitor started. One simulated minute is sent each second.")
    sbp, dbp = 120, 80
    for i in range(90):
        if i > 20:
            sbp -= 0.65
            dbp -= 0.38
        send(client, {"type":"bp","sbp":round(sbp+random.uniform(-1,1)),
                      "dbp":round(dbp+random.uniform(-1,1))})
    print("BP simulation completed.")

def scale(client, patient):
    print(f"Virtual body composition scale started for {patient}.")
    weight = 70.0 if patient == "P001" else 82.0
    body_water = 52 if patient == "P001" else 47
    bmi = 24 if patient == "P001" else 31
    for i in range(65):
        send(client, {"type":"scale","patient":patient,
                      "weight":round(weight-i*0.025,2),
                      "body_water":body_water,"bmi":bmi,
                      "temperature_c":31+i*0.12,
                      "humidity":55+i*0.35})
    print("Scale simulation completed.")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("device", choices=["oximeter","bp","scale"])
    parser.add_argument("--patient", default="P001")
    args = parser.parse_args()
    client = mqtt.Client(client_id="virtual-"+args.device)
    try:
        client.connect("127.0.0.1",1883,60)
        client.loop_start()
        time.sleep(1)
        {"oximeter":oximeter,"bp":bp,"scale":lambda c:scale(c,args.patient)}[args.device](client)
    except KeyboardInterrupt:
        print("Simulation stopped.")
    except Exception as e:
        print("Could not connect. Start the MQTT broker and edge server first.",repr(e))
    finally:
        client.loop_stop()
        client.disconnect()

if __name__ == "__main__":
    main()
