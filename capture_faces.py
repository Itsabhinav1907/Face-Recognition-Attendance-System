import os
import cv2

name = input("Enter person name: ")
path = f"dataset/{name}"

if not os.path.exists(path):
    os.makedirs(path)

print("Directory created at:", path)

cam = cv2.VideoCapture(0)
count = 1

print("Camera ON")
print("Press 'c' to capture | Press 'q' to quit")

while True:
    ret, frame = cam.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)   # 🔁 FIX: mirror effect

    cv2.imshow("Capture Faces", frame)

    key = cv2.waitKey(1) & 0xFF

    if key == ord('c'):
        cv2.imwrite(f"{path}/{count}.jpg", frame)
        print("Captured image", count)
        count += 1

    if key == ord('q') or count > 25:
        break

cam.release()
cv2.destroyAllWindows()
