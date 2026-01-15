from __future__ import annotations

import argparse
import pickle
from datetime import datetime

import cv2
import numpy as np
from deepface import DeepFace

from db import get_db_connection


# ================= CONFIG =================
ENCODINGS_FILE = "encodings/face_encodings.pkl"

MODEL_NAME = "VGG-Face"
DETECTOR_BACKENDS = ["retinaface", "mediapipe", "opencv"]

COSINE_DISTANCE_THRESHOLD = 0.35
# =========================================


def cosine_distance(a: np.ndarray, b: np.ndarray) -> float:
    denom = np.linalg.norm(a) * np.linalg.norm(b)
    if denom == 0:
        return float("inf")
    return float(1.0 - np.dot(a, b) / denom)


def load_known_encodings():
    with open(ENCODINGS_FILE, "rb") as f:
        data = pickle.load(f)

    return (
        np.asarray(data["encodings"], dtype=np.float32),
        list(data["names"])
    )


def represent_with_fallback(frame):
    for backend in DETECTOR_BACKENDS:
        try:
            return DeepFace.represent(
                img_path=frame,
                model_name=MODEL_NAME,
                detector_backend=backend,
                enforce_detection=True
            )
        except Exception:
            continue
    return []


def find_best_match(known_encodings, known_names, probe):
    distances = np.array(
        [cosine_distance(e, probe) for e in known_encodings],
        dtype=np.float32
    )

    best_index = int(np.argmin(distances))
    best_distance = float(distances[best_index])

    confidence = max(0.0, (1.0 - best_distance) * 100)

    if best_distance <= COSINE_DISTANCE_THRESHOLD:
        return known_names[best_index], confidence

    return "Unknown", confidence


def mark_attendance(name: str, confidence: float):
    conn = get_db_connection()
    cursor = conn.cursor()

    today = datetime.now().strftime("%Y-%m-%d")

    cursor.execute(
        "SELECT id FROM attendance WHERE name=%s AND date=%s",
        (name, today)
    )

    if cursor.fetchone() is None:
        time_now = datetime.now().strftime("%H:%M:%S")

        cursor.execute(
            """
            INSERT INTO attendance (name, date, time, confidence)
            VALUES (%s, %s, %s, %s)
            """,
            (name, today, time_now, confidence)
        )

        conn.commit()
        print(f"Attendance marked for {name}")

    cursor.close()
    conn.close()

def draw_box(frame, facial_area, label):
    x = int(facial_area["x"])
    y = int(facial_area["y"])
    w = int(facial_area["w"])
    h = int(facial_area["h"])

    cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
    cv2.putText(
        frame,
        label,
        (x, max(0, y - 10)),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 0),
        2
    )

def run_webcam(camera_index: int):
    known_encodings, known_names = load_known_encodings()

    cap = cv2.VideoCapture(camera_index)
    print("Face recognition started. Press Q to quit.")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)  # mirror fix

        results = represent_with_fallback(frame)

        for res in results:
            embedding = np.asarray(res["embedding"], dtype=np.float32)
            facial_area = res["facial_area"]

            name, confidence = find_best_match(
                known_encodings, known_names, embedding
            )

            label = f"{name} ({confidence:.1f}%)"
            draw_box(frame, facial_area, label)

            if name != "Unknown":
                mark_attendance(name, confidence)

        cv2.imshow("Face Recognition Attendance", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--camera", type=int, default=0)
    args = parser.parse_args()

    run_webcam(args.camera)

if __name__ == "__main__":
    main()