import os, sys
from gpiozero import Device
from gpiozero.pins.mock import MockFactory, MockPWMPin

Device.pin_factory = MockFactory(pin_class=MockPWMPin)
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "robot")))


import motor_control as mc
from behaviour import decide

for name, fn in [
    ("stop", lambda: mc.stop()),
    ("forward(0.6)", lambda: mc.move_forward(0.6)),
    ("backward(0.5)", lambda: mc.move_backward(0.5)),
    ("turn_left(0.5)", lambda: mc.turn_left(0.5)),
    ("turn_right(0.5)", lambda: mc.turn_right(0.5)),
]:
    fn()
    in1, in2 = mc.left_motor.forward_device.value, mc.left_motor.backward_device.value
    ena = mc.left_motor.enable_device.value
    in3, in4 = mc.right_motor.forward_device.value, mc.right_motor.backward_device.value
    enb = mc.right_motor.enable_device.value
    print(f"{name:15s} | L: IN1={in1:.0f} IN2={in2:.0f} ENA={ena:.2f} | R: IN3={in3:.0f} IN4={in4:.0f} ENB={enb:.2f}")

print("Hysteresis check:", decide(2.1, "center"), "->", decide(1.85, "center"), "->", decide(1.65, "center"))
