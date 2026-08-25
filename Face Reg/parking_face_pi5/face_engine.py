from pathlib import Path

import cv2
import numpy as np
from insightface.app import FaceAnalysis

from config import DET_SIZE, DET_THRESHOLD, MIN_FACE_SIZE, MODEL_NAME


class FaceEngine:
    def __init__(self):
        self.app = FaceAnalysis(
            name=MODEL_NAME,
            allowed_modules=["detection", "recognition"],
            providers=["CPUExecutionProvider"],
        )
        self.app.prepare(
            ctx_id=0,
            det_thresh=DET_THRESHOLD,
            det_size=DET_SIZE,
        )

    def analyze(self, frame):
        faces = self.app.get(frame)
        return faces

    @staticmethod
    def choose_face(faces):
        if len(faces) != 1:
            return None

        face = faces[0]
        x1, y1, x2, y2 = face.bbox.astype(int)
        width = x2 - x1
        height = y2 - y1

        if min(width, height) < MIN_FACE_SIZE:
            return None

        return face

    @staticmethod
    def get_embedding(face) -> np.ndarray:
        embedding = np.asarray(face.normed_embedding, dtype=np.float32)
        norm = np.linalg.norm(embedding)
        if norm == 0:
            raise ValueError("Embedding khong hop le")
        return embedding / norm

    @staticmethod
    def draw_faces(frame, faces):
        for face in faces:
            x1, y1, x2, y2 = face.bbox.astype(int)
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            score = float(face.det_score)
            cv2.putText(
                frame,
                f"face {score:.2f}",
                (x1, max(20, y1 - 8)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (0, 255, 0),
                2,
            )
        return frame
