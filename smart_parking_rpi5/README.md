# 🚗 Edge AI Smart Parking Management & Slot Localization System (Raspberry Pi 5)

<p align="center">
  <b>100% ONNX Edge AI • Dual-Factor Face + License Plate Verification • 12-Slot Real-Time Localization • WebRTC/HTTPS Dashboard • Offline Vietnamese Voice</b>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Raspberry%20Pi%205%20(ARM64)-C51A4A?logo=raspberrypi&logoColor=white" alt="Raspberry Pi 5" />
  <img src="https://img.shields.io/badge/Inference-100%25%20ONNX%20Runtime-005CED?logo=onnx&logoColor=white" alt="ONNX Runtime" />
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/Web-Flask%20%2B%20WebRTC%20%2B%20HTTPS-111827?logo=flask&logoColor=white" alt="Flask WebRTC" />
  <img src="https://img.shields.io/badge/Database-SQLite%20WAL-003B57?logo=sqlite&logoColor=white" alt="SQLite WAL" />
</p>

---

## 📌 Overview

A complete **Edge AI Smart Parking Management & Vehicle Localization System** engineered to run natively on a single **Raspberry Pi 5** (Quad-Core Cortex-A76 @ 2.4 GHz) with **zero cloud dependency** — operating reliably in both **Online** and **Offline LAN** environments.

Instead of relying on RFID cards or per-slot ultrasonic sensors, the system combines **two pinned USB cameras** (`/dev/v4l/by-id/`) with **four pure ONNX Runtime deep learning models** to automate entry/exit security, real-time 12-slot localization (`A1–D3`), automatic fee calculation, offline Vietnamese voice announcements, a native `800×480` kiosk interface, and a role-based Web Dashboard.

---

## ✨ Key Features

- **🔐 Strict Dual-Factor Gate Verification (Plate + Face)**
  - **Check-in**: Runs InsightFace (`buffalo_sc`, 512D embedding) and ALPR (`LP_detector_nano_61.onnx` + `FastPlateOCR CCT-XS` with 5-frame early-exit voting) **in parallel** on separate CPU cores. Enforces **full-lot capacity blocking (12/12)** and **duplicate active plate blocking**.
  - **Check-out**: Requires an exact match on **both** License Plate and Driver Face (`Cosine Similarity ≥ 0.45`, **FAR = 0%**). Automatically computes parking duration & fee (VNĐ), captures an exit verification snapshot, and opens the exit barrier.
- **📍 Real-Time 12-Slot Localization & Auto-Recovery (`A1–D3`)**
  - Overhead **YOLOv8 ONNX + LightweightTracker** monitors 4 zones (`A–D`, 12 slots) with **4-corner perspective ROI calibration** (`select_roi.py`) to compensate for wide-angle fisheye distortion (**100% slot accuracy**).
  - Persists `slot_id` into **SQLite WAL** and automatically restores plate-to-vehicle bindings across application restarts or temporary camera occlusions.
- **🖥️ Native `800×480` Kiosk UI & 🔊 Offline Vietnamese Voice**
  - Designed 1:1 for a 5-inch `800×480` HDMI/DSI screen with a 4:3 distortion-free camera viewport, live zone stats, touch-friendly quick buttons, and a dedicated **3-state bottom status banner** (**Gray**: Ready, **Green**: Success, **Red**: Retry + error reason).
  - **25 pre-generated Vietnamese voice clips** (`assets/audio/*.wav`, 3.7 MB total) played asynchronously via PipeWire (`pw-play`) — 100% offline, zero AI CPU impact, including dynamic spoken slot guidance (*"Đã tìm thấy xe của bạn, đang đỗ tại ô A2, khu A"*).
- **🚧 Precision Microsecond SG90 Barrier Control (`lgpio.tx_servo`)**
  - Eliminates servo angle jumps and jitter using finite-cycle microsecond PWM (`500 µs` for `0°`, `1450 µs` for `90°`, `BARRIER_MOVE_TIME = 0.40s`) paired with hardware-debounced Entry/Exit push buttons.
