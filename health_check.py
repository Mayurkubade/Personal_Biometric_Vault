import sys
import os

def check_imports():
    try:
        import cv2
        print(f"[OK] OpenCV version: {cv2.__version__}")
        
        import numpy as np
        print(f"[OK] Numpy version: {np.__version__}")
        
        import sounddevice as sd
        print(f"[OK] SoundDevice OK")
        
        import librosa
        print(f"[OK] Librosa version: {librosa.__version__}")
        
        import mediapipe as mp
        print(f"[OK] MediaPipe OK")
        
        import pyttsx3
        print(f"[OK] Pyttsx3 OK")
        
    except ImportError as e:
        print(f"[FAIL] Missing dependency: {e}")
        return False
    return True

def check_cascades():
    import cv2
    face_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    eye_path = cv2.data.haarcascades + "haarcascade_eye.xml"
    
    if not os.path.exists(face_path):
        print(f"[FAIL] Face cascade not found at {face_path}")
    else:
        print(f"[OK] Face cascade found")
        
    if not os.path.exists(eye_path):
        print(f"[FAIL] Eye cascade not found at {eye_path}")
    else:
        print(f"[OK] Eye cascade found")

if __name__ == "__main__":
    print("--- Biometric Vault Health Check ---")
    if check_imports():
        check_cascades()
    print("--- Check Complete ---")
