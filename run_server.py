"""
run_server.py
Standalone launcher for Mirai AI Guardian Backend.
"""

import sys
import os
import logging

try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

# Suppress the noisy asyncio CancelledError from browser disconnects (this is NORMAL, not a bug)
logging.getLogger("uvicorn.error").setLevel(logging.CRITICAL)

import uvicorn
from main import app

if __name__ == "__main__":
    print("=" * 70)
    print("  🛡️  MIRAI AI GUARDIAN — Production Server")
    print("  📡  URL   : http://127.0.0.1:8000")
    print("  🧠  AI    : YOLO11 Dual-Engine (Object + Pose) + EasyOCR ALPR")
    print("  🔊  TTS   : pyttsx3 Voice Alert (English/Tamil)")
    print("  🗄️  DB    : MongoDB (Karnan_db) with in-memory fallback")
    print("  🚑  Press CTRL+C to stop")
    print("=" * 70)
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="warning")