- **🌐 Role-Based Web Dashboard (Online & Offline LAN)**
  - **Guest Portal (`/`)**: No login required. Face-scan **Find My Car** (supports multiple vehicles per driver) with a **pulsing 12-slot mini-map** and live estimated fee.
  - **Admin Console (`/admin`)**: Session-protected (`HTTP 401` enforced on all admin APIs). Low-latency **WebRTC UDP** live dual-camera streams (with lazy MJPEG fallback), double-click inline plate editing, manual exit approval, Entry/Exit snapshot viewer, remote barrier control, and graceful remote shutdown.
  - **Analytics & Reports (`/admin/reports`)**: Daily/hourly traffic charts, revenue KPIs, session filtering, and native **CSV (UTF-8 BOM)** & **Excel (`.xlsx`)** export.
  - **Local HTTPS & mDNS**: Self-signed Local Root CA (`/certs/ca.crt`) + `https://smartparking.local:5000` so mobile/PC browsers can access `getUserMedia` seamlessly on offline LANs.

---

## 🏗️ System Architecture

```mermaid
flowchart LR
    subgraph Inputs["Edge Inputs"]
        CAM1["Gate USB Cam\n(640×480 @ 15 FPS)"]
        CAM2["Overhead USB Cam\n(640×480 @ 30 FPS)"]
        BTN["2× Push Buttons\n(GPIO 23 / 24)"]
    end

    subgraph Pi5["Raspberry Pi 5 — Edge AI Core (100% ONNX Runtime)"]
        GATE["Async GateWorker\nYOLOv5 Nano LP + FastPlateOCR\nInsightFace buffalo_sc (4T)"]
        TRACK["VehicleTracker\nYOLOv8 ONNX + 4-Corner ROI\nSlot Auto-Restore"]
        DB[("SQLite WAL DB\n+ Auto-Cleanup Snapshots")]
        WEB["Flask + WebRTC UDP\nHTTPS Local CA + mDNS"]
    end

    subgraph Outputs["Local & Web Outputs"]
        SRV["2× SG90 Barriers\n(GPIO 5 / 6 • lgpio.tx_servo)"]
        GUI["5-inch 800×480 GUI\n(3-State Banner)"]
        SPK["USB Speaker\n(Offline VN Voice)"]
        CLIENTS["Web Clients (LAN)\nGuest Map / Admin / Excel"]
    end

    CAM1 --> GATE
    BTN --> GATE
    CAM2 --> TRACK
    GATE <--> DB
    TRACK <--> DB
    DB <--> WEB
    GATE --> SRV
    GATE --> SPK
    TRACK --> GUI
    GATE --> GUI
    WEB <--> CLIENTS
```

---

## 📊 Experimental Results & 15-Minute Soak Test (Raspberry Pi 5)

All subsystems were benchmarked directly on **Raspberry Pi 5 (Active Cooler)** including a continuous **15-minute Soak Test (60 samples, 15s interval)** running both USB cameras, YOLOv8 tracking, SQLite WAL, GPIO barriers, and HTTPS/mDNS simultaneously:

