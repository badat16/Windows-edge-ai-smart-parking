# 🚗 Smart Parking Management & Vehicle Localization System Using Face and License Plate Recognition

<p align="center">
  <b>Hệ thống Quản lý Bãi đỗ xe Thông minh & Định vị Phương tiện sử dụng Nhận diện Khuôn mặt và Biển số xe</b><br/>
  <sub>100% ONNX Edge AI • Dual-Factor Face + License Plate Verification • 12-Slot Real-Time Localization • WebRTC/HTTPS Dashboard • Offline Vietnamese Voice • Cross-Platform (Windows & Raspberry Pi 5)</sub>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Windows%20%7C%20Raspberry%20Pi%205-0078D6?logo=windows&logoColor=white" alt="Cross-Platform" />
  <img src="https://img.shields.io/badge/Inference-100%25%20ONNX%20Runtime-005CED?logo=onnx&logoColor=white" alt="ONNX Runtime" />
  <img src="https://img.shields.io/badge/Python-3.11%20--%203.12-3776AB?logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/Web-Flask%20%2B%20WebRTC%20%2B%20HTTPS-111827?logo=flask&logoColor=white" alt="Flask WebRTC" />
  <img src="https://img.shields.io/badge/Database-SQLite%20WAL-003B57?logo=sqlite&logoColor=white" alt="SQLite WAL" />
  <img src="https://img.shields.io/badge/License-MIT-green" alt="MIT License" />
</p>

---

## 📌 Tổng quan (Overview)

**Smart Parking Management & Vehicle Localization System** là hệ thống quản lý bãi đỗ xe thông minh chạy hoàn toàn tại biên (**Edge AI — 100% ONNX Runtime**, không phụ thuộc đám mây), hoạt động ổn định trong cả môi trường **Online** lẫn **Offline LAN**, hỗ trợ triển khai đồng thời trên **Raspberry Pi 5 (ARM64)** và **Windows (PC/Laptop)**.

Thay vì sử dụng thẻ từ RFID hay cảm biến siêu âm cho từng ô đỗ, hệ thống kết hợp **2 camera USB** (1 camera cổng vào/ra + 1 camera toàn cảnh trên cao) cùng **4 mô hình học sâu ONNX Runtime** để tự động hóa toàn bộ quy trình:
- Xác thực vào/ra 2 lớp (**Biển số xe + Khuôn mặt tài xế**).
- Định vị vị trí đỗ theo thời gian thực trên **12 ô đỗ (`A1–D3`)** và tính năng **Tìm xe bằng khuôn mặt (Find My Car)**.
- Tính phí gửi xe tự động (VNĐ), phát thông báo giọng nói tiếng Việt offline, điều khiển barrier servo SG90 (hoặc chế độ mô phỏng trên Windows), và quản trị qua **Web Dashboard (Flask + WebRTC UDP + HTTPS/mDNS)**.

---

## ✨ Tính năng nổi bật (Key Features)

- **🔐 Xác thực cổng vào/ra 2 lớp (Dual-Factor Gate Verification)**
  - **Check-in:** Chạy song song **InsightFace (`buffalo_sc`, embedding 512 chiều)** và **ALPR (`LP_detector_nano_61.onnx` + `FastPlateOCR CCT-XS` với bỏ phiếu 5 khung hình early-exit)**. Tự động chặn khi bãi đầy (`12/12`) hoặc biển số đang có phiên gửi hoạt động.
  - **Check-out:** Bắt buộc khớp đồng thời **Biển số xe** và **Khuôn mặt tài xế** (`Cosine Similarity ≥ 0.45`, **FAR = 0%**). Tự động tính thời gian gửi, cước phí VNĐ, lưu ảnh snapshot đối soát và mở barrier ra.
