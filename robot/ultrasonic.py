from gpiozero import DistanceSensor
from config import PIN_TRIG, PIN_ECHO

sensor = DistanceSensor(echo=PIN_ECHO, trigger=PIN_TRIG, max_distance=4.0)

def get_distance_m() -> float:
    return round(sensor.distance, 2)