| Subsystem / Metric | Before Optimization | After Optimization (Final) | Result |
| :--- | :--- | :--- | :--- |
| **12-Slot Localization (`A1–D3`)** | Slight fisheye drift | **12 / 12 slots** (4-corner perspective ROI) | **100% Accurate** |
| **Dual-Factor Exit Security** | Basic check | Strict Plate + Face match (`Cosine ≥ 0.45`) | **FAR = 0%** |
| **ALPR Startup / 3-of-3 Early-Exit Vote** | `4.69 s` (PyTorch) / `~1.9 s` | **`0.14 s` (33× faster)** / **`838 ms`** | **>2× Faster** |
| **SG90 Servo Barrier (30 cycles)** | `gpiozero` (angle jump/jitter) | **`lgpio.tx_servo`** (`0.40s`, µs-exact) | **100% (30/30)** |
| **SQLite WAL & REST API** | Default SQLite / `0.54 ms` | **422 / 422 tx** • API avg **`0.44 ms`** | **100% (0% err)** |
| **Web Frame Sync (`update_frames`)** | `4–8 ms/frame` (eager JPEG) | **`0.0008 ms/frame`** (lazy JPEG cache) | **Zero Stall** |
| **15-Min Soak Test — Avg CPU** | `95.9%` (max `100%`) | **`72.8%`** (max `79.7%`) | **-23.1% CPU** |
| **15-Min Soak Test — System RAM / RSS** | `76.8%` / `1,166.6 MB` | **`54.0%`** / **`942.6 MB`** (flat `940–948 MB`) | **-224 MB, No Leak** |
| **15-Min Soak Test — Temp & Throttle** | `65.2°C` (2 min) | **`65.5°C` avg** (peak `67.8°C`) • **`0x0`** | **60/60 No Throttle** |
| **15-Min Soak Test — HTTPS `/api/parking`** | — | **60 / 60 `200 OK`** (avg `34.65 ms`) | **100% Uptime** |

---

## ⚙️ Hardware Requirements & GPIO Pinout

- **Compute**: Raspberry Pi 5 (4 GB / 8 GB RAM) + **Raspberry Pi Active Cooler**, Raspberry Pi OS 64-bit.
- **Cameras**: 2× USB Webcams (1× Overhead Tracking Cam, 1× Entry/Exit Gate Cam), pinned via `/dev/v4l/by-id/`.
- **Actuators & Controls**: 2× SG90 180° Servos (external 5V power supply with common GND), 2× NO/COM Push Buttons.
- **Display & Audio**: 5-inch `800×480` HDMI/DSI Screen + USB Speaker (PipeWire / ALSA).

| Component | Wire / Pin | BCM GPIO | Physical Pin | Function |
| :--- | :--- | :---: | :---: | :--- |
| **Entry Servo (SG90)** | Signal (Orange/Yellow) | **GPIO 5** | **Pin 29** | Entry barrier (`0°` closed / `90°` open) |
| **Exit Servo (SG90)** | Signal (Orange/Yellow) | **GPIO 6** | **Pin 31** | Exit barrier (`0°` closed / `90°` open) |
| **Entry Push Button** | NO terminal | **GPIO 23** | **Pin 16** | Trigger Check-in (debounced pull-up) |
| **Exit Push Button** | NO terminal | **GPIO 24** | **Pin 18** | Trigger Check-out (debounced pull-up) |
| **Servo & Button GND** | Brown / Black / COM | **GND** | **Pin 14, 20, 30, 34** | Ground return |
| **Common External 5V GND** | External 5V PSU GND | **GND** | **Pin 39** | **Required**: Shared ground with Pi 5 |

---

## 🚀 Quick Start & Installation

### Option 1: One-Click Automated Setup (Recommended)
```bash
git clone https://github.com/badat16/Pi5-edge-ai-smart-parking.git
cd Pi5-edge-ai-smart-parking
chmod +x setup_rpi5.sh
./setup_rpi5.sh
```

### Option 2: Manual Setup
```bash
sudo apt update && sudo apt install -y \
    python3-pip python3-venv python3-dev python3-opencv python3-gpiozero python3-lgpio \
    libgl1 libglib2.0-0 libcap-dev libssl-dev libffi-dev ffmpeg libopenblas-dev \
    v4l-utils avahi-daemon avahi-utils pipewire-audio-client-libraries git wget unzip

python3 -m venv .venv --system-site-packages
source .venv/bin/activate
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
python3 models/download_models.py
./setup_mdns_https.sh
```

---

## 🖥️ Usage

```bash
source .venv/bin/activate

# Full 800x480 Gate GUI + HTTPS/mDNS Web Dashboard + Offline Voice
python3 main_parking_system.py --https

# Headless mode (SSH / background server — Web Dashboard only)
python3 main_parking_system.py --headless --https

# Calibrate 4-corner perspective ROI for the 12 parking slots
python3 select_roi.py

# Regenerate or test offline Vietnamese voice clips
python3 -m core.voice_notifier --generate
python3 -m core.voice_notifier --test checkin_success
```

