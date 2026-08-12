"""
camera_service.py
Core CCTV Video Stream Processor & Real-Time Threat Dispatcher.
Uses UnifiedEmergencyEngine (YOLOv8 Vehicles + Pose + ANPR) for live webcam and uploaded video stream analysis.
"""

import cv2
import threading
import time
import requests
import base64
import os
import numpy as np

from unified_ai_engine import UnifiedEmergencyEngine
from camera_registry import get_camera

SAFETY_API = "http://127.0.0.1:8000/safety-alert"
COOLDOWN_SECONDS = 15

class VideoProcessor:
    def __init__(self, camera_id="LIVE_LOCAL", source=0):
        self.camera_id = camera_id
        self.source = source
        self.cap = None
        self.lock = threading.Lock()
        self.engine = UnifiedEmergencyEngine(conf_thresh=0.40, vote_window=2)
        self.last_frame = None
        self.last_annotated = None
        self.last_threat = None
        self.last_dispatch_time = 0
        self.is_running = False
        self.camera_info = get_camera(camera_id)

    def start(self):
        if not self.is_running or self.cap is None:
            try:
                # If source is file, verify existence
                if isinstance(self.source, str):
                    if not os.path.exists(self.source):
                        uploads_path = os.path.join(os.path.dirname(__file__), "uploads", os.path.basename(self.source))
                        if os.path.exists(uploads_path):
                            self.source = uploads_path

                self.cap = cv2.VideoCapture(self.source)
                self.is_running = True
            except Exception as e:
                print(f"Error opening camera source {self.source}: {e}")

    def trigger_auto_dispatch(self, threat_info, frame):
        """Asynchronously dispatches emergency payload to FastAPI backend."""
        now = time.time()
        if now - self.last_dispatch_time < COOLDOWN_SECONDS:
            return

        self.last_dispatch_time = now

        photo_b64 = None
        try:
            bx = threat_info.get("box", [0, 0, 100, 100])
            h, w = frame.shape[:2]
            x1, y1 = max(0, bx[0]), max(0, bx[1])
            x2, y2 = min(w, bx[2]), min(h, bx[3])
            crop = frame[y1:y2, x1:x2]
            if crop.size > 0:
                _, buf = cv2.imencode(".jpg", crop)
                photo_b64 = base64.b64encode(buf).decode("utf-8")
        except Exception:
            pass

        payload = {
            "camera_id": self.camera_id,
            "threat_type": threat_info.get("type", "ROAD_ACCIDENT"),
            "category": threat_info.get("category", "MEDICAL_TRAUMA"),
            "severity": threat_info.get("severity", "CRITICAL"),
            "description": threat_info.get("description", "Emergency Incident Detected"),
            "confidence": threat_info.get("confidence", 0.94),
            "license_plate": threat_info.get("license_plate"),
            "vehicle_type": threat_info.get("vehicle_type"),
            "location": {
                "lat": self.camera_info.get("lat", 13.0827),
                "lon": self.camera_info.get("lon", 80.2707),
                "address": self.camera_info.get("address", "Tamil Nadu Emergency Grid")
            },
            "photo": photo_b64
        }

        def _send():
            try:
                res = requests.post(SAFETY_API, json=payload, timeout=3)
                print(f"⚡ [AUTO-DISPATCH] {threat_info['type']} ({threat_info.get('license_plate', 'NO-PLATE')}) Dispatched -> HTTP {res.status_code}")
            except Exception as e:
                print(f"⚠ [AUTO-DISPATCH] Error: {e}")

        threading.Thread(target=_send, daemon=True).start()

    def get_latest_frame(self, annotate=True):
        with self.lock:
            if not self.is_running or self.cap is None or not self.cap.isOpened():
                self.start()

            if not self.cap or not self.cap.isOpened():
                return None, None

            ret, frame = self.cap.read()
            if not ret:
                # Loop video file continuously
                if isinstance(self.source, str):
                    self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    ret, frame = self.cap.read()
                if not ret:
                    return None, None

            self.last_frame = frame

            if annotate:
                result = self.engine.analyze_scene(frame)
                self.last_annotated = result["annotated_frame"]
                self.last_threat = result["highest_threat"]

                if result["threat_detected"] and result["highest_threat"]:
                    self.trigger_auto_dispatch(result["highest_threat"], frame)

                return self.last_annotated, result
            
            return frame, None

    def release(self):
        with self.lock:
            self.is_running = False
            if self.cap:
                try:
                    self.cap.release()
                except Exception:
                    pass
                self.cap = None

active_processors = {}

def get_processor(camera_id="LIVE_LOCAL", source=0) -> VideoProcessor:
    if camera_id not in active_processors:
        active_processors[camera_id] = VideoProcessor(camera_id, source)
    else:
        # If source changed, update source
        proc = active_processors[camera_id]
        if proc.source != source:
            proc.release()
            proc.source = source
            proc.start()
    return active_processors[camera_id]
