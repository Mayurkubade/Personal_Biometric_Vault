import cv2
import numpy as np
import os
import pickle
import mediapipe as mp

GESTURE_TEMPLATE_FILE = "security/gesture_template.dat"
MAX_FRAMES = 30


def enroll_gesture(owner_name):
    print("[GESTURE] Gesture enrollment started")
    print("[GESTURE] Please perform your hand gesture in front of the camera")

    # Initialize MediaPipe Hands safely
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

    gesture_samples = []
    frame_count = 0

    while frame_count < MAX_FRAMES:
        ret, frame = cap.read()
        if not ret:
            continue

        frame = cv2.flip(frame, 1)  # mirror view
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb)

        if results.multi_hand_landmarks:
            hand_landmarks = results.multi_hand_landmarks[0]
            landmarks = []

            for lm in hand_landmarks.landmark:
                landmarks.extend([lm.x, lm.y, lm.z])

            gesture_samples.append(landmarks)
            frame_count += 1

            mp_drawing.draw_landmarks(
                frame,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS
            )

            cv2.putText(
                frame,
                f"Capturing Gesture: {frame_count}/{MAX_FRAMES}",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2
            )
        else:
            cv2.putText(
                frame,
                "No hand detected",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 0, 255),
                2
            )

        cv2.imshow("Gesture Enrollment", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    hands.close()

    if len(gesture_samples) < MAX_FRAMES:
        raise Exception("Insufficient gesture data captured.")

    # Create secure gesture template
    gesture_template = np.mean(np.array(gesture_samples), axis=0)

    os.makedirs("security", exist_ok=True)
    with open(GESTURE_TEMPLATE_FILE, "wb") as f:
        pickle.dump(gesture_template, f)

    print(f"[GESTURE] Gesture enrollment completed for owner: {owner_name}")
