import json
import paho.mqtt.client as mqtt
from config import MQTT_BROKER, MQTT_PORT, MQTT_BASE

try:
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="elderly_robot")
except AttributeError:
    client = mqtt.Client(client_id="elderly_robot")

try:
    client.connect_async(MQTT_BROKER, MQTT_PORT, keepalive=30)
    client.loop_start()
except Exception as exc:
    print("MQTT unavailable, running offline:", exc)

def _pub(topic, payload, **kw):
    try:
        client.publish(f"{MQTT_BASE}/{topic}", json.dumps(payload), **kw)
    except Exception:
        pass

def publish_status(status, battery):  _pub("status", {"status": status, "battery": battery})
def publish_person(detected, pos):    _pub("person", {"detected": detected, "position": pos})
def publish_distance(d):              _pub("distance", {"distance_m": d})
def publish_motion(active):           _pub("motion", {"motion": active})
def publish_emergency(active):        _pub("emergency", {"emergency": active}, qos=1, retain=True)
