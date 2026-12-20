# 🚗 Smart Parking Management & Vehicle Localization System (Windows Edition)

<p align="center">
  <b>Hệ thống Quản lý Bãi đỗ xe Thông minh & Định vị Phương tiện — Phiên bản Windows</b><br/>
  <sub>100% ONNX Runtime • Dual-Factor Face + License Plate Verification • 12-Slot Real-Time Localization • WebRTC/HTTPS Dashboard • Offline Vietnamese Voice (`winsound`)</sub>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Windows%2010%20%2F%2011-0078D6?logo=windows&logoColor=white" alt="Windows" />
  <img src="https://img.shields.io/badge/Inference-100%25%20ONNX%20Runtime-005CED?logo=onnx&logoColor=white" alt="ONNX Runtime" />
  <img src="https://img.shields.io/badge/Python-3.11%20--%203.12-3776AB?logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/Web-Flask%20%2B%20WebRTC%20%2B%20HTTPS-111827?logo=flask&logoColor=white" alt="Flask WebRTC" />
  <img src="https://img.shields.io/badge/Database-SQLite%20WAL-003B57?logo=sqlite&logoColor=white" alt="SQLite WAL" />
  <img src="https://img.shields.io/badge/License-MIT-green" alt="MIT License" />
</p>

> 💡 **Tìm phiên bản phần cứng cho Raspberry Pi 5 (GPIO Servo + nút nhấn + PipeWire)?** Xem tại repo riêng: **[Pi5-edge-ai-smart-parking](https://github.com/badat16/Pi5-edge-ai-smart-parking)**

---

## 📌 Tổng quan (Overview)

Đây là phiên bản **thuần Windows (PC / Laptop)** của hệ thống **Quản lý Bãi đỗ xe Thông minh & Định vị Phương tiện**, sử dụng **100% ONNX Runtime** — hoạt động hoàn toàn offline trên mạng LAN hoặc máy cục bộ mà không cần cloud hay phần cứng GPIO ngoài.

Hệ thống kết hợp **2 camera USB** (hoặc dùng chung 1 webcam / file video để demo) cùng **4 mô hình AI ONNX** để tự động hóa toàn bộ quy trình quản lý bãi xe:
- Xác thực cổng vào/ra 2 lớp (**Biển số xe + Khuôn mặt tài xế**).
- Định vị phương tiện theo thời gian thực trên **12 ô đỗ (`A1–D3`)** và tính năng **Tìm xe bằng khuôn mặt (Find My Car)**.
- Tính phí gửi xe tự động (VNĐ), mô phỏng đóng/mở barrier, phát thông báo giọng nói tiếng Việt offline qua **`winsound`**, và quản trị trực tuyến qua **Web Dashboard (Flask + WebRTC UDP)**.

---

## ✨ Tính năng nổi bật (Key Features)

- **🔐 Xác thực cổng vào/ra 2 lớp (Dual-Factor Gate Verification)**
  - **Check-in:** Chạy song song **InsightFace (`buffalo_sc`, embedding 512 chiều)** và **ALPR (`LP_detector_nano_61.onnx` + `FastPlateOCR CCT-XS` bỏ phiếu 5 khung hình early-exit)**. Tự động chặn khi bãi đầy (`12/12`) hoặc biển số đang có phiên gửi hoạt động.
  - **Check-out:** Bắt buộc khớp đồng thời **Biển số xe** và **Khuôn mặt tài xế** (`Cosine Similarity ≥ 0.45`, **FAR = 0%**). Tự động tính thời gian gửi, cước phí VNĐ, lưu ảnh snapshot đối soát và kích hoạt mở barrier mô phỏng.
- **📍 Định vị 12 ô đỗ thời gian thực & Tự khôi phục (`A1–D3`)**
  - Camera toàn cảnh sử dụng **YOLOv8 ONNX (`best.onnx`) + LightweightTracker** giám sát 4 khu (`A, B, C, D` — 12 ô đỗ) với công cụ hiệu chuẩn ROI 4 góc (`select_roi.py`) chống méo góc rộng (**độ chính xác 12/12 ô = 100%**).
  - Lưu trữ `slot_id` vào **SQLite WAL** và tự động khôi phục liên kết biển số ↔ xe khi khởi động lại hoặc bị che khuất tạm thời.
- **🖥️ Giao diện Desktop & 🔊 Giọng nói tiếng Việt Offline (`winsound`)**
  - Giao diện hợp nhất có thể kéo giãn linh hoạt (nhấn `T` để bật/tắt Fullscreen) với thanh trạng thái 3 màu (**Xám**: Sẵn sàng, **Xanh**: Thành công, **Đỏ**: Lỗi/Thử lại).
  - **25 file giọng nói tiếng Việt** tạo sẵn (`assets/audio/*.wav`, 3.7 MB), phát bất đồng bộ trực tiếp bằng module `winsound` có sẵn của Windows — không cần cài thêm phần mềm phát âm thanh ngoài.
- **🌐 Web Dashboard phân quyền (Flask + WebRTC UDP)**
  - **Cổng Khách hàng (`/`):** Không cần đăng nhập. Quét khuôn mặt **Tìm xe của tôi (Find My Car)**, hiển thị bản đồ 12 ô nhấp nháy vị trí xe và cước phí tạm tính.
  - **Trang Quản trị (`/admin`):** Đăng nhập bảo mật session (`HTTP 401` cho toàn bộ Admin API). Xem trực tiếp 2 camera độ trễ thấp bằng **WebRTC UDP** (tự fallback MJPEG), sửa biển số trực tiếp, duyệt ra thủ công, xem ảnh snapshot Vào/Ra, điều khiển barrier từ xa.
  - **Báo cáo & Thống kê (`/admin/reports`):** Biểu đồ lưu lượng theo ngày/giờ, doanh thu, lọc lịch sử phiên và xuất **CSV (UTF-8 BOM)** / **Excel (`.xlsx`)**.

---

## 🏗️ Kiến trúc Hệ thống (System Architecture)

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

## 📁 Cấu trúc Dự án (Project Structure)

```text
.
├── main_parking_system.py       # Ứng dụng chính tích hợp Dual-Camera, AI, GUI & Web Dashboard
├── config.py                    # Cấu hình Windows (Camera indices, ONNX threads, ROI 12 ô, cước phí)
├── database.py                  # Lớp quản lý SQLite WAL, session vào/ra, tính phí & dọn snapshot tự động
├── requirements.txt             # Thư viện Python cho Windows (100% không phụ thuộc Linux/GPIO)
├── setup_windows.ps1            # Script cài đặt tự động 1-click trên Windows (PowerShell)
├── run_windows.ps1              # Script khởi chạy nhanh ứng dụng trên Windows (PowerShell)
├── select_roi.py                # Công cụ chọn tọa độ 4 góc ROI cho 12 ô đỗ và vạch cắt ngang
├── generate_roi_preview.py      # Xuất ảnh kiểm tra vùng ROI đã cấu hình
├── demo_plate.py                # Demo nhận diện biển số (ALPR ONNX)
├── demo_fast_alpr.py            # Demo benchmark FastPlateOCR
├── demo_face.py                 # Demo nhận diện khuôn mặt (InsightFace buffalo_sc)
├── demo_tracking.py             # Demo phát hiện & theo dõi xe + trạng thái 12 ô đỗ
├── test_camera.py               # Công cụ kiểm tra webcam trên Windows
├── core/
│   ├── camera_stream.py         # Luồng camera đa luồng DirectShow/MSMF + auto-reconnect
│   ├── plate_engine.py          # Engine ALPR (LP_detector_nano_61.onnx + FastPlateOCR ONNX)
│   ├── face_engine.py           # Engine nhận diện khuôn mặt (InsightFace buffalo_sc ONNX)
│   ├── vehicle_tracker.py       # Theo dõi phương tiện (YOLOv8 best.onnx + LightweightTracker)
│   ├── barrier_controller.py    # Bộ điều khiển barrier chế độ Simulation (tự động đóng sau 5s)
│   ├── voice_notifier.py        # Phát 25 file giọng nói tiếng Việt offline qua winsound
│   ├── mdns_service.py          # Quảng bá tên miền nội bộ smartparking.local (Zeroconf)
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
├── benchmark_tools/             # Bộ công cụ đánh giá hiệu năng (ALPR, Face, Slot, DB)
├── test_images/                 # Ảnh mẫu kiểm thử nhanh
└── LICENSE                      # Giấy phép MIT
```

---

## 🚀 Cài đặt & Khởi chạy trên Windows (Quick Start)

**Yêu cầu:** Windows 10 / 11 (64-bit), Python **3.11** hoặc **3.12**, tối thiểu 1 Webcam (hoặc file video test).

### Bước 1: Clone & cài đặt tự động 1-click
```powershell
git clone https://github.com/badat16/Smart-Parking-Management-And-Vehicle-Localization-System-Using-Face-And-License-Plate-Recognition.git
cd Smart-Parking-Management-And-Vehicle-Localization-System-Using-Face-And-License-Plate-Recognition

.\setup_windows.ps1
```

### Bước 2: Khởi chạy hệ thống
```powershell
# Chạy mặc định với 2 webcam (Camera 0 = Toàn cảnh, Camera 1 = Cổng vào/ra)
.\run_windows.ps1

# Nếu PC/Laptop chỉ có 1 webcam (dùng chung Camera 0 cho cả Tracking & Gate)
.\run_windows.ps1 --cam-tracking 0 --cam-gate 0

# Test bằng file video có sẵn cho camera toàn cảnh + webcam 0 cho cổng
.\run_windows.ps1 --cam-tracking path\to\video.mp4 --cam-gate 0

# Chạy chế độ Headless (chỉ bật Web Dashboard, không mở cửa sổ OpenCV)
.\run_windows.ps1 --headless --web-port 5000
```

### Chạy các demo riêng lẻ
```powershell
.\.venv\Scripts\Activate.ps1
python demo_plate.py --image test_images\bien_so.jpg   # Test ALPR trên ảnh mẫu
python demo_face.py                                    # Test nhận diện khuôn mặt qua webcam
python demo_tracking.py --source 0                     # Test theo dõi xe & 12 ô đỗ
python select_roi.py                                   # Hiệu chuẩn lại tọa độ 12 ô đỗ
```

---

## 🎮 Phím tắt & Truy cập Web Dashboard

| Phím / Đường dẫn | Chức năng |
| :--- | :--- |
| Phím **`I`** | Thực hiện **Check-in** (quét Biển số + Khuôn mặt + mở barrier mô phỏng) |
| Phím **`O`** | Thực hiện **Check-out** (đối soát Biển số + Khuôn mặt + tính phí + mở barrier mô phỏng) |
| Phím **`F`** | **Find My Car** (quét khuôn mặt tài xế để chỉ vị trí ô đỗ & phát giọng nói) |
| Phím **`T`** | Chuyển đổi chế độ **Cửa sổ / Fullscreen** |
| Phím **`Q`** | Tắt hệ thống an toàn (giải phóng camera & DB) |
| `http://localhost:5000/` | **Cổng Khách hàng (Guest Portal)** — Tìm xe & xem trạng thái bãi trống |
| `http://localhost:5000/admin` | **Trang Quản trị (Admin Console)** — Mặc định `admin` / `1` (chỉnh trong `config.py`) |
| `http://localhost:5000/admin/reports` | **Báo cáo Doanh thu & Lưu lượng** — Xuất CSV / Excel |

---

## 📄 Bản quyền (License)

Dự án được phát hành theo giấy phép **MIT License** — xem chi tiết tại file [LICENSE](LICENSE).
