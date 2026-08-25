import cv2

from config import CAMERA_INDEX, DB_PATH, MATCH_THRESHOLD
from database import FaceDatabase
from face_engine import FaceEngine


def put_status(frame, text, y=30):
    cv2.putText(
        frame,
        text,
        (10, y),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (0, 255, 255),
        2,
    )


def main():
    print("Khoi tao InsightFace...")
    engine = FaceEngine()
    db = FaceDatabase(DB_PATH)

    cap = cv2.VideoCapture(CAMERA_INDEX)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    if not cap.isOpened():
        raise RuntimeError("Khong mo duoc camera. Thu doi CAMERA_INDEX trong config.py")

    status = "R: register | C: check | X: check+exit | Q: quit"

    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                status = "Khong doc duoc frame tu camera"
                continue

            faces = engine.analyze(frame)
            face = engine.choose_face(faces)
            engine.draw_faces(frame, faces)

            put_status(frame, status, 30)
            put_status(frame, f"Faces: {len(faces)} | Active: {db.active_count()}", 58)

            if len(faces) == 0:
                put_status(frame, "Can 1 khuon mat ro trong camera", 86)
            elif len(faces) > 1:
                put_status(frame, "Chi de 1 nguoi trong khung hinh", 86)
            elif face is None:
                put_status(frame, "Khuon mat dang qua nho/khong du ro", 86)
            else:
                put_status(frame, "Face ready", 86)

            cv2.imshow("Parking Face Recognition", frame)
            key = cv2.waitKey(1) & 0xFF

            if key == ord("q"):
                break

            if key == ord("r"):
                if face is None:
                    status = "REGISTER FAIL: can dung 1 khuon mat ro"
                    continue

                embedding = engine.get_embedding(face)
                print("\n--- DANG KY XE VAO ---")
                person_name = input("Ten/ma nguoi gui (bo trong de dung ID): ").strip()
                plate = input("Bien so xe: ").strip() or "unknown"
                session_id = db.register(person_name, plate, embedding)
                if not person_name:
                    person_name = str(session_id)
                    db.update_person_name(session_id, person_name)
                status = f"REGISTER OK: ID={session_id}, plate={plate}"
                print(status)

            if key in (ord("c"), ord("x")):
                if face is None:
                    status = "CHECK FAIL: can dung 1 khuon mat ro"
                    continue

                embedding = engine.get_embedding(face)
                result = db.find_best_active(embedding)

                if result is None:
                    status = "NO MATCH: database dang trong"
                    print(status)
                    continue

                score = result["score"]
                if score >= MATCH_THRESHOLD:
                    status = (
                        f"MATCH: {result['person_name']} | {result['plate']} "
                        f"| sim={score:.3f}"
                    )
                    print("\n--- KET QUA ---")
                    print(status)
                    print(f"Time in: {result['time_in']}")

                    if key == ord("x"):
                        db.close_session(result["id"])
                        status += " | EXIT CLOSED"
                        print("Da dong phien gui xe.")
                else:
                    status = f"UNKNOWN | best similarity={score:.3f}"
                    print(status)

    finally:
        cap.release()
        cv2.destroyAllWindows()
        db.close()


if __name__ == "__main__":
    main()
