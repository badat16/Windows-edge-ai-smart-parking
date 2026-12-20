# 🚗 Smart Parking Management & Vehicle Localization System (Windows Edition)

<p align="center">
  <b>100% ONNX Runtime • Dual-Factor Face + License Plate Verification • 12-Slot Real-Time Localization • WebRTC/HTTPS Dashboard • Offline Vietnamese Voice (<code>winsound</code>)</b>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Windows%2010%20%2F%2011-0078D6?logo=windows&logoColor=white" alt="Windows" />
  <img src="https://img.shields.io/badge/Inference-100%25%20ONNX%20Runtime-005CED?logo=onnx&logoColor=white" alt="ONNX Runtime" />
  <img src="https://img.shields.io/badge/Python-3.11%20--%203.12-3776AB?logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/Web-Flask%20%2B%20WebRTC%20%2B%20HTTPS-111827?logo=flask&logoColor=white" alt="Flask WebRTC" />
  <img src="https://img.shields.io/badge/Database-SQLite%20WAL-003B57?logo=sqlite&logoColor=white" alt="SQLite WAL" />
  <img src="https://img.shields.io/badge/License-MIT-green" alt="MIT License" />
</p>

> 💡 **Looking for the Raspberry Pi 5 hardware edition (GPIO Servos + Push Buttons + PipeWire)?** See the companion repository: **[Pi5-edge-ai-smart-parking](https://github.com/badat16/Pi5-edge-ai-smart-parking)**

---

## 📌 Overview

This is the **Windows Desktop (PC / Laptop) Edition** of the **Edge AI Smart Parking Management & Vehicle Localization System**, powered by **100% ONNX Runtime** — running fully offline on a local PC or LAN with zero cloud dependency and no external GPIO hardware required.

Instead of relying on RFID cards or per-slot ultrasonic sensors, the system combines **two USB webcams** (or a single shared webcam / local video file for quick demos) with **four ONNX Runtime deep learning models** to automate the entire parking workflow:
- Strict **two-factor gate verification** (**License Plate + Driver Face**).
- Real-time vehicle localization across **12 parking slots (`A1–D3`)** and face-based **Find My Car**.
- Automatic parking fee calculation (VNĐ), simulated barrier control, offline Vietnamese voice announcements via native Windows **`winsound`**, and a role-based **Web Dashboard (Flask + WebRTC UDP)**.

---

## ✨ Key Features

- **🔐 Strict Dual-Factor Gate Verification (Plate + Face)**
  - **Check-in**: Runs **InsightFace (`buffalo_sc`, 512-D embedding)** and **ALPR (`LP_detector_nano_61.onnx` + `FastPlateOCR CCT-XS` with 5-frame early-exit voting)** in parallel. Automatically enforces **full-lot capacity blocking (12/12)** and **duplicate active plate blocking**.
  - **Check-out**: Requires an exact match on **both** License Plate and Driver Face (`Cosine Similarity ≥ 0.45`, **FAR = 0%**). Automatically calculates parking duration & fee (VNĐ), saves an exit verification snapshot, and triggers the simulated exit barrier.
- **📍 Real-Time 12-Slot Localization & Auto-Recovery (`A1–D3`)**
  - Overhead **YOLOv8 ONNX (`best.onnx`) + LightweightTracker** monitors 4 zones (`A–D`, 12 slots) with **4-corner perspective ROI calibration** (`select_roi.py`) to compensate for wide-angle lens distortion (**100% slot accuracy**).
  - Persists `slot_id` in **SQLite WAL** and automatically restores plate-to-vehicle bindings across restarts or temporary occlusions.
- **🖥️ Desktop GUI & 🔊 Offline Vietnamese Voice (`winsound`)**
  - Resizable unified OpenCV interface (press `T` to toggle Fullscreen) with live zone statistics, touch/mouse-friendly controls, and a **3-state bottom status banner** (**Gray**: Ready, **Green**: Success, **Red**: Retry + error reason).
  - **25 pre-generated Vietnamese voice clips** (`assets/audio/*.wav`, 3.7 MB total) played asynchronously via Python's built-in Windows `winsound` module — zero external audio players required, including dynamic spoken slot guidance (*"Đã tìm thấy xe của bạn, đang đỗ tại ô A2, khu A"*).
- **🌐 Role-Based Web Dashboard (Flask + WebRTC UDP)**
  - **Guest Portal (`/`)**: No login required. Face-scan **Find My Car** (supports multiple vehicles per driver) with a **pulsing 12-slot mini-map** and live estimated fee.
  - **Admin Console (`/admin`)**: Session-protected (`HTTP 401` enforced on all admin APIs). Ultra-low-latency **WebRTC UDP** dual-camera streams (with lazy MJPEG fallback), inline plate editing, manual exit approval, Entry/Exit snapshot viewer, and remote barrier control.
  - **Analytics & Reports (`/admin/reports`)**: Daily/hourly traffic charts, revenue KPIs, session filtering, and native **CSV (UTF-8 BOM)** & **Excel (`.xlsx`)** export.

---

## 🏗️ System Architecture

```mermaid
flowchart LR
    subgraph Inputs["Windows Inputs"]
        CAM1["Gate Webcam\n(DirectShow / MSMF)"]
        CAM2["Overhead Webcam / Video\n(DirectShow / MSMF / MP4)"]
        KEYS["Keyboard Hotkeys\n(I / O / F / T / Q)"]
    end

    subgraph Core["Windows AI Core (100% ONNX Runtime)"]
        GATE["Async GateWorker\nLP_detector_nano_61.onnx + FastPlateOCR\nInsightFace buffalo_sc"]
        TRACK["VehicleTracker\nYOLOv8 best.onnx + 4-Corner ROI\nSlot Auto-Restore"]
        DB[("SQLite WAL DB\n+ Auto-Cleanup Snapshots")]
        WEB["Flask + WebRTC UDP\nLocal HTTPS + mDNS"]
    end

    subgraph Outputs["Outputs"]
        SIM["Barrier Simulation\n(Auto-Close 5s)"]
        GUI["OpenCV GUI Window\n(3-State Status Banner)"]
        SPK["Windows Audio\n(winsound — 25 VN Clips)"]
        CLIENTS["Web Clients (LAN)\nGuest Map / Admin / Reports"]
    end

    CAM1 --> GATE
    KEYS --> GATE
    CAM2 --> TRACK
    GATE <--> DB
    TRACK <--> DB
    DB <--> WEB
    GATE --> SIM
    GATE --> SPK
    TRACK --> GUI
    GATE --> GUI
    WEB <--> CLIENTS
```

---

## 📁 Project Structure

```text
.
├── main_parking_system.py       # Main dual-camera application (AI, GUI, Barrier Sim & Web Dashboard)
├── config.py                    # Windows configuration (camera indices, ONNX threads, 12-slot ROI, tariffs)
├── database.py                  # SQLite WAL manager, check-in/out sessions, fee billing & snapshot cleanup
├── requirements.txt             # Windows Python dependencies (zero Linux/GPIO dependencies)
├── setup_windows.ps1            # One-click automated Windows setup script (PowerShell)
├── run_windows.ps1              # Quick Windows launcher script (PowerShell)
├── select_roi.py                # Interactive 4-corner ROI calibration tool for 12 slots & crossing line
├── generate_roi_preview.py      # Render preview image of configured ROI zones
├── demo_plate.py                # Standalone ALPR demo (ONNX plate detector + OCR)
├── demo_fast_alpr.py            # FastPlateOCR benchmark demo
├── demo_face.py                 # Standalone driver face recognition demo (InsightFace buffalo_sc)
├── demo_tracking.py             # Standalone vehicle tracking & 12-slot occupancy demo
├── test_camera.py               # Windows webcam diagnostic utility
├── core/
│   ├── camera_stream.py         # Multi-threaded DirectShow/MSMF camera manager with auto-reconnect
│   ├── plate_engine.py          # ALPR engine (LP_detector_nano_61.onnx + FastPlateOCR ONNX)
│   ├── face_engine.py           # Face recognition engine (InsightFace buffalo_sc ONNX)
│   ├── vehicle_tracker.py       # Overhead vehicle tracker (YOLOv8 best.onnx + LightweightTracker)
│   ├── barrier_controller.py    # Simulated entry/exit barrier controller (auto-close after 5s)
│   ├── voice_notifier.py        # Asynchronous offline Vietnamese voice announcer via winsound
│   ├── mdns_service.py          # Local mDNS discovery (smartparking.local via Zeroconf)
│   └── utils_rotate.py          # License plate deskew preprocessing utilities
├── web/
│   ├── app.py                   # Flask server, REST API, authentication & MJPEG/WebRTC sync
│   ├── webrtc.py                # Low-latency WebRTC UDP video streaming (aiortc)
│   ├── export_utils.py          # CSV (UTF-8 BOM) & Excel (.xlsx) report exporter
│   ├── templates/               # Guest, Admin, Login & Reports HTML templates
│   └── static/                  # Dashboard CSS & JavaScript assets
├── models/
│   ├── best.onnx                # YOLOv8 ONNX vehicle detection & tracking model
│   ├── LP_detector_nano_61.onnx # YOLOv5n ONNX Vietnamese license plate detector
│   └── download_models.py       # Model verification & InsightFace auto-downloader
├── assets/audio/                # 25 offline Vietnamese voice announcement clips (.wav)
├── benchmark_tools/             # Subsystem benchmark suite (ALPR, Face, Slots, Database)
├── test_images/                 # Sample images for quick testing
└── LICENSE                      # MIT License
```

---

## 🚀 Quick Start (Windows)

**Prerequisites:** Windows 10 / 11 (64-bit), Python **3.11** or **3.12**, and at least 1 USB Webcam (or a local test video).

### Step 1: Clone & One-Click Automated Setup
```powershell
git clone https://github.com/badat16/Windows-edge-ai-smart-parking.git
cd Windows-edge-ai-smart-parking

# Option A: Standard CPU setup (works on any Windows PC)
.\setup_windows.ps1

# Option B: GPU acceleration via DirectML (AMD Radeon, Intel Arc/iGPU, NVIDIA)
.\setup_windows.ps1 -Gpu directml

# Option C: GPU acceleration via NVIDIA CUDA
.\setup_windows.ps1 -Gpu cuda
```

### Step 2: Launch the System
```powershell
# Default dual-webcam mode (auto-selects CUDA -> DirectML -> CPU)
.\run_windows.ps1

# Explicitly force GPU or CPU inference
.\run_windows.ps1 --device gpu
.\run_windows.ps1 --device cpu

# Single-webcam mode (share Camera 0 for both Tracking & Gate)
.\run_windows.ps1 --cam-tracking 0 --cam-gate 0

# Test with a local video file for overhead tracking + Webcam 0 for gate
.\run_windows.ps1 --cam-tracking path\to\video.mp4 --cam-gate 0

# Headless mode (Web Dashboard only, no OpenCV GUI window)
.\run_windows.ps1 --headless --web-port 5000
```

### Standalone Demos
```powershell
.\.venv\Scripts\Activate.ps1
python demo_plate.py --image test_images\bien_so.jpg   # Test ALPR on a sample image
python demo_face.py                                    # Test face recognition via webcam
python demo_tracking.py --source 0                     # Test vehicle tracking & 12-slot ROI
python select_roi.py                                   # Recalibrate 12-slot ROI coordinates
```

---

## 🎮 Keyboard Shortcuts & Web Dashboard

| Key / URL | Action |
| :--- | :--- |
| **`I`** | Trigger **Check-in** (scan Plate + Face + open simulated entry barrier) |
| **`O`** | Trigger **Check-out** (verify Plate + Face + calculate fee + open simulated exit barrier) |
| **`F`** | **Find My Car** (scan driver face to locate parked slot & play voice guidance) |
| **`T`** | Toggle **Windowed / Fullscreen** mode |
| **`Q`** | Graceful shutdown (releases cameras & closes SQLite WAL cleanly) |
| `http://localhost:5000/` | **Guest Portal** — Find My Car & live parking availability map |
| `http://localhost:5000/admin` | **Admin Console** — Default credentials: `admin` / `1` (configurable in `config.py`) |
| `http://localhost:5000/admin/reports` | **Analytics & Reports** — Traffic charts, revenue KPIs, CSV / Excel export |

---

## 📄 License

This project is licensed under the **MIT License** — see [LICENSE](LICENSE) for details.
