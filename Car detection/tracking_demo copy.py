import argparse
import os
import time

import cv2
import numpy as np
from ultralytics import YOLO


def iou(box_a, box_b):
    ax1, ay1, ax2, ay2 = box_a
    bx1, by1, bx2, by2 = box_b

    inter_x1 = max(ax1, bx1)
    inter_y1 = max(ay1, by1)
    inter_x2 = min(ax2, bx2)
    inter_y2 = min(ay2, by2)

    inter_w = max(0, inter_x2 - inter_x1)
    inter_h = max(0, inter_y2 - inter_y1)
    inter_area = inter_w * inter_h

    area_a = max(0, ax2 - ax1) * max(0, ay2 - ay1)
    area_b = max(0, bx2 - bx1) * max(0, by2 - by1)
    union = area_a + area_b - inter_area
    if union <= 0:
        return 0.0
    return inter_area / union


def centroid(box):
    x1, y1, x2, y2 = box
    return ((x1 + x2) / 2.0, (y1 + y2) / 2.0)


def box_size(box):
    x1, y1, x2, y2 = box
    return max(1.0, float(x2 - x1)), max(1.0, float(y2 - y1))


def move_box(box, dx, dy):
    x1, y1, x2, y2 = box
    return (x1 + dx, y1 + dy, x2 + dx, y2 + dy)


def clamp_box(box, frame_width, frame_height):
    x1, y1, x2, y2 = box
    x1 = max(0.0, min(float(frame_width - 1), x1))
    y1 = max(0.0, min(float(frame_height - 1), y1))
    x2 = max(0.0, min(float(frame_width - 1), x2))
    y2 = max(0.0, min(float(frame_height - 1), y2))
    return (x1, y1, x2, y2)


class SimpleTrack:
    def __init__(self, track_id, box, class_id, conf):
        self.track_id = track_id
        self.box = box
        self.class_id = class_id
        self.conf = conf
        self.missed = 0
        self.hits = 1
        self.age = 1
        self.velocity = (0.0, 0.0)

    def predicted_box(self):
        if self.missed <= 0:
            return self.box
        dx, dy = self.velocity
        return move_box(self.box, dx * self.missed, dy * self.missed)

    def update(self, box, class_id, conf):
        prev_cx, prev_cy = centroid(self.box)
        new_cx, new_cy = centroid(box)
        self.velocity = (new_cx - prev_cx, new_cy - prev_cy)
        self.box = box
        self.class_id = class_id
        self.conf = conf
        self.missed = 0
        self.hits += 1
        self.age += 1

    def mark_missed(self):
        self.missed += 1
        self.age += 1


class LightweightTracker:
    def __init__(self, iou_threshold=0.22, max_missed=20, max_center_distance=120.0):
        self.iou_threshold = iou_threshold
        self.max_missed = max_missed
        self.max_center_distance = max_center_distance
        self.tracks = []
        self.next_id = 1

    def _score(self, track, box, class_id):
        predicted = track.predicted_box()
        iou_score = iou(predicted, box)

        track_cx, track_cy = centroid(predicted)
        box_cx, box_cy = centroid(box)
        distance = np.hypot(track_cx - box_cx, track_cy - box_cy)

        box_w, box_h = box_size(box)
        normalized_limit = max(self.max_center_distance, box_w * 1.5, box_h * 1.5)
        distance_score = max(0.0, 1.0 - distance / normalized_limit)

        class_bonus = 0.15 if track.class_id == class_id else 0.0
        return 0.6 * iou_score + 0.3 * distance_score + class_bonus

    def update(self, detections):
        assigned_tracks = set()
        updated_tracks = []

        detections = sorted(detections, key=lambda item: item[2], reverse=True)

        for box, class_id, conf in detections:
            best_track = None
            best_score = 0.0

            for track in self.tracks:
                if track.track_id in assigned_tracks:
                    continue
                score = self._score(track, box, class_id)
                if score > best_score:
                    best_score = score
                    best_track = track

            if best_track is not None and best_score >= self.iou_threshold:
                best_track.update(box, class_id, conf)
                assigned_tracks.add(best_track.track_id)
                updated_tracks.append(best_track)
            else:
                new_track = SimpleTrack(self.next_id, box, class_id, conf)
                self.next_id += 1
                assigned_tracks.add(new_track.track_id)
                updated_tracks.append(new_track)

        for track in self.tracks:
            if track.track_id not in assigned_tracks:
                track.mark_missed()
                if track.missed <= self.max_missed:
                    updated_tracks.append(track)

        self.tracks = updated_tracks
        return self.tracks


