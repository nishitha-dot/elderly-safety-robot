# IoT-Based Elderly Safety & Person-Following Robot

An autonomous, vision-guided assistive robot built on **Raspberry Pi 5** that tracks and follows an elderly user at a safe distance, monitors room activity, triggers instant local + cloud SOS alerts during emergencies, and streams live telemetry to a **Caregiver Web Dashboard** over **MQTT (Mosquitto)**.

---

## Key Features
- **Real-Time Person Tracking:** Uses OpenCV HOG (`320×240`) on a Logitech C270 HD webcam mounted on a 2-axis Pan-Tilt servo mechanism driven by Raspberry Pi 5 hardware PWM (`GPIO12`, `GPIO13`).
- **Safe-Distance Following with Hysteresis:** Maintains a `0.60 m – 2.00 m` comfort band (`1.70 m` hysteresis stop threshold) using an HC-SR04 ultrasonic sensor to eliminate motor chattering.
- **L298N Differential Drive:** Controls 4 DC geared BO motors via an **L298N Dual H-Bridge Motor Driver** with `1N4007` flyback protection across inductive loads.
- **Priority Emergency SOS Override:** Dedicated physical SOS button immediately halts all motors, activates a local buzzer + red LED alert, captures a timestamped webcam snapshot, logs to SQLite, and publishes a retained QoS-1 MQTT alert.
- **Offline-Capable Caregiver Dashboard:** Real-time browser dashboard (`dashboard/dashboard.html`) connected via Mosquitto WebSockets (`port 9001`).

---

## Repository Structure
- `robot/` — Raspberry Pi 5 runtime firmware (`config.py`, `motor_control.py`, `servo_control.py`, `person_tracker.py`, `ultrasonic.py`, `behaviour.py`, `mqtt_client.py`, `db.py`, `main.py`)
- `sim/` — Hardware-free mock-GPIO simulation (`logic_sim.py`)
- `dashboard/` — Live WebSocket Caregiver Dashboard (`dashboard.html`, `mqttws31.min.js`)
- `sample_events.csv` — Sample SQLite telemetry log output

---

## Hardware & BCM GPIO Pinout (L298N Setup)

| Peripheral | Signal / Pin | Raspberry Pi 5 BCM GPIO | Physical Pin | Notes |
| :--- | :--- | :---: | :---: | :--- |
| **L298N Motor Driver** | `IN1` / `IN2` | `GPIO20` / `GPIO21` | Pin 38 / 40 | Left motor pair direction |
| **L298N Motor Driver** | `ENA` (PWM) | `GPIO18` | Pin 12 | Left speed (remove ENA jumper) |
| **L298N Motor Driver** | `IN3` / `IN4` | `GPIO22` / `GPIO25` | Pin 15 / 22 | Right motor pair direction |
| **L298N Motor Driver** | `ENB` (PWM) | `GPIO19` | Pin 35 | Right speed (remove ENB jumper) |
| **Pan / Tilt Servos** | `PAN` / `TILT` | `GPIO12` / `GPIO13` | Pin 32 / 33 | Hardware PWM (`50 Hz`), external 5V rail |
| **HC-SR04 Ultrasonic** | `TRIG` / `ECHO` | `GPIO23` / `GPIO24` | Pin 16 / 18 | `ECHO` stepped down via `1kΩ / 2kΩ` divider |
| **HC-SR501 PIR Sensor** | `OUT` | `GPIO17` | Pin 11 | Room motion detection |
| **Emergency Button** | `SOS` | `GPIO27` | Pin 13 | Active-low with internal pull-up |
| **Active Buzzer** | `BUZZ` | `GPIO5` | Pin 29 | NPN transistor driver + `1N4007` flyback diode |
| **Status LEDs** | `G` / `Y` / `R` | `GPIO6` / `16` / `26` | Pin 31 / 36 / 37 | Via `330Ω` current-limiting resistors |

> **Important L298N Note:** Remove the `ENA`, `ENB`, and `5V-EN` jumpers on the L298N module. Supply `+5V` logic from Buck Converter A (`5.1 V`) and motor power (`VS`) from the `7.4 V` Li-ion battery pack with a common ground.

---

## Quick Start

### 1. Run Offline Logic Simulation (PC / WSL)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install gpiozero numpy matplotlib opencv-python paho-mqtt
python3 sim/logic_sim.py
```

### 2. Run on Raspberry Pi 5
1. Enable 2-channel hardware PWM in `/boot/firmware/config.txt` (`dtoverlay=pwm-2chan,pin=12,func=4,pin2=13,func2=4`) and reboot.
2. Start Mosquitto with TCP (`1883`) and WebSockets (`9001`) enabled.
3. Update `MQTT_BROKER` in `robot/config.py` and `BROKER_IP` in `dashboard/dashboard.html` to your Pi's IP address.
4. Launch the robot controller:
   ```bash
   python3 robot/main.py
   ```
5. Serve `dashboard/` (`python3 -m http.server 8000 --directory dashboard`) and open `http://<pi-ip>:8000/dashboard.html` in any browser.

---

## Team
- **Nishitha** & **Charu Haasa** — Computer Vision, Control Logic, MQTT & Caregiver Dashboard
- **Srihitha** & **Srinidhi** — Chassis Assembly, L298N Power Distribution & Sensor Integration
