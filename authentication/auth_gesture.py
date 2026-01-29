import cv2
import mediapipe as mp
import numpy as np
import pickle
import os
from numpy.linalg import norm

GESTURE_TEMPLATE_FILE = "security/gesture_template.dat"
MAX_FRAMES = 30
THRESHOLD = 0.90

# Minimum motion variance threshold
MIN_MOTION_VARIANCE = 1e-4


def cosine_similarity(a, b):
    return np.dot(a, b) / (norm(a) * norm(b))


def auth_gesture():
    if not os.path.exists(GESTURE_TEMPLATE_FILE):
        raise Exception("Gesture template not found. Enrollment required.")

    with open(GESTURE_TEMPLATE_FILE, "rb") as f:
        enrolled_template = pickle.load(f)

    print("[GESTURE AUTH] Gesture authentication started")
    print("[GESTURE AUTH] Please perform the enrolled hand gesture")

    mp_hands = mp.solutions.hands
    mp_drawing = mp.solutions.drawing_utils

    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.7
    )

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise Exception("Webcam could not be accessed.")

    samples = []
    frame_count = 0

    while frame_count < MAX_FRAMES:
        ret, frame = cap.read()
        if not ret:
            continue

        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb)

        if results.multi_hand_landmarks:
            hand_landmarks = results.multi_hand_landmarks[0]
            landmarks = []

            for lm in hand_landmarks.landmark:
                landmarks.extend([lm.x, lm.y, lm.z])

            samples.append(landmarks)
            frame_count += 1

            mp_drawing.draw_landmarks(
                frame,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS
            )

            cv2.putText(
                frame,
                f"Authenticating Gesture: {frame_count}/{MAX_FRAMES}",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2
            )
        else:
            cv2.putText(
                frame,
                "NO HAND DETECTED",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 0, 255),
                2
            )

        cv2.imshow("Gesture Authentication", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    hands.close()

    if len(samples) < MAX_FRAMES:
        print("[GESTURE AUTH] Failed: No valid gesture detected")
        return False, None

    samples_array = np.array(samples)

    # -------- SECURITY CHECK: MOTION PRESENCE --------
    motion_variance = np.var(samples_array, axis=0).mean()

    if motion_variance < MIN_MOTION_VARIANCE:
        print("[GESTURE AUTH] Failed: No real gesture motion detected")
        return False, None

    live_template = np.mean(samples_array, axis=0)

    similarity = cosine_similarity(enrolled_template, live_template)

    if similarity >= THRESHOLD:
        print("[GESTURE AUTH] Gesture verification PASSED")
        return True, similarity
    else:
        print("[GESTURE AUTH] Gesture verification FAILED")
        return False, similarity
