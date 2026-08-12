"""
voice_tts_service.py
Voice Speech Synthesis Engine (TTS) using pyttsx3 & gTTS.
Instantly speaks emergency alerts and extracted license plate numbers aloud.
"""

import threading
import sys

try:
    import pyttsx3
except ImportError:
    pyttsx3 = None

try:
    from gtts import gTTS
except ImportError:
    gTTS = None

_tts_engine = None
_engine_lock = threading.Lock()

def get_tts_engine():
    global _tts_engine
    with _engine_lock:
        if _tts_engine is None and pyttsx3:
            try:
                _tts_engine = pyttsx3.init()
                _tts_engine.setProperty('rate', 165)     # Speech speed
                _tts_engine.setProperty('volume', 0.95)   # Volume
            except Exception as e:
                print(f"⚠ TTS Init Warning: {e}")
                _tts_engine = None
        return _tts_engine

def speak_emergency_alert(threat_type: str, license_plate: str = None, location_name: str = "Tamil Nadu Grid"):
    """
    Synthesizes and speaks aloud the emergency alert and vehicle license plate number.
    Runs asynchronously in a background thread to prevent blocking video processing.
    """
    def _speak_worker():
        plate_spoken = ""
        if license_plate:
            # Spells out characters: "T N 0 1 A X 9 9 1 2"
            clean_plate = license_plate.replace("-", " ").replace(" ", " ")
            plate_spoken = f"Involved vehicle license plate: {' '.join(list(clean_plate.replace(' ', '')))}."

        message = f"Emergency Alert. {threat_type.replace('_', ' ').title()} detected at {location_name}. {plate_spoken} Emergency Ambulance and Police patrol units have been dispatched."

        print(f"\n📢 [VOICE TTS BROADCAST]: \"{message}\"")

        engine = get_tts_engine()
        if engine:
            try:
                engine.say(message)
                engine.runAndWait()
            except Exception as e:
                print(f"⚠ TTS Speak Error: {e}")

    threading.Thread(target=_speak_worker, daemon=True).start()

if __name__ == "__main__":
    speak_emergency_alert("ROAD_ACCIDENT", "TN-01-AX-9912", "Chennai Central Junction")
