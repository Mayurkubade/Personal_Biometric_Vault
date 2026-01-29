import cv2
import numpy as np
import pickle
import os
from numpy.linalg import norm

EYE_TEMPLATE_FILE = "security/eye_template.dat"
THRESHOLD = 0.90
MAX_SAMPLES = 20

# Load Haar cascades
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)
eye_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_eye.xml"
)


def cosine_similarity(a, b):
    return np.dot(a, b) / (norm(a) * norm(b))


def auth_eye():
    if not os.path.exists(EYE_TEMPLATE_FILE):
        raise Exception("Eye template not found. Enrollment required.")

    with open(EYE_TEMPLATE_FILE, "rb") as f:
        enrolled_template = pickle.load(f)

    print("[EYE AUTH] Eye authentication started")
    print("[EYE AUTH] Please look straight at the camera")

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
            cv2.imshow("Eye Authentication", frame)
            cv2.waitKey(1)
            continue

        (x, y, w, h) = faces[0]
        face_roi_gray = gray[y:y+h, x:x+w]
        face_roi_color = frame[y:y+h, x:x+w]

        # -------- EYE DETECTION --------
        eyes = eye_cascade.detectMultiScale(face_roi_gray, 1.3, 5)

        if len(eyes) < 2:
            cv2.putText(
                frame, "TWO EYES REQUIRED", (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2
            )
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 0, 255), 2)
            cv2.imshow("Eye Authentication", frame)
            cv2.waitKey(1)
            continue

        # Sort eyes left → right
        eyes = sorted(eyes, key=lambda e: e[0])[:2]

        eye_features = []

        for (ex, ey, ew, eh) in eyes:
            # Draw GREEN box around each eye
            cv2.rectangle(
                face_roi_color,
                (ex, ey),
                (ex + ew, ey + eh),
                (0, 255, 0),
                2
            )

            eye_roi = face_roi_gray[ey:ey+eh, ex:ex+ew]
            resized_eye = cv2.resize(eye_roi, (50, 50))
            normalized_eye = resized_eye / 255.0
            eye_features.append(normalized_eye.flatten())

        # Combine both eyes into one feature vector
        combined_eye_feature = np.concatenate(eye_features)

        samples.append(combined_eye_feature)
        count += 1

        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
        cv2.putText(
            frame,
            f"Authenticating Eyes: {count}/{MAX_SAMPLES}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

        cv2.imshow("Eye Authentication", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

    # -------- FINAL DECISION --------
    if len(samples) < MAX_SAMPLES:
        print("[EYE AUTH] Failed: Eye presence not validated")
        return False, None

    live_template = np.mean(np.array(samples), axis=0)

    similarity = cosine_similarity(enrolled_template, live_template)

    if similarity >= THRESHOLD:
        print("[EYE AUTH] Eye verification PASSED")
        return True, similarity
    else:
        print("[EYE AUTH] Eye verification FAILED")
        return False, similarity
