import os
import time
import cv2
from gpiozero import Button, Buzzer, LED, MotionSensor

import motor_control as motor
from behaviour import decide
from ultrasonic import get_distance_m
from person_tracker import detect_person, track, search_sweep
from mqtt_client import (publish_status, publish_person, publish_distance,
                         publish_motion, publish_emergency)
import db
from config import (PIN_EMERGENCY, PIN_BUZZER, PIN_LED_GREEN, PIN_LED_YELLOW,
                    PIN_LED_RED, PIN_PIR, SEARCH_TIMEOUT_S, BATTERY_PLACEHOLDER,
                    ALERT_DIR)

emergency_btn = Button(PIN_EMERGENCY, pull_up=True, bounce_time=0.05)
pir = MotionSensor(PIN_PIR)
buzzer = Buzzer(PIN_BUZZER)
led_ok = LED(PIN_LED_GREEN)
led_warn = LED(PIN_LED_YELLOW)
led_err = LED(PIN_LED_RED)
os.makedirs(ALERT_DIR, exist_ok=True)

ACTIONS = {"forward": motor.move_forward, "backward": motor.move_backward,
           "left": motor.turn_left, "right": motor.turn_right}

def self_check(cap):
    ok_cam, _ = cap.read()
    d = get_distance_m()
    print(f"Self-check: camera={'OK' if ok_cam else 'FAIL'}, distance={d} m")
    return ok_cam

def emergency_mode(cap):
    motor.stop()
    buzzer.on()
    led_ok.off()
    led_err.blink()
    ok, frame = cap.read()
    if ok:
        cv2.imwrite(f"{ALERT_DIR}/emergency_{int(time.time())}.jpg", frame)
    publish_emergency(True)
    db.log("emergency", "pressed")
    print("EMERGENCY - release the button to reset")
    emergency_btn.wait_for_release()
    time.sleep(0.5)
    buzzer.off()
    led_err.off()
    led_ok.on()
    publish_emergency(False)
    db.log("emergency", "cleared")

cap = cv2.VideoCapture(0)
if not self_check(cap):
    led_err.blink()
    raise SystemExit("Camera not found")
led_ok.on()
last_seen = time.time()
last_pir = False

try:
    while True:
        if emergency_btn.is_pressed:
            emergency_mode(cap)
            continue

        motion = pir.motion_detected
        if motion != last_pir:
            publish_motion(motion)
            db.log("motion", motion)
            last_pir = motion

        ok, frame = cap.read()
        if not ok:
            continue

        found, cx, cy, fw, fh = detect_person(frame)
        distance = get_distance_m()
        publish_distance(distance)

        if not found:
            led_warn.on()
            publish_person(False, "none")
            search_sweep()
            if time.time() - last_seen > SEARCH_TIMEOUT_S:
                motor.stop()
                db.log("person", "not found")
            time.sleep(0.05)
            continue

        led_warn.off()
        last_seen = time.time()
        position = track(cx, cy, fw, fh)
        publish_person(True, position)

        action, speed = decide(distance, position)
        if action == "stop":
            motor.stop()
        else:
            ACTIONS[action](speed)

        publish_status(action, BATTERY_PLACEHOLDER)
        db.log("distance", distance)
        time.sleep(0.05)

except KeyboardInterrupt:
    pass
finally:
    motor.standby_off()
    buzzer.off()
cap.release()
