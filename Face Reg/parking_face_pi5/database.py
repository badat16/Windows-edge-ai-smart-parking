import sqlite3
from datetime import datetime
from typing import Optional

import numpy as np


class FaceDatabase:
    def __init__(self, db_path: str):
        self.conn = sqlite3.connect(db_path)
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS parking_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                person_name TEXT NOT NULL,
                plate TEXT NOT NULL,
                embedding BLOB NOT NULL,
                time_in TEXT NOT NULL,
                time_out TEXT,
                active INTEGER NOT NULL DEFAULT 1
            )
            """
        )
        self.conn.commit()

    def register(self, person_name: str, plate: str, embedding: np.ndarray) -> int:
        emb = np.asarray(embedding, dtype=np.float32)
        cursor = self.conn.execute(
            """
            INSERT INTO parking_sessions(person_name, plate, embedding, time_in, active)
            VALUES (?, ?, ?, ?, 1)
            """,
            (person_name, plate, emb.tobytes(), datetime.now().isoformat(timespec="seconds")),
        )
        self.conn.commit()
        return int(cursor.lastrowid)

    def update_person_name(self, session_id: int, person_name: str) -> None:
        self.conn.execute(
            """
            UPDATE parking_sessions
            SET person_name = ?
            WHERE id = ?
            """,
            (person_name, session_id),
        )
        self.conn.commit()

    def find_best_active(self, embedding: np.ndarray) -> Optional[dict]:
        query = np.asarray(embedding, dtype=np.float32)
        query_norm = np.linalg.norm(query)
        if query_norm == 0:
            return None
        query = query / query_norm

        rows = self.conn.execute(
            """
            SELECT id, person_name, plate, embedding, time_in
            FROM parking_sessions
            WHERE active = 1
            """
        ).fetchall()

        best = None
        best_score = -1.0

        for session_id, person_name, plate, blob, time_in in rows:
            saved = np.frombuffer(blob, dtype=np.float32)
            saved_norm = np.linalg.norm(saved)
            if saved_norm == 0 or saved.shape != query.shape:
                continue

            saved = saved / saved_norm
            score = float(np.dot(query, saved))

            if score > best_score:
                best_score = score
                best = {
                    "id": session_id,
                    "person_name": person_name,
                    "plate": plate,
                    "time_in": time_in,
                    "score": score,
                }

        return best

    def close_session(self, session_id: int) -> None:
        self.conn.execute(
            """
            UPDATE parking_sessions
            SET active = 0, time_out = ?
            WHERE id = ?
            """,
            (datetime.now().isoformat(timespec="seconds"), session_id),
        )
        self.conn.commit()

    def active_count(self) -> int:
        row = self.conn.execute(
            "SELECT COUNT(*) FROM parking_sessions WHERE active = 1"
        ).fetchone()
        return int(row[0])

    def close(self) -> None:
        self.conn.close()