**Web Access (same Wi-Fi / LAN):**
- `https://smartparking.local:5000` (Guest Portal: `/` • Admin Console: `/admin` • Reports: `/admin/reports`)
- Default Admin credentials (configurable in `config.py`): `admin` / `1`
- Install the one-time Local Root CA from the sidebar (`Download Root CA` or `/certs/ca.crt`) to remove browser HTTPS warnings permanently across LAN IP changes.

**Local GUI Keyboard Shortcuts:**

| Key | Action |
| :---: | :--- |
| `I` / `R` | **Check-in** (Parallel Face + 5-Frame ALPR Voting) |
| `O` / `X` | **Check-out** (Dual Verification + Fee Calculation) |
| `F` / `S` | **Find My Car** (Face Scan + Spoken Slot Guidance) |
| `V` / `Tab` | Switch View (Gate Camera ↔ Tracking Camera) |
| `M` / `T` | Toggle Sidebar Menu / Toggle Fullscreen (`800×480`) |
| `W` | Live Swap Tracking ↔ Gate Camera |
| `1` / `2` / `C` | Manual Open Entry / Open Exit / Close All Barriers |
| `Q` / `ESC` | Graceful Shutdown |

### Auto-Start on Boot (`systemd` Service)
```bash
chmod +x deploy/install_service.sh
./deploy/install_service.sh --port 5000
journalctl -u smart-parking -f
```

---

## 📁 Project Structure

```text
Pi5-edge-ai-smart-parking/
├── config.py                     # Central config (Cameras, ONNX models, ROI, Fee, GUI 800x480, Voice, GPIO, Web)
├── main_parking_system.py        # Main orchestrator: Dual-Cam AI, 800x480 GUI, Voice, Barrier & Flask server
├── database.py                   # SQLite WAL manager (sessions, slot_id, fee_vnd, snapshots auto-cleanup)
├── select_roi.py                 # 4-corner perspective ROI calibration tool (fisheye compensation)
├── core/
│   ├── camera_stream.py          # Multi-threaded V4L2/Picamera2 reader with auto-reconnect
│   ├── face_engine.py            # InsightFace buffalo_sc (4-thread ONNX Runtime CPU)
│   ├── plate_engine.py           # YOLOv5 Nano LP ONNX + FastPlateOCR CCT-XS + early-exit voting
│   ├── vehicle_tracker.py        # YOLOv8 ONNX + LightweightTracker + 12-slot polygon occupancy
│   ├── barrier_controller.py     # Microsecond SG90 servo control (lgpio.tx_servo) + debounced buttons
│   ├── voice_notifier.py         # Non-blocking offline Vietnamese voice player (pw-play / ffplay / aplay)
│   └── mdns_service.py           # Zero-config LAN discovery (smartparking.local)
├── web/                          # Role-based Flask Dashboard (WebRTC UDP, MJPEG fallback, HTTPS, Excel export)
├── assets/audio/                 # 25 pre-generated offline Vietnamese WAV voice clips (3.7 MB)
├── models/                       # ONNX model weights & downloader
├── deploy/                       # systemd unit & one-click service installer
└── benchmark_tools/              # Subsystem & Soak Test benchmark suite
```

---

## 🙏 Acknowledgments

- **[InsightFace](https://github.com/deepinsight/insightface)** (`buffalo_sc` SCRFD + MobileFaceNet)
- **[FastPlateOCR](https://github.com/ankandrew/fast-plate-ocr)** (`cct-xs-v2-global-model` ONNX)
- **[Ultralytics YOLOv5 / YOLOv8](https://github.com/ultralytics/ultralytics)**
- **[ONNX Runtime](https://onnxruntime.ai/)** & **[aiortc](https://github.com/aiortc/aiortc)**
