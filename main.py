# main.py
from mqtt_wrapper import MQTTDriver
from device_driver import DeviceDriver
import random
import time

# --- MQTT ---
mqtt = MQTTDriver(broker="localhost", port=1883)

# --- Device Driver ---
driver = DeviceDriver(mqtt)

# --- Register Commands ---
def led_on():
    print("LED turned ON")
    return "LED_ON_ACK"

def led_off():
    print("LED turned OFF")
    return "LED_OFF_ACK"

def motor_start():
    print("Motor STARTED")
    return "MOTOR_START_ACK"

driver.register_command("led_on", led_on)
driver.register_command("led_off", led_off)
driver.register_command("motor_start", motor_start)

# --- Telemetry Function ---
def read_sensors():
    return {
        "measurement": "temperature",
        "tags": {"location": "office"},
        "fields": {"value": 26.5}
    }

driver.start_telemetry(read_sensors, interval=0.0001)

# Keep alive
import time
while True:
    time.sleep(0.01)
