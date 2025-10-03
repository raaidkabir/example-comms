# mqtt_wrapper.py
import paho.mqtt.client as mqtt
import threading
import json

class MQTTDriver:
    def __init__(self, broker="localhost", port=1883):
        self.client = mqtt.Client()
        self.client.connect(broker, port, 60)
        self.client.loop_start()
        self.subscriptions = {}

    def publish(self, topic, message):
        if isinstance(message, dict):
            message = json.dumps(message)
        self.client.publish(topic, message)

    def subscribe(self, topic, callback):
        def on_message(client, userdata, msg):
            payload = msg.payload.decode()
            try:
                payload = json.loads(payload)
            except:
                pass
            callback(payload)
        self.client.message_callback_add(topic, on_message)
        self.client.subscribe(topic)
        self.subscriptions[topic] = callback
