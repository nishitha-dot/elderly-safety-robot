from config import PIN_SERVO_PAN, PIN_SERVO_TILT

try:
    from rpi_hardware_pwm import HardwarePWM
    _HW = True
except ImportError:
    _HW = False
    from gpiozero import AngularServo

def _angle_to_duty(angle):
    angle = max(-90, min(90, angle))
    pulse_ms = 0.5 + (angle + 90) / 180 * 2.0
    return pulse_ms / 20.0 * 100.0

class Servo:
    def __init__(self, gpio_pin):
        self.angle = 0
        if _HW:
            channel = {PIN_SERVO_PAN: 0, PIN_SERVO_TILT: 1}[gpio_pin]
            self._pwm = HardwarePWM(pwm_channel=channel, hz=50, chip=2)
            self._pwm.start(_angle_to_duty(0))
        else:
            self._servo = AngularServo(gpio_pin, min_angle=-90, max_angle=90,
                                       min_pulse_width=0.0005,
                                       max_pulse_width=0.0025)

    def set_angle(self, angle):
        self.angle = max(-90, min(90, angle))
        if _HW:
            self._pwm.change_duty_cycle(_angle_to_duty(self.angle))
        else:
            self._servo.angle = self.angle

    def off(self):
        if _HW:
            self._pwm.stop()
        else:
            self._servo.detach()
