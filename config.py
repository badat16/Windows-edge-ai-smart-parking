"""
Configuration file for Smart Parking System (Windows Edition).
Contains AI model paths, detection thresholds, camera indices, ROI slots, and Web Dashboard options.
"""

from pathlib import Path
import os

# Base paths
BASE_DIR = Path(__file__).resolve().parent
MODELS_DIR = BASE_DIR / "models"
YOLOV5_DIR = BASE_DIR / "yolov5"
DB_PATH = BASE_DIR / "parking_system.db"
SNAPSHOTS_DIR = BASE_DIR / "snapshots"

# Snapshot Storage & Auto-Cleanup Settings
SNAPSHOT_JPEG_QUALITY = 75         # ~30-50 KB per 640x480 image
SNAPSHOT_MAX_STORAGE_MB = 500      # Auto-delete oldest snapshots if folder exceeds 500 MB
SNAPSHOT_RETENTION_DAYS = 30       # Auto-delete snapshots older than 30 days

# Model weights (100% ONNX Runtime production pipeline)
PLATE_DETECTOR_MODEL = MODELS_DIR / "LP_detector_nano_61.onnx"
PLATE_OCR_MODEL = MODELS_DIR / "LP_ocr_nano_62.pt"  # Legacy fallback only (fast-plate-ocr ONNX is used by default)
CAR_TRACKING_MODEL = MODELS_DIR / "best.onnx"
FACE_MODEL_NAME = "buffalo_sc"

# =============================================================================
# Barrier Simulation Settings (Windows PC/Laptop — No GPIO hardware required)
# =============================================================================
ENABLE_HARDWARE_BARRIER = False
BARRIER_AUTO_CLOSE_DELAY = 5.0   # Tự động đóng barrier mô phỏng sau 5 giây khi vào/ra thành công
BARRIER_MOVE_TIME = 0.40
BUTTON_COOLDOWN_TIME = 2.0

# Camera Settings (Windows DirectShow / MSMF)
# Use integer webcam indices (0, 1), a local video file path, or an RTSP URL.
TRACKING_CAMERA_SOURCE = 0       # Overhead / Primary Webcam (or video file via --cam-tracking)
GATE_CAMERA_SOURCE = 1           # Entry/Exit Gate Webcam (pass --cam-gate 0 if using a single webcam)
CAMERA_SOURCE = TRACKING_CAMERA_SOURCE
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480
TRACKING_CAMERA_FPS = 30
GATE_CAMERA_FPS = 15
CAMERA_FPS = 30
USE_PICAMERA2 = False
CAMERA_RECONNECT_INTERVAL = 2.0            # Seconds between auto-reconnect attempts
CAMERA_MAX_FAILURES_BEFORE_RECONNECT = 15  # Consecutive read failures before re-opening device

# Face Recognition Settings (InsightFace buffalo_sc)
FACE_DET_THRESHOLD = 0.50
FACE_MATCH_THRESHOLD = 0.45  # Cosine similarity threshold for driver verification
FACE_DET_SIZE = (320, 320)   # Optimal detection resolution for Cortex-A76 CPU
FACE_MIN_SIZE = 45           # Minimum width/height in pixels to reject blurry distant faces

# License Plate Recognition Settings (ALPR)
PLATE_DET_CONF = 0.3  # Lowered threshold to detect plates reliably on webcams/Pi
PLATE_OCR_CONF = 0.5  # Lowered OCR threshold to read all plate characters
PLATE_IMG_SIZE = 640  # Matches 640x480 camera frame natively (~4x faster on Pi 5 CPU than 1280)
ALPR_CAPTURE_WIDTH = 1280
ALPR_CAPTURE_HEIGHT = 720

# Multi-frame OCR Voting & Quality Checks (Format-agnostic, supports random plates)
GATE_OCR_VOTE_FRAMES = 5        # Number of frames sampled for OCR voting at Check-in / Check-out
GATE_OCR_VOTE_INTERVAL = 0.04   # Delay (seconds) between sampled frames
PLATE_MIN_LENGTH = 4            # Minimum characters to accept an OCR reading
PLATE_FAST_OCR_MIN_CONF = 0.35  # Minimum average character confidence for fast-plate-ocr

# Entry & Exit Gate Boxes (2 ô ra vào ở phía trên giữa 2 ô màu xanh): [x1, y1, x2, y2] relative to 640x480
ENTRY_LANE_BOX = [241, 42, 322, 117]   # Ô Vào (↓ - Phía trái): Lật 180° khi chụp ALPR
EXIT_LANE_BOX = [329, 42, 411, 117]    # Ô Ra (↑ - Phía phải): Giữ nguyên (không lật) khi chụp ALPR

