# Parking Face Recognition - Raspberry Pi 5 / VS Code

Prototype cho bai toan:

- Xe vao: chup khuon mat -> embedding -> luu SQLite.
- Xe ra: chup lai -> embedding -> cosine similarity -> tim trong cac phien dang active.
- Model: InsightFace `buffalo_sc`.
- Backend: ONNX Runtime CPU.

## 1. Moi truong khuyen nghi tren Windows

Dung Python 3.11 hoac 3.12 64-bit.

Trong VS Code:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Neu PowerShell chan Activate.ps1, co the mo Command Prompt trong VS Code va dung:

```cmd
.venv\Scripts\activate.bat
```

## 2. Cai model buffalo_sc

Tai `buffalo_sc.zip` tu trang Releases chinh thuc cua InsightFace.

Giai nen thanh thu muc:

Windows:

```text
C:\Users\<TEN_USER>\.insightface\models\buffalo_sc\
```

Raspberry Pi:

```text
/home/<TEN_USER>/.insightface/models/buffalo_sc/
```

Ben trong thu muc phai co cac file `.onnx` cua model pack, khong de long them mot tang thu muc `buffalo_sc/buffalo_sc/...`.

## 3. Chay

```powershell
python main.py
```

Phim dieu khien:

- `R`: dang ky khuon mat/xe vao.
- `C`: check khuon mat, khong dong phien.
- `X`: check va neu match thi dong phien xe ra.
- `Q`: thoat.

## 4. Cau truc

```text
parking_face_pi5/
├── main.py
├── face_engine.py
├── database.py
├── config.py
├── requirements.txt
└── README.md
```

Database `parking_faces.db` se duoc tao tu dong lan dau chay.

## 5. Threshold

Trong `config.py`:

```python
MATCH_THRESHOLD = 0.45
```

0.45 chi la gia tri khoi dau de test prototype, khong phai threshold dam bao cho moi camera. Can thu anh cung nguoi/khac nguoi trong dieu kien thuc te roi chon threshold dua tren du lieu do.

## 6. Chuyen sang Raspberry Pi 5

Nen dung Raspberry Pi OS 64-bit va active cooler. Giu `buffalo_sc`, ONNX Runtime CPU, resolution camera 640x480 va `DET_SIZE=(320, 320)` truoc khi tang tai.

Neu OpenCV pip khong phu hop voi image Pi dang dung, co the cai OpenCV tu repository cua Raspberry Pi OS va giu cac package Python con lai trong virtual environment voi system site packages.
