from gpiozero import Motor
from config import (PIN_IN1, PIN_IN2, PIN_ENA, PIN_IN3, PIN_IN4, PIN_ENB,
                    MOTOR_PWM_HZ, MAX_DUTY)

left_motor  = Motor(forward=PIN_IN1, backward=PIN_IN2, enable=PIN_ENA, pwm=True)
right_motor = Motor(forward=PIN_IN3, backward=PIN_IN4, enable=PIN_ENB, pwm=True)

for _m in (left_motor, right_motor):
    _m.forward_device.frequency = MOTOR_PWM_HZ
    _m.backward_device.frequency = MOTOR_PWM_HZ


def _cap(speed: float) -> float:
    return max(0.0, min(MAX_DUTY, speed))

def stop():
    left_motor.stop()
    right_motor.stop()

def move_forward(speed=0.6):
    s = _cap(speed)
    left_motor.forward(s)
    right_motor.forward(s)

def move_backward(speed=0.5):
    s = _cap(speed)
    left_motor.backward(s)
    right_motor.backward(s)

def turn_left(speed=0.5):
    s = _cap(speed)
    left_motor.forward(s * 0.4)
    right_motor.forward(s)

def turn_right(speed=0.5):
    s = _cap(speed)
    left_motor.forward(s)
    right_motor.forward(s * 0.4)

def standby_off():
    stop()