# Legacy compatibility
GATE_LANE_ROI_BOX = [235, 10, 400, 110]

# Car Tracking Settings
CAR_CONF_THRESHOLD = 0.45
CAR_IOU_THRESHOLD = 0.60
CAR_TRACKING_IMGSIZE = 320   # 320x320 optimal for Raspberry Pi 5 CPU (10-25 FPS)
TRACK_SCORE_THRESHOLD = 0.20
TRACK_MAX_MISSED = 35

# ROI & Crossing Line Parking Settings
# 1. Crossing Line (Vạch cắt ngang nằm ngay dưới ô màu xanh tại Y = 110)
ENABLE_CROSSING_LINE_FILTER = True
CROSSING_LINE_Y = 141  # Horizontal crossing line right below the top green patches
CROSSING_LINE_COLOR = (0, 255, 255)  # Cyan line

# 2. 4 Parking Zones (Khu A, B, C, D) with 3 slots each
# Zone A: Top-Left (Dưới ô xanh bên trái)
# Zone B: Top-Right (Dưới ô xanh bên phải)
# Zone C: Bottom-Left (Khu C dưới cùng bên trái)
# Zone D: Bottom-Right (Khu D dưới cùng bên phải)
PARKING_ZONES = {
    "A": {
        "name": "Khu A (Trái Trên)",
        "slots": {
            "A1": [[89, 150], [145, 151], [142, 237], [85, 236]],
            "A2": [[145, 151], [201, 151], [198, 237], [142, 237]],
            "A3": [[201, 151], [257, 152], [255, 238], [198, 237]],
        },
    },
    "B": {
        "name": "Khu B (Phải Trên)",
        "slots": {
            "B1": [[387, 152], [444, 153], [445, 238], [387, 239]],
            "B2": [[444, 153], [499, 153], [501, 238], [445, 238]],
            "B3": [[499, 153], [552, 154], [556, 237], [501, 238]],
        },
    },
    "C": {
        "name": "Khu C (Trái Dưới)",
        "slots": {
            "C1": [[76, 341], [136, 342], [136, 439], [77, 438]],
            "C2": [[136, 342], [196, 344], [194, 439], [136, 439]],
            "C3": [[196, 344], [255, 345], [252, 440], [194, 439]],
        },
    },
    "D": {
        "name": "Khu D (Phải Dưới)",
        "slots": {
            "D1": [[386, 344], [445, 344], [445, 438], [387, 438]],
            "D2": [[445, 344], [505, 343], [503, 438], [445, 438]],
            "D3": [[505, 343], [565, 343], [562, 438], [503, 438]],
        },
    },
}

# Parking Lot Capacity & Automatic Service Fee Tariff (VNĐ)
PARKING_MAX_CAPACITY = sum(len(z.get("slots", {})) for z in PARKING_ZONES.values())  # 12 slots total
PARKING_FEE_FREE_MINUTES = 0       # Set > 0 (e.g. 15) to waive fee for brief stays
PARKING_FEE_FIRST_HOUR_VND = 4000  # Phí giờ đầu tiên / lượt vào (VNĐ)
PARKING_FEE_EXTRA_HOUR_VND = 4000  # Phí mỗi giờ tiếp theo (làm tròn lên theo giờ)

# Legacy ROI Filter compatibility (combined area of all parking spaces)
ENABLE_ROI_FILTER = True
ROI_FILTER_TYPE = "centroid"
ROI_DETECT_EXPAND_RATIO = 0.01  # Expand vehicle detection zone outward by 1% beyond drawn edges (slots unchanged)
PARKING_ROI_POLYGONS = [
    [[85, 15], [570, 15], [570, 290], [85, 290]],
]

# Visualization styles
SHOW_ROI_BOUNDARY = True
SHOW_SLOT_LABELS = True
SLOT_VACANT_COLOR = (0, 255, 0)     # Green for empty spot
SLOT_OCCUPIED_COLOR = (0, 0, 255)   # Red for occupied spot
ROI_FILL_ALPHA = 0.00   # 100% transparent interior (bên trong trong suốt, chỉ vẽ viền)

