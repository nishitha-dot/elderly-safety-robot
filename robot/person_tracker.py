import cv2
from servo_control import Servo
from config import PIN_SERVO_PAN, PIN_SERVO_TILT, PAN_DEADBAND_DEG, PAN_INVERT

pan_servo = Servo(PIN_SERVO_PAN)
tilt_servo = Servo(PIN_SERVO_TILT)

hog = cv2.HOGDescriptor()
hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())

pan_angle, tilt_angle = 0, 0
_sweep_dir = 1
SIGN = -1 if PAN_INVERT else 1

def detect_person(frame):
    frame = cv2.resize(frame, (320, 240))
    boxes, weights = hog.detectMultiScale(frame, winStride=(8, 8))
    if len(boxes) == 0:
        return False, None, None, 320, 240
    x, y, w, h = boxes[weights.argmax()]
    return True, x + w // 2, y + h // 2, 320, 240

def track(cx, cy, frame_w, frame_h):
    global pan_angle, tilt_angle
    err_x = cx - frame_w // 2
    err_y = cy - frame_h // 2

    if abs(err_x) > 20:
        pan_angle += SIGN * (3 if err_x > 0 else -3)
        pan_angle = max(-90, min(90, pan_angle))
        pan_servo.set_angle(pan_angle)
    if abs(err_y) > 20:
        tilt_angle += (3 if err_y > 0 else -3)
        tilt_angle = max(-45, min(45, tilt_angle))
        tilt_servo.set_angle(tilt_angle)

    body_angle = SIGN * pan_angle
    if body_angle < -PAN_DEADBAND_DEG:
        return "left"
    if body_angle > PAN_DEADBAND_DEG:
        return "right"
    return "center"

def search_sweep():
    global pan_angle, _sweep_dir
    pan_angle += 5 * _sweep_dir
    if abs(pan_angle) >= 60:
        _sweep_dir *= -1
    pan_servo.set_angle(pan_angle)
