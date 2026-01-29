import sounddevice as sd
import numpy as np
import librosa
import pickle
import os
from numpy.linalg import norm

VOICE_TEMPLATE_FILE = "security/voice_template.dat"

SAMPLE_RATE = 16000
DURATION = 4
THRESHOLD = 0.85

# Voice presence threshold (energy-based VAD)
MIN_RMS_ENERGY = 0.01


def cosine_similarity(a, b):
    return np.dot(a, b) / (norm(a) * norm(b))


def auth_voice():
    if not os.path.exists(VOICE_TEMPLATE_FILE):
        raise Exception("Voice template not found. Enrollment required.")

    with open(VOICE_TEMPLATE_FILE, "rb") as f:
        enrolled_template = pickle.load(f)

    print("[VOICE AUTH] Voice authentication started")
    print('[VOICE AUTH] Please say the phrase: "My treasure is protected"')

    audio = sd.rec(
        int(DURATION * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="float32"
    )
    sd.wait(ignore_errors=True)

    audio = audio.flatten()

    # -------- SECURITY CHECK: VOICE PRESENCE --------
    rms_energy = np.sqrt(np.mean(audio ** 2))

    if rms_energy < MIN_RMS_ENERGY:
        print("[VOICE AUTH] Failed: No voice activity detected")
        return False, None

    mfcc = librosa.feature.mfcc(
        y=audio,
        sr=SAMPLE_RATE,
        n_mfcc=13
    )

    live_template = np.mean(mfcc, axis=1)

    similarity = cosine_similarity(enrolled_template, live_template)

    if similarity >= THRESHOLD:
        print("[VOICE AUTH] Voice verification PASSED")
        return True, similarity
    else:
        print("[VOICE AUTH] Voice verification FAILED")
        return False, similarity
