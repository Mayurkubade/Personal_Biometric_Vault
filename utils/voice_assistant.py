import pyttsx3


_engine = None


def _get_engine():
    """
    Lazily create and reuse a single pyttsx3 engine.
    This is much more reliable on Windows than creating
    a new engine in background threads for every call.
    """
    global _engine
    if _engine is None:
        _engine = pyttsx3.init()
        _engine.setProperty("rate", 160)
    return _engine


def speak(text: str) -> None:
    """
    Synchronous, robust voice feedback.

    Using a single shared engine avoids many issues where the
    voice assistant appears "not working" because background
    threads or engine initialization fail silently.
    """
    try:
        engine = _get_engine()
        engine.say(text)
        engine.runAndWait()
    except Exception as e:
        # Surface the problem instead of failing silently
        print(f"[VOICE ASSISTANT ERROR] {e}")
