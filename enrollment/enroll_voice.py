import sounddevice as sd
import numpy as np
import librosa
import os
import pickle

VOICE_TEMPLATE_FILE = "security/voice_template.dat"

SAMPLE_RATE = 16000
DURATION = 4  # seconds
ENROLL_PHRASE = "My treasure is protected"


def enroll_voice(owner_name):
    print("[VOICE] Voice enrollment started")
    print(f"[VOICE] Please clearly say the phrase:")
    print(f'        "{ENROLL_PHRASE}"')

    print("[VOICE] Recording will start now...")

    audio = sd.rec(
        int(DURATION * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="float32"
    )
    sd.wait()

    audio = audio.flatten()

    if len(audio) < SAMPLE_RATE:
        raise Exception("Voice sample too short. Enrollment failed.")

    print("[VOICE] Extracting voice features...")

    mfcc = librosa.feature.mfcc(
        y=audio,
        sr=SAMPLE_RATE,
        n_mfcc=13
    )

    # Aggregate MFCC over time
    voice_template = np.mean(mfcc, axis=1)

    os.makedirs("security", exist_ok=True)
    with open(VOICE_TEMPLATE_FILE, "wb") as f:
        pickle.dump(voice_template, f)

    print(f"[VOICE] Voice enrollment completed for owner: {owner_name}")
