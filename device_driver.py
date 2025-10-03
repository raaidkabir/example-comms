# device_driver.py
import threading
import time
import random

class DeviceDriver:
    def __init__(self, mqtt_driver):
        self.mqtt = mqtt_driver
        self.command_handlers = {}
        self.state = {
            "led": "OFF",
            "motor": "STOPPED",
        }
        self.mqtt.subscribe("device/command/+", self._on_command)
        self.mqtt.subscribe("device/query/+", self._on_query)

    # ---- Command registration ----
    def register_command(self, command_name, handler):
        self.command_handlers[command_name] = handler

    # ---- Internal command processing ----
    def _on_command(self, payload):
        command = payload.get("command")
        callback_topic = payload.get("callback_topic")
        if command in self.command_handlers:
            # Run each command in its own thread
            threading.Thread(target=self._execute_command, args=(command, callback_topic), daemon=True).start()

    def _execute_command(self, command, callback_topic):
        result = self.command_handlers[command]()  # call the registered function
        if callback_topic:
            self.mqtt.publish(callback_topic, {"command": command, "result": result})

    # ---- Telemetry loop ----
    def start_telemetry(self, telemetry_func, topic="device/telemetry", interval=5):
        def loop():
            while True:
                data = telemetry_func()
                print(data)
                self.mqtt.publish(topic, data)  # <-- pass dict, not JSON string
                time.sleep(interval)
                print("hi")
        threading.Thread(target=loop, daemon=True).start()
# ---- Query handler ----
    def _on_query(self, payload):
        query_name = payload.get("query")
        callback_topic = payload.get("callback_topic")
        result = self.state.get(query_name, "UNKNOWN")
        if callback_topic:
            self.mqtt.publish(callback_topic, {"query": query_name, "result": result})

    # Update command execution to modify state
    def _execute_command(self, command, callback_topic):
        result = self.command_handlers[command]()
        # Update internal state
        if command == "led_on":
            self.state["led"] = "ON"
        elif command == "led_off":
            self.state["led"] = "OFF"
        elif command == "motor_start":
            self.state["motor"] = "RUNNING"
        # Send ack
        if callback_topic:
            self.mqtt.publish(callback_topic, {"command": command, "result": result})