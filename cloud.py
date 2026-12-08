import paho.mqtt.client as mqtt

def on_connect(client, userdata, flags, rc):
    print("CLOUD RECEIVER connected. Waiting for encrypted summaries...")
    client.subscribe("cloud/encrypted")

def on_message(client, userdata, msg):
    print("[CLOUD] Encrypted summary received:", msg.payload.decode()[:90] + "...")

client = mqtt.Client(client_id="cloud-receiver")
client.on_connect = on_connect
client.on_message = on_message
print("Cloud receiver started. It displays ciphertext only; it does not decrypt.")
try:
    client.connect("127.0.0.1", 1883, 60)
    client.loop_forever()
except KeyboardInterrupt:
    print("Cloud receiver stopped.")
except Exception as e:
    print("Could not connect. Start the MQTT broker first.", repr(e))