- **📍 Định vị 12 ô đỗ thời gian thực & Tự khôi phục (`A1–D3`)**
  - Camera toàn cảnh sử dụng **YOLOv8 ONNX (`best.onnx`) + LightweightTracker** giám sát 4 khu (`A, B, C, D` — 12 ô đỗ) với công cụ hiệu chuẩn vùng ROI 4 góc (`select_roi.py`) chống méo góc rộng (**độ chính xác 12/12 ô = 100%**).
  - Lưu trữ `slot_id` vào **SQLite WAL** và tự động khôi phục liên kết biển số ↔ xe khi khởi động lại hoặc bị che khuất tạm thời.
- **🖥️ Giao diện Kiosk & 🔊 Giọng nói tiếng Việt Offline**
  - Giao diện hợp nhất chuẩn `800×480` (chạy fullscreen trên màn hình 5-inch Pi 5, hoặc chế độ cửa sổ có thể kéo giãn trên Windows — nhấn `T` để chuyển đổi) với thanh trạng thái 3 màu (**Xám**: Sẵn sàng, **Xanh**: Thành công, **Đỏ**: Lỗi/Thử lại).
  - **25 file giọng nói tiếng Việt** tạo sẵn (`assets/audio/*.wav`, tổng 3.7 MB), phát bất đồng bộ qua **`winsound`** (Windows) hoặc **PipeWire `pw-play` / `ffplay` / `aplay`** (Linux/Pi 5), hỗ trợ ghép câu chỉ dẫn vị trí đỗ (*"Đã tìm thấy xe của bạn, đang đỗ tại ô A2, khu A"*).
- **🚧 Điều khiển Barrier SG90 chính xác micro-giây & Mô phỏng trên Windows**
  - Trên Raspberry Pi 5: dùng `lgpio.tx_servo` (`500 µs` cho `0°`, `1450 µs` cho `90°`, `BARRIER_MOVE_TIME = 0.40s`) kết hợp nút nhấn vật lý chống dội.
  - Trên Windows: tự động chuyển sang **Simulation Mode** (điều khiển qua phím tắt hoặc Web Dashboard mà không cần phần cứng GPIO).
- **🌐 Web Dashboard phân quyền (Online & Offline LAN)**
  - **Cổng Khách hàng (`/`):** Không cần đăng nhập. Quét khuôn mặt **Tìm xe của tôi (Find My Car)**, hiển thị bản đồ 12 ô nhấp nháy vị trí xe và cước phí tạm tính.
  - **Trang Quản trị (`/admin`):** Bảo vệ đăng nhập session (`HTTP 401` cho toàn bộ Admin API). Xem trực tiếp 2 camera độ trễ thấp bằng **WebRTC UDP** (tự fallback MJPEG), sửa biển số trực tiếp, duyệt ra thủ công, xem ảnh snapshot Vào/Ra, điều khiển barrier từ xa và tắt hệ thống an toàn.
  - **Báo cáo & Thống kê (`/admin/reports`):** Biểu đồ lưu lượng theo ngày/giờ, doanh thu, lọc lịch sử phiên và xuất file **CSV (UTF-8 BOM)** / **Excel (`.xlsx`)**.
  - **Local HTTPS & mDNS:** Hỗ trợ tự cấp chứng chỉ Local Root CA và tên miền nội bộ `https://smartparking.local:5000`.

---

## 🏗️ Kiến trúc Hệ thống (System Architecture)