def parse_source(value):
    try:
        return int(value)
    except ValueError:
        return value


def main():
    parser = argparse.ArgumentParser(description="Lightweight car tracking demo for CPU/Raspberry Pi")
    parser.add_argument("--model", default="bestOBB.pt", help="Path to YOLO OBB model")
    parser.add_argument("--source", default="0", help="Camera index or video path")
    parser.add_argument("--conf", type=float, default=0.33, help="Confidence threshold")
    parser.add_argument("--iou", type=float, default=0.6, help="NMS IoU threshold")
    parser.add_argument("--track-score", type=float, default=0.20, help="Track matching score threshold")
    parser.add_argument("--max-missed", type=int, default=60, help="How many missed frames to keep a track alive")
    parser.add_argument("--max-center-distance", type=float, default=200.0, help="Max center distance for matching")
    parser.add_argument("--skip-frames", type=int, default=1, help="Process every N+1 frame; 0 means every frame")
    args = parser.parse_args()

    script_dir = os.path.dirname(os.path.abspath(__file__))
    model_path = args.model
    if not os.path.isabs(model_path):
        model_path = os.path.join(script_dir, model_path)

    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Model not found: {model_path}")

    model = YOLO(model_path)
    tracker = LightweightTracker(
        iou_threshold=args.track_score,
        max_missed=args.max_missed,
        max_center_distance=args.max_center_distance,
    )

    cap = cv2.VideoCapture(parse_source(args.source))
    if not cap.isOpened():
        raise RuntimeError("Could not open video source")

    prev_time = time.time()
    frame_count = 0
    cached_tracks = []

    print("Model loaded:", model_path)
    print("Classes:", model.names if hasattr(model, "names") else "unknown")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame_count += 1
        run_detection = args.skip_frames <= 0 or frame_count % (args.skip_frames + 1) == 1

        if run_detection:
            results = model(frame, conf=args.conf, iou=args.iou, verbose=False)
            detections = []

            for result in results:
                obb = result.obb
                if obb is None or len(obb) == 0:
                    continue

                for box, class_id, conf in zip(
                    obb.xyxy.cpu().numpy(),
                    obb.cls.cpu().numpy(),
                    obb.conf.cpu().numpy(),
                ):
                    x1, y1, x2, y2 = map(int, box)
                    class_id = int(class_id)
                    conf = float(conf)
                    detections.append(((x1, y1, x2, y2), class_id, conf))

            cached_tracks = tracker.update(detections)

        for track in cached_tracks:
            display_box = track.box if track.missed == 0 else track.predicted_box()
            x1, y1, x2, y2 = map(int, display_box)
            label_name = model.names.get(track.class_id, str(track.class_id)) if isinstance(model.names, dict) else model.names[track.class_id]

            color = (0, 255, 0) if track.missed == 0 else (0, 180, 255)
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            cv2.putText(
                frame,
                f"{label_name} #{track.track_id} {track.conf:.2f} age={track.age}",
                (x1, max(20, y1 - 10)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                color,
                2,
            )

            cx, cy = centroid(display_box)
            cv2.circle(frame, (int(cx), int(cy)), 3, color, -1)

        current_time = time.time()
        fps = 1.0 / max(current_time - prev_time, 1e-6)
        prev_time = current_time

        cv2.putText(
            frame,
            f"FPS: {fps:.1f}",
            (10, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.0,
            (0, 255, 255),
            2,
        )

        cv2.imshow("Car Tracking Demo", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()