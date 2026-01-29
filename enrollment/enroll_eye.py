import cv2
import numpy as np
import os
import pickle

EYE_TEMPLATE_FILE = "security/eye_template.dat"
MAX_SAMPLES = 20

# Haar cascades
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)
eye_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_eye.xml"
)


def enroll_eye(owner_name):
    print("[EYE] Secure eye enrollment started")
    print("[EYE] Please look straight at the camera with both eyes open")

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise Exception("Webcam could not be accessed.")

    samples = []
    count = 0

    while count < MAX_SAMPLES:
        ret, frame = cap.read()
        if not ret:
            continue

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # -------- FACE DETECTION --------
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)

        if len(faces) == 0:
            cv2.putText(
                frame, "NO FACE DETECTED", (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2
            )
            cv2.imshow("Eye Enrollment", frame)
            cv2.waitKey(1)
            continue

        (x, y, w, h) = faces[0]
        face_gray = gray[y:y+h, x:x+w]
        face_color = frame[y:y+h, x:x+w]

        # -------- EYE DETECTION --------
        eyes = eye_cascade.detectMultiScale(face_gray, 1.3, 5)

        if len(eyes) < 2:
            cv2.putText(
                frame, "TWO EYES REQUIRED", (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2
            )
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 0, 255), 2)
            cv2.imshow("Eye Enrollment", frame)
            cv2.waitKey(1)
            continue

        # Take left & right eyes
        eyes = sorted(eyes, key=lambda e: e[0])[:2]

        eye_features = []

        for (ex, ey, ew, eh) in eyes:
            cv2.rectangle(
                face_color,
                (ex, ey),
                (ex + ew, ey + eh),
                (0, 255, 0),
                2
            )

            eye_roi = face_gray[ey:ey+eh, ex:ex+ew]
            resized_eye = cv2.resize(eye_roi, (50, 50))
            normalized_eye = resized_eye / 255.0
            eye_features.append(normalized_eye.flatten())

        combined_eye_feature = np.concatenate(eye_features)

        samples.append(combined_eye_feature)
        count += 1

        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
        cv2.putText(
            frame,
            f"Enrolling Eyes: {count}/{MAX_SAMPLES}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

        cv2.imshow("Eye Enrollment", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

    if len(samples) < MAX_SAMPLES:
        raise Exception("Eye enrollment failed: insufficient valid samples")

    eye_template = np.mean(np.array(samples), axis=0)

    os.makedirs("security", exist_ok=True)
    with open(EYE_TEMPLATE_FILE, "wb") as f:
        pickle.dump(eye_template, f)

    print(f"[EYE] Secure eye enrollment completed for owner: {owner_name}")
