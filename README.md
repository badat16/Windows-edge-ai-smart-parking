# Smart Parking Management & Vehicle Localization System Using Face and License Plate Recognition

<p align="center">
  <b>Hệ thống Quản lý Bãi đỗ xe Thông minh & Định vị Phương tiện sử dụng Nhận diện Khuôn mặt và Biển số xe</b>
</p>

---

## 📌 Giới thiệu tổng quan (Overview)

Dự án nghiên cứu và xây dựng giải pháp **Quản lý bãi đỗ xe thông minh (Smart Parking)** tích hợp thị giác máy tính và học sâu (Deep Learning), bao gồm 3 phân hệ chính hoạt động liên hoàn:

1. 🚗 **Phát hiện & Định vị Phương tiện (Car Detection & Tracking)**: Phát hiện xe ô tô/phương tiện trong bãi, gán ID và theo dõi đường đi (tracking) phục vụ quản lý vị trí chỗ đỗ.
2. 🔍 **Nhận diện Biển số xe (License Plate Recognition - ALPR)**: Phát hiện vị trí biển số (1 dòng / 2 dòng theo chuẩn Việt Nam) và nhận diện ký tự quang học (OCR) với độ chính xác cao.
3. 👤 **Nhận diện Khuôn mặt Người lái (Driver Face Recognition)**: Chụp và trích xuất đặc trưng khuôn mặt khi vào bãi, lưu trữ session vào cơ sở dữ liệu và tự động đối soát xác thực khi xe ra (tối ưu hóa chạy trên Raspberry Pi 5 và PC).

---

## 🏗️ Kiến trúc Hệ thống (System Architecture)

```
Smart-Parking-Management-And-Vehicle-Localization-System/
├── Car detection/                       # Phân hệ phát hiện & theo dõi phương tiện
│   ├── dataset siu to/                  # Trọng số huấn luyện bổ sung
│   ├── image/                           # Ảnh mẫu kiểm thử
│   ├── best.pt, best-seg.pt, ...        # Mô hình YOLOv8 weights (Detection / Seg / OBB)
│   ├── tracking_demo.py                 # Script chạy tracking phương tiện
│   ├── test.py                          # Script test camera / video
│   └── requirements.txt                 # Thư viện cho Car detection
│
├── Face Reg/                            # Phân hệ nhận diện khuôn mặt
│   └── parking_face_pi5/                # Triển khai InsightFace trên Raspberry Pi 5 & PC
│       ├── main.py                      # Giao diện điều khiển (Vào/Ra/Kiểm tra)
│       ├── face_engine.py               # Module trích xuất embedding khuôn mặt
│       ├── database.py                  # Module tương tác SQLite session
│       ├── config.py                    # Cấu hình threshold & camera
│       ├── parking_faces.db             # Cơ sở dữ liệu SQLite lưu trữ phiên gửi xe
│       ├── requirements.txt             # Thư viện cho Face Recognition
│       └── README.md                    # Hướng dẫn chi tiết phân hệ Face Reg
│
├── License-Plate-Recognition-main/      # Phân hệ nhận diện biển số xe
│   ├── function/                        # Thuật toán deskew xoay ảnh & xử lý ký tự
│   ├── model/                           # Trọng số pre-trained (LP_detector.pt, LP_ocr.pt)
│   ├── training/                        # Jupyter Notebook huấn luyện Plate & Character
│   ├── yolov5/                          # Mã nguồn YOLOv5 inference engine
│   ├── lp_image.py                      # Nhận diện biển số từ file ảnh
│   ├── webcam.py                        # Nhận diện biển số thời gian thực từ Webcam
│   ├── LP_recognition.ipynb             # Demo từng bước xử lý nhận diện
│   ├── requirement.txt                  # Thư viện cho License Plate Recognition
│   └── README.md                        # Hướng dẫn chi tiết phân hệ LPR
│
├── .gitignore                           # Cấu hình bỏ qua file ảo & file rác
└── README.md                            # Tài liệu tổng quan dự án
```

---

## 🚀 Hướng dẫn Cài đặt & Chạy (Quick Start)

### 1. Phân hệ Phát hiện & Theo dõi xe (`Car detection`)

Cài đặt thư viện:
```bash
cd "Car detection"
pip install -r requirements.txt
```

Chạy demo tracking phương tiện:
```bash
# Chạy tracking từ webcam hoặc video
python tracking_demo.py --source 0
python tracking_demo.py --source path/to/video.mp4
```

---

### 2. Phân hệ Nhận diện Biển số xe (`License-Plate-Recognition-main`)

Cài đặt thư viện:
```bash
cd "License-Plate-Recognition-main"
pip install -r requirement.txt
```

Chạy nhận diện:
```bash
# Chạy qua Webcam thời gian thực
python webcam.py

# Hoặc chạy kiểm thử trên 1 bức ảnh cụ thể
python lp_image.py -i test_image/1.jpg
```

---

### 3. Phân hệ Nhận diện Khuôn mặt (`Face Reg/parking_face_pi5`)

Cài đặt thư viện:
```bash
cd "Face Reg/parking_face_pi5"
pip install -r requirements.txt
```

Tải model InsightFace `buffalo_sc` và giải nén vào:
- Windows: `C:\Users\<USERNAME>\.insightface\models\buffalo_sc\`
- Linux / Raspberry Pi: `~/.insightface/models/buffalo_sc/`

Chạy ứng dụng quản lý vào/ra:
```bash
python main.py
```
**Phím điều khiển:**
- `R`: Đăng ký khuôn mặt khi xe vào (Check-in).
- `C`: Kiểm tra đối soát khuôn mặt (Check session).
- `X`: Xác thực và đóng phiên khi xe ra (Check-out).
- `Q`: Thoát chương trình.

---

## ⚙️ Công nghệ Sử dụng (Tech Stack)

- **Ngôn ngữ**: Python 3.9 - 3.12
- **Deep Learning Frameworks**: PyTorch, Ultralytics YOLOv8, YOLOv5, ONNX Runtime
- **Computer Vision**: OpenCV, Pillow, InsightFace
- **Database**: SQLite3
- **Phần cứng hỗ trợ**: Máy tính cá nhân (PC/Laptop với GPU/CPU), Raspberry Pi 5

---

## 📄 Bản quyền (License)

Dự án được phát hành dưới giấy phép MIT License - xem chi tiết tại file [LICENSE](LICENSE).