```mermaid
flowchart LR
    subgraph Inputs["Edge Inputs"]
        CAM1["Gate USB Cam\n(640×480 @ 15 FPS)"]
        CAM2["Overhead USB Cam\n(640×480 @ 30 FPS)"]
        BTN["2× Push Buttons / Hotkeys\n(GPIO 23, 24 or Keyboard)"]
    end

    subgraph Core["Edge AI Core (100% ONNX Runtime — Windows & Raspberry Pi 5)"]
        GATE["Async GateWorker\nLP_detector_nano_61.onnx + FastPlateOCR\nInsightFace buffalo_sc"]
        TRACK["VehicleTracker\nYOLOv8 best.onnx + 4-Corner ROI\nSlot Auto-Restore"]
        DB[("SQLite WAL DB\n+ Auto-Cleanup Snapshots")]
        WEB["Flask + WebRTC UDP\nHTTPS Local CA + mDNS"]
    end

    subgraph Outputs["Local & Web Outputs"]
        SRV["2× SG90 Barriers\n(Pi 5 GPIO / Win Sim)"]
        GUI["Unified GUI Window\n(800×480 3-State Banner)"]
        SPK["Speaker Output\n(winsound / PipeWire)"]
        CLIENTS["Web Clients (LAN)\nGuest Map / Admin / Reports"]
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

## 📁 Cấu trúc Dự án (Project Structure)

```text
.
├── main_parking_system.py       # Ứng dụng chính tích hợp Dual-Camera, AI, GUI & Web Dashboard
├── config.py                    # Cấu hình cross-platform (Windows & Raspberry Pi 5), ROI 12 ô, cước phí
├── database.py                  # Lớp quản lý SQLite WAL, session vào/ra, tính phí & dọn snapshot tự động
├── requirements.txt             # Thư viện Python (tương thích Windows & Linux/ARM64)
├── run_windows.ps1              # Script khởi chạy nhanh 1 lệnh trên Windows (PowerShell)
├── launch_app.sh                # Script khởi chạy ứng dụng trên Raspberry Pi 5
├── setup_rpi5.sh                # Script cài đặt tự động trên Raspberry Pi 5
├── setup_mdns_https.sh          # Script cấu hình mDNS & HTTPS Local CA trên Raspberry Pi 5
├── select_roi.py                # Công cụ chọn tọa độ 4 góc ROI cho 12 ô đỗ và vạch cắt ngang
├── generate_roi_preview.py      # Xuất ảnh kiểm tra vùng ROI đã cấu hình
├── demo_plate.py                # Demo nhận diện biển số (ALPR ONNX)
├── demo_fast_alpr.py            # Demo benchmark FastPlateOCR
├── demo_face.py                 # Demo nhận diện khuôn mặt (InsightFace buffalo_sc)
├── demo_tracking.py             # Demo phát hiện & theo dõi xe + trạng thái 12 ô đỗ
├── test_camera.py               # Công cụ kiểm tra camera USB
├── test_barrier_hardware.py     # Công cụ kiểm tra servo SG90 & nút nhấn trên Pi 5
├── core/
│   ├── camera_stream.py         # Quản lý luồng camera đa luồng (DSHOW/MSMF trên Windows, V4L2/Picamera2 trên Pi)
│   ├── plate_engine.py          # Engine ALPR (LP_detector_nano_61.onnx + FastPlateOCR ONNX)
│   ├── face_engine.py           # Engine nhận diện khuôn mặt (InsightFace buffalo_sc ONNX)
│   ├── vehicle_tracker.py       # Theo dõi phương tiện (YOLOv8 best.onnx + LightweightTracker)
│   ├── barrier_controller.py    # Điều khiển 2 servo SG90 & nút nhấn (tự động Simulation trên Windows)
│   ├── voice_notifier.py        # Phát thông báo giọng nói tiếng Việt (winsound trên Windows, PipeWire/ALSA trên Pi)
│   ├── mdns_service.py          # Quảng bá tên miền nội bộ smartparking.local (Zeroconf / Avahi)
│   └── utils_rotate.py          # Tiền xử lý xoay thẳng ảnh biển số (deskew)
├── web/
│   ├── app.py                   # Flask Web Server, REST API, Auth & MJPEG/WebRTC sync
│   ├── webrtc.py                # Truyền phát video WebRTC UDP độ trễ thấp (aiortc)
│   ├── export_utils.py          # Xuất báo cáo CSV (UTF-8 BOM) & Excel (.xlsx)
│   ├── templates/               # Giao diện Guest, Admin, Login, Reports
│   └── static/                  # CSS & JS cho Web Dashboard
├── models/
│   ├── best.onnx                # Model YOLOv8 ONNX phát hiện & theo dõi xe
│   ├── LP_detector_nano_61.onnx # Model YOLOv5n ONNX phát hiện biển số xe Việt Nam
│   └── download_models.py       # Script kiểm tra & tải tự động model InsightFace/ONNX
├── assets/audio/                # 25 file âm thanh thông báo tiếng Việt (.wav, 100% offline)
├── deploy/                      # File cấu hình systemd service & desktop shortcut cho Pi 5
├── benchmark_tools/             # Bộ công cụ kiểm thử hiệu năng các phân hệ (ALPR, Face, Slot, DB, Barrier)
├── test_images/                 # Ảnh mẫu kiểm thử nhanh
└── LICENSE                      # Giấy phép MIT
```

---

## 📊 Kết quả Thực nghiệm & Soak Test 15 phút (Raspberry Pi 5)

Toàn bộ các phân hệ đã được đo kiểm trực tiếp trên **Raspberry Pi 5 (Active Cooler)** bao gồm bài kiểm tra chịu tải liên tục **15 phút (60 mẫu, mỗi 15 giây)** khi chạy đồng thời 2 camera USB, YOLOv8 tracking, SQLite WAL, barrier GPIO và HTTPS/mDNS:

| Phân hệ / Chỉ số | Trước tối ưu | Sau tối ưu (Bản cuối) | Đánh giá |
| :--- | :--- | :--- | :--- |
| **Định vị 12 ô đỗ (`A1–D3`)** | Lệch nhẹ do góc rộng | **12 / 12 ô** (ROI 4 góc phối cảnh) | **Chính xác 100%** |
| **An ninh xác thực ra bãi** | Kiểm tra cơ bản | Khớp Biển số + Khuôn mặt (`Cosine ≥ 0.45`) | **FAR = 0%** |
| **Khởi động ALPR / Vote 3-of-3** | `4.69 s` (PyTorch) / `~1.9 s` | **`0.14 s` (nhanh 33×)** / **`838 ms`** | **Nhanh hơn >2×** |
| **Barrier SG90 (30 chu kỳ)** | `gpiozero` (nhảy góc/rung) | **`lgpio.tx_servo`** (`0.40s`, chuẩn µs) | **100% (30/30)** |
| **SQLite WAL & REST API** | SQLite mặc định / `0.54 ms` | **422 / 422 tx** • API TB **`0.44 ms`** | **0% lỗi** |
| **Đồng bộ khung hình Web** | `4–8 ms/frame` (eager JPEG) | **`0.0008 ms/frame`** (lazy JPEG cache) | **Không nghẽn** |
| **Soak Test 15p — CPU trung bình** | `95.9%` (đỉnh `100%`) | **`72.8%`** (đỉnh `79.7%`) | **Giảm 23.1% CPU** |
| **Soak Test 15p — RAM / RSS** | `76.8%` / `1,166.6 MB` | **`54.0%`** / **`942.6 MB`** (ổn định `940–948 MB`) | **-224 MB, không leak** |
| **Soak Test 15p — Nhiệt độ & Throttle** | `65.2°C` (2 phút) | **`65.5°C` TB** (đỉnh `67.8°C`) • **`0x0`** | **60/60 không throttle** |
| **Soak Test 15p — HTTPS `/api/parking`** | — | **60 / 60 `200 OK`** (TB `34.65 ms`) | **100% Uptime** |

---

## 🚀 Hướng dẫn Cài đặt & Chạy (Quick Start)

### 🪟 Cách 1: Chạy trên Windows (PC / Laptop)

**1. Clone repo & tạo môi trường Python (khuyến nghị Python 3.11 hoặc 3.12):**
```powershell
git clone https://github.com/badat16/Smart-Parking-Management-And-Vehicle-Localization-System-Using-Face-And-License-Plate-Recognition.git
cd Smart-Parking-Management-And-Vehicle-Localization-System-Using-Face-And-License-Plate-Recognition

