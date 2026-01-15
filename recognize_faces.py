from __future__ import annotations

import argparse
import os
import pickle
from datetime import datetime

import cv2
import numpy as np
import pandas as pd
from deepface import DeepFace


ENCODINGS_FILE = "encodings/face_encodings.pkl"
ATTENDANCE_FILE = "attendance/attendance.csv"

MODEL_NAME = "VGG-Face"
DETECTOR_BACKENDS = [
    "retinaface",
    "mediapipe",
    "opencv",
]

COSINE_DISTANCE_THRESHOLD = 0.35


def ensure_attendance_df() -> pd.DataFrame:
    os.makedirs("attendance", exist_ok=True)
    if os.path.exists(ATTENDANCE_FILE):
        return pd.read_csv(ATTENDANCE_FILE)
    return pd.DataFrame(columns=["Name", "Date", "Time"])


def cosine_distance(a: np.ndarray, b: np.ndarray) -> float:
    a = a.astype(np.float32)
    b = b.astype(np.float32)
    denom = np.linalg.norm(a) * np.linalg.norm(b)
    if denom == 0:
        return float("inf")
    return float(1.0 - (np.dot(a, b) / denom))


def represent_with_fallback(img) -> list[dict]:
    last_error = None
    for backend in DETECTOR_BACKENDS:
        try:
            return DeepFace.represent(
                img_path=img,
                model_name=MODEL_NAME,
                detector_backend=backend,
                enforce_detection=True,
            )
        except Exception as e:
            last_error = e
    raise last_error


def load_known_encodings() -> tuple[np.ndarray, list[str]]:
    if not os.path.exists(ENCODINGS_FILE):
        raise FileNotFoundError("Run encode_faces.py first")

    with open(ENCODINGS_FILE, "rb") as f:
        data = pickle.load(f)

    encodings = np.asarray(data["encodings"], dtype=np.float32)
    names = list(data["names"])
    return encodings, names


def find_best_match(
    known_encodings: np.ndarray,
    known_names: list[str],
    probe: np.ndarray
) -> tuple[str, float]:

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


def mark_attendance(attendance_df: pd.DataFrame, name: str) -> pd.DataFrame:
    today = datetime.now().strftime("%Y-%m-%d")
    time_now = datetime.now().strftime("%H:%M:%S")

    if not ((attendance_df["Name"] == name) &
            (attendance_df["Date"] == today)).any():

        attendance_df.loc[len(attendance_df)] = [name, today, time_now]
        attendance_df.to_csv(ATTENDANCE_FILE, index=False)
        print(f"Attendance marked for {name}")

    return attendance_df


def draw_face_box(frame, facial_area: dict, label: str):
    x = int(facial_area.get("x", 0))
    y = int(facial_area.get("y", 0))
    w = int(facial_area.get("w", 0))
    h = int(facial_area.get("h", 0))

    if w <= 0 or h <= 0:
        return

    cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
    cv2.putText(
        frame,
        label,
        (x, max(0, y - 10)),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 0),
        2,
    )


def run_webcam(camera_index: int):
    known_encodings, known_names = load_known_encodings()
    attendance_df = ensure_attendance_df()

    cap = cv2.VideoCapture(camera_index)
    if not cap.isOpened():
        raise RuntimeError("Camera not accessible")

    print("Starting face recognition... Press Q to quit")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)

        try:
            results = represent_with_fallback(frame)
        except Exception:
            results = []

        for res in results:
            embedding = np.asarray(res.get("embedding", []), dtype=np.float32)
            facial_area = res.get("facial_area", {})

            if embedding.size == 0:
                continue

            name, confidence = find_best_match(
                known_encodings, known_names, embedding
            )

            label = f"{name} ({confidence:.1f}%)"
            draw_face_box(frame, facial_area, label)

            if name != "Unknown":
                attendance_df = mark_attendance(attendance_df, name)

        cv2.imshow("Face Recognition Attendance", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()


def run_image(image_path: str):
    known_encodings, known_names = load_known_encodings()
    frame = cv2.imread(image_path)
    if frame is None:
        raise FileNotFoundError("Image not found")

    results = represent_with_fallback(frame)
    for i, res in enumerate(results, start=1):
        embedding = np.asarray(res.get("embedding", []), dtype=np.float32)
        name, confidence = find_best_match(
            known_encodings, known_names, embedding
        )
        print(f"Face {i}: {name} ({confidence:.2f}%)")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--camera", type=int, default=0)
    parser.add_argument("--image", type=str)
    args = parser.parse_args()

    if args.image:
        run_image(args.image)
    else:
        run_webcam(args.camera)


if __name__ == "__main__":
    main()
