import pyttsx3
import threading

# ==============================
# INIT ENGINE ONCE
# ==============================
_engine = pyttsx3.init()
_engine.setProperty("rate", 160)
_engine.setProperty("volume", 1.0)

_lock = threading.Lock()

# ==============================
# BLOCKING SPEAK (SAFE)
# ==============================
def speak(text):
    with _lock:
        _engine.say(text)
        _engine.runAndWait()

# ==============================
# NON-BLOCKING SPEAK (BEST)
# ==============================
def speak_async(text):
    threading.Thread(target=speak, args=(text,), daemon=True).start()