python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```
*(Lưu ý: Nếu `fast-plate-ocr` tự cài `opencv-python-headless` làm mất cửa sổ GUI, chạy lại `pip uninstall -y opencv-python-headless` và `pip install --force-reinstall --no-deps opencv-python`.)*

**2. Khởi chạy hệ thống trên Windows:**
```powershell
# Chạy mặc định (Camera tracking = 0, Camera gate = 1, Web Dashboard tại http://localhost:5000)
.\run_windows.ps1

# Nếu laptop/PC chỉ có 1 webcam (dùng chung 1 camera cho cả Tracking & Gate)
.\run_windows.ps1 --cam-tracking 0 --cam-gate 0

# Test bằng file video có sẵn thay cho camera toàn cảnh
.\run_windows.ps1 --cam-tracking path\to\video.mp4 --cam-gate 0

# Chạy chế độ không cửa sổ GUI (chỉ dùng Web Dashboard)
.\run_windows.ps1 --headless --web-port 5000
```

---

### 🍓 Cách 2: Triển khai trên Raspberry Pi 5 (ARM64 — Raspberry Pi OS Bookworm 64-bit)

**Cài đặt tự động 1-click:**
```bash
git clone https://github.com/badat16/Smart-Parking-Management-And-Vehicle-Localization-System-Using-Face-And-License-Plate-Recognition.git
cd Smart-Parking-Management-And-Vehicle-Localization-System-Using-Face-And-License-Plate-Recognition

