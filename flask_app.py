# flask_app.py
from flask import Flask, request, jsonify
from mqtt_wrapper import MQTTDriver

app = Flask(__name__)
mqtt = MQTTDriver(broker="localhost", port=1883)

@app.route("/led_on", methods=["POST"])
def led_on():
    mqtt.publish("device/command/led_on", {"command": "led_on", "callback_topic": "device/ack/led_on"})
    return jsonify({"status": "sent"})

@app.route("/led_off", methods=["POST"])
def led_off():
    mqtt.publish("device/command/led_off", {"command": "led_off", "callback_topic": "device/ack/led_off"})
    return jsonify({"status": "sent"})

@app.route("/motor_start", methods=["POST"])
def motor_start():
    mqtt.publish("device/command/motor_start", {"command": "motor_start", "callback_topic": "device/ack/motor_start"})
    return jsonify({"status": "sent"})
    # flask_app.py (additional imports)
import uuid
import time

@app.route("/state/<state_name>", methods=["GET"])
def get_state(state_name):
    # Generate a temporary unique callback topic
    callback_topic = f"device/query/resp/{uuid.uuid4().hex}"
    response = {}

    # Callback to store response
    def on_response(payload):
        response.update(payload)

    # Subscribe to callback
    mqtt.subscribe(callback_topic, on_response)

    # Publish query
    mqtt.publish(f"device/query/{state_name}", {"query": state_name, "callback_topic": callback_topic})

    # Wait for response (timeout after 2s)
    timeout = 2
    start = time.time()
    while "result" not in response and (time.time() - start) < timeout:
        time.sleep(0.01)

    if "result" not in response:
        return jsonify({"error": "Timeout"}), 504
    return jsonify(response)

if __name__ == "__main__":
    app.run(port=5000)