# Performance & Multiprocessing (auto-scaled for Windows multi-core CPUs)
ONNX_NUM_THREADS = max(4, (os.cpu_count() or 4) // 2)
SKIP_FRAMES = 1  # Process every frame (0), or skip frames (1, 2) to reduce CPU load

# Inference Device Selection: "auto" | "cpu" | "gpu" | "cuda" | "dml"
# - "auto": Prefers CUDA (NVIDIA) -> DirectML (AMD/Intel/NVIDIA Windows GPU) -> CPU fallback
# - "gpu":  Same as "auto" (warns and falls back to CPU if no GPU provider is installed)
# - "cpu":  Forces CPUExecutionProvider
# - "cuda": Forces CUDAExecutionProvider (requires onnxruntime-gpu)
# - "dml":  Forces DmlExecutionProvider (requires onnxruntime-directml)
INFERENCE_DEVICE = os.environ.get("SMART_PARKING_DEVICE", "auto").strip().lower()


def get_onnx_providers(device: str | None = None) -> list[str]:
    """Resolve ordered ONNX Runtime execution providers based on requested device and installed runtime."""
    import onnxruntime as ort

    req = (device or INFERENCE_DEVICE or "auto").strip().lower()
    available = ort.get_available_providers()

    if req == "cpu":
        return ["CPUExecutionProvider"]

    if req == "cuda":
        if "CUDAExecutionProvider" in available:
            return ["CUDAExecutionProvider", "CPUExecutionProvider"]
        print("[Device Warning] CUDAExecutionProvider not available (install onnxruntime-gpu). Falling back to CPU.")
        return ["CPUExecutionProvider"]

    if req in ("dml", "directml"):
        if "DmlExecutionProvider" in available:
            return ["DmlExecutionProvider", "CPUExecutionProvider"]
        print("[Device Warning] DmlExecutionProvider not available (install onnxruntime-directml). Falling back to CPU.")
        return ["CPUExecutionProvider"]

    # "auto" or "gpu": CUDA -> DirectML -> CPU
    for gpu_ep in ("CUDAExecutionProvider", "DmlExecutionProvider"):
        if gpu_ep in available:
            return [gpu_ep, "CPUExecutionProvider"]

    if req == "gpu":
        print(
            "[Device Warning] No GPU ONNX provider installed "
            "(run .\\setup_windows.ps1 -Gpu directml|cuda). Falling back to CPU."
        )
    return ["CPUExecutionProvider"]


def get_device_label(providers: list[str]) -> str:
    """Human-readable label for the primary ONNX Runtime execution provider."""
    if not providers:
        return "CPU"
    first = providers[0]
    if first == "CUDAExecutionProvider":
        return "GPU (CUDA)"
    if first == "DmlExecutionProvider":
        return "GPU (DirectML)"
    return "CPU"

# GUI / Display
ENABLE_GUI = True
ENABLE_FULLSCREEN = False  # Windowed mode by default on Windows (press [T] to toggle fullscreen)
GUI_WINDOW_WIDTH = 800
GUI_WINDOW_HEIGHT = 480

# Voice / Speaker Announcements (Offline Vietnamese WAV clips via native Windows winsound)
ENABLE_VOICE_AUDIO = True
VOICE_AUDIO_DIR = BASE_DIR / "assets" / "audio"
VOICE_VOLUME = 1.0

# Web Server Settings (Flask Dashboard)
ENABLE_WEB_SERVER = True
WEB_HOST = "0.0.0.0"
WEB_PORT = 5000
WEB_ENABLE_HTTPS = False
WEB_ENABLE_MDNS = True
WEB_LOCAL_DOMAIN = "smartparking.local"
WEB_SSL_CA_CERT = BASE_DIR / "certs" / "local_ca.pem"
WEB_SSL_CA_KEY = BASE_DIR / "certs" / "local_ca_key.pem"
WEB_SSL_CERT = BASE_DIR / "certs" / "cert.pem"
WEB_SSL_KEY = BASE_DIR / "certs" / "key.pem"
WEB_ADMIN_USERNAME = "admin"
WEB_ADMIN_PASSWORD = "1"
WEB_SECRET_KEY = os.environ.get("SMART_PARKING_SECRET_KEY", "win-smart-parking-secret-key-2026")
WEB_STREAM_QUALITY = 70  # JPEG Compression Quality (1-100) for MJPEG stream
WEB_STREAM_FPS = 15      # Stream frame rate throttle to minimize CPU / Network load

# WebRTC Stream Settings (Ultra-low latency UDP streaming)
ENABLE_WEBRTC = True
WEBRTC_FPS = 15          # Optimal 15 FPS for minimal CPU load on Pi 5 (3-5% CPU)