chmod +x setup_rpi5.sh launch_app.sh setup_mdns_https.sh
./setup_rpi5.sh
./setup_mdns_https.sh   # (Tùy chọn) Tạo HTTPS Local CA & mDNS smartparking.local
./launch_app.sh
```

**Sơ đồ đấu nối GPIO (Raspberry Pi 5):**

| Linh kiện | Dây / Chân | BCM GPIO | Chân vật lý | Chức năng |
| :--- | :--- | :---: | :---: | :--- |
| **Servo Vào (SG90)** | Signal (Cam/Vàng) | **GPIO 5** | **Pin 29** | Barrier vào (`0°` đóng / `90°` mở) |
| **Servo Ra (SG90)** | Signal (Cam/Vàng) | **GPIO 6** | **Pin 31** | Barrier ra (`0°` đóng / `90°` mở) |
| **Nút nhấn Vào** | Chân NO | **GPIO 23** | **Pin 16** | Kích hoạt Check-in (pull-up chống dội) |
| **Nút nhấn Ra** | Chân NO | **GPIO 24** | **Pin 18** | Kích hoạt Check-out (pull-up chống dội) |
| **GND chung** | Nâu / Đen / COM / PSU 5V | **GND** | **Pin 14, 20, 30, 34, 39** | Bắt buộc nối chung mass nguồn ngoài 5V với Pi 5 |

---

## 🎮 Phím tắt & Truy cập Web Dashboard

| Phím / Đường dẫn | Chức năng |
| :--- | :--- |
| Phím **`I`** | Thực hiện **Check-in** (quét Biển số + Khuôn mặt + mở barrier vào) |
| Phím **`O`** | Thực hiện **Check-out** (đối soát Biển số + Khuôn mặt + tính phí + mở barrier ra) |
| Phím **`F`** | **Find My Car** (quét khuôn mặt tài xế để chỉ vị trí ô đỗ & phát giọng nói) |
| Phím **`T`** | Chuyển đổi chế độ **Fullscreen / Cửa sổ** |
| Phím **`Q`** | Tắt hệ thống an toàn (giải phóng camera, servo, DB) |
| `http://localhost:5000/` | **Cổng Khách hàng (Guest Portal)** — Tìm xe & xem trạng thái bãi trống |
| `http://localhost:5000/admin` | **Trang Quản trị (Admin Console)** — Mặc định `admin` / `1` (đổi trong `config.py`) |
| `http://localhost:5000/admin/reports` | **Báo cáo Doanh thu & Lưu lượng** — Xuất CSV / Excel |

---

## 📄 Bản quyền (License)

Dự án được phát hành theo giấy phép **MIT License** — xem chi tiết tại file [LICENSE](LICENSE).
