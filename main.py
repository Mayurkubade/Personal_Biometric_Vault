import os
import sys
import time

from enrollment.owner_name import get_owner_name
from enrollment.enroll_eye import enroll_eye
from enrollment.enroll_voice import enroll_voice
from enrollment.enroll_gesture import enroll_gesture
from utils.voice_assistant import speak

from authentication.auth_eye import auth_eye
from authentication.auth_voice import auth_voice
from authentication.auth_gesture import auth_gesture

OWNER_FILE = "security/owner_identity.json"
def owner_enrolled():
    return os.path.exists(OWNER_FILE)

def enrollment_flow():
    print("\n[ SYSTEM ] Enrollment mode activated\n")
    speak("Enrollment started")
    time.sleep(1.5)   # allow TTS to finish safely

    owner_name = get_owner_name()

    enroll_eye(owner_name)
    enroll_voice(owner_name)
    enroll_gesture(owner_name)

    print("\n[ SYSTEM ] Enrollment completed successfully")
    print("[ SYSTEM ] Vault is now locked")


def authentication_flow():
    print("\n[ SYSTEM ] Authentication mode activated\n")
    speak("Authentication started")
    time.sleep(1.5)   # allow TTS to finish safely

    eye_ok, _ = auth_eye()
    if not eye_ok:
        print("\n[ VAULT ] ACCESS DENIED")
        return

    voice_ok, _ = auth_voice()
    if not voice_ok:
        print("\n[ VAULT ] ACCESS DENIED")
        return

    gesture_ok, _ = auth_gesture()
    if not gesture_ok:
        print("\n[ VAULT ] ACCESS DENIED")
        speak("Access denied") 
        return

    print("\n===================================")
    print("  VAULT UNLOCKED – ACCESS GRANTED")
    print("===================================")

def main():
    print("===================================")
    print("  PERSONAL AI BIOMETRIC VAULT")
    print("===================================")

    try:
        if not owner_enrolled():
            enrollment_flow()
        else:
            authentication_flow()

    except Exception as e:
        print(f"\n[ ERROR ] {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
