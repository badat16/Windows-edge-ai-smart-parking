import os
import cv2
from ultralytics import YOLO

MODEL_PATH = "Car detection/dataset siu to/last.pt"

if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(f"Không tìm thấy model: {MODEL_PATH}. Hãy đảm bảo file best.pt nằm trong cùng thư mục với script.")

model = YOLO(MODEL_PATH)

cap = cv2.VideoCapture(0)
if not cap.isOpened():
    raise RuntimeError("Không mở được camera. Hãy kiểm tra webcam hoặc đổi camera index sang 1/2.")

print("Model loaded:", MODEL_PATH)
print("Tên lớp:", model.names if hasattr(model, "names") else "Không xác định")

while True:
    ret, frame = cap.read()
    if not ret:
        print("Không đọc được khung hình từ camera.")
        break

    results = model(frame, conf=0.3, iou=0.3, verbose=False)

    for result in results:
        boxes = result.boxes
        if boxes is None or len(boxes) == 0:
            continue

        for box in boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
            cls_id = int(box.cls[0])
            conf = float(box.conf[0])
            label = result.names.get(cls_id, str(cls_id)) if isinstance(result.names, dict) else result.names[cls_id]

            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(
                frame,
                f"{label} {conf:.2f}",
                (x1, max(20, y1 - 10)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2,
            )

    cv2.imshow("Car Detection - Camera", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
print("Kết thúc chương trình.")
