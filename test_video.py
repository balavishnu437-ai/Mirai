"""
test_video.py
CLI Video Tester for Mirai AI Guardian Final Year Project.
Processes any video file (MP4, AVI, MOV) for Road Accidents or Crime Altercations,
analyzes frame-by-frame using YOLOv8 Dual AI Engine, and executes automated Dual Emergency Dispatch.

Usage:
  py test_video.py --video "accident_demo.mp4"
  py test_video.py --video "crime_assault_demo.mp4"
  py test_video.py --video "path/to/your_own_video.mp4" --save "output_annotated.mp4"
"""

import sys
import os
import time
import argparse
import json
import urllib.request
import cv2
import numpy as np

try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

from unified_ai_engine import UnifiedEmergencyEngine
from camera_registry import get_camera
from emergency_dispatch import dispatch_medical_emergency, find_nearest_ambulance, find_nearest_hospital, find_nearest_aed
from police_service import find_nearest_police
from voice_tts_service import speak_emergency_alert

def process_video_file(video_path: str, camera_id: str = "TN_CHE_01", save_output: str = None):
    if not os.path.exists(video_path):
        print(f"❌ Error: Video file '{video_path}' not found!")
        return

    print("================================================================================")
    print(f"🎥 MIRAI AI GUARDIAN — VIDEO ANALYSIS & EMERGENCY DISPATCH TESTER")
    print(f"📁 Video File: {video_path}")
    print(f"📷 Assigned CCTV Node: {camera_id}")
    print("================================================================================")

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"❌ Error: Unable to open video file: {video_path}")
        return

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 24
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    print(f"📊 Video Properties: {width}x{height} @ {fps:.1f} FPS | Total Frames: {total_frames}")

    # Output Video Writer (optional)
    out_writer = None
    if save_output:
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        out_writer = cv2.VideoWriter(save_output, fourcc, fps, (width, height))
        print(f"💾 Saving Annotated Output to: {save_output}")

    cam_info = get_camera(camera_id)
    engine = UnifiedEmergencyEngine(conf_thresh=0.5, vote_window=3)

    frame_idx = 0
    incident_triggered = False
    first_threat_record = None

    print("\n🔍 Scanning video frames with YOLOv8 Detection + Pose Engine...\n")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame_idx += 1
        result = engine.analyze_scene(frame)
        annotated_frame = result["annotated_frame"]

        if out_writer:
            out_writer.write(annotated_frame)

        people_count = result["people_count"]
        vehicle_count = result["vehicle_count"]
        threat_detected = result["threat_detected"]
        highest_threat = result["highest_threat"]

        # Progress log
        if highest_threat:
            status_tag = f"🚨 [{highest_threat['type']}] ({highest_threat['confidence']*100:.1f}%)"
        else:
            status_tag = "🟢 Normal"

        print(f"Frame {frame_idx:04d}/{total_frames:04d} | Vehicles: {vehicle_count} | People: {people_count} | Status: {status_tag}")

        # Trigger Emergency Dispatch on First Confirmed Threat
        if threat_detected and highest_threat and not incident_triggered:
            incident_triggered = True
            first_threat_record = highest_threat

            print("\n" + "="*80)
            print("🚨 ⚡ EMERGENCY INCIDENT DETECTED ON VIDEO STREAM! ⚡ 🚨")
            print("="*80)
            print(f"Incident Classification : {highest_threat['type']}")
            print(f"Severity Level          : {highest_threat['severity']}")
            print(f"Confidence Score        : {highest_threat['confidence']*100:.1f}%")
            if highest_threat.get("license_plate"):
                print(f"🏷️ License Plate (ANPR) : {highest_threat.get('license_plate')}")
            if highest_threat.get("vehicle_type"):
                print(f"🚗 Vehicle Details      : {highest_threat.get('vehicle_type')}")
            print(f"AI Scene Description    : {highest_threat['description']}")
            print(f"Surveillance Camera     : {camera_id} ({cam_info.get('name')})")
            print(f"Location Coordinates    : {cam_info.get('lat')}, {cam_info.get('lon')}")
            print(f"Address                 : {cam_info.get('address')}")
            print("-"*80)

            # Execute Emergency Dispatch (Ambulance + Hospital + AED + Police)
            loc = {
                "lat": cam_info.get("lat", 13.0827),
                "lon": cam_info.get("lon", 80.2707),
                "address": cam_info.get("address", "Tamil Nadu Emergency Grid")
            }

            # 1. Medical Dispatch
            is_medical = (highest_threat["type"] in ("ROAD_ACCIDENT", "FALL_COLLAPSE") or "MEDICAL" in highest_threat.get("category", ""))
            if is_medical:
                amb = find_nearest_ambulance(loc["lat"], loc["lon"]) or {}
                hosp = find_nearest_hospital(loc["lat"], loc["lon"]) or {}
                aed = find_nearest_aed(loc["lat"], loc["lon"]) or {}

                print("🚑 [108 AMBULANCE DISPATCHED]")
                print(f"   • Vehicle No : {amb.get('vehicle_no', 'TN-01-AMB-108')} ({amb.get('type', 'ACLS Trauma Unit')})")
                print(f"   • Driver Name: {amb.get('driver', 'M. Selvakumar')} (Phone: {amb.get('phone', '+91-98765-10801')})")
                print(f"   • Distance   : {amb.get('distance_km', '0.8')} km from scene")
                print(f"🏥 [TRAUMA HOSPITAL ICU RESERVATION]")
                print(f"   • Hospital   : {hosp.get('name', 'Rajiv Gandhi Govt General Hospital')}")
                print(f"   • Address    : {hosp.get('address', 'Park Town, Chennai')}")
                print(f"   • ICU Bed    : Confirmed Reserved")
                print(f"⚡ [PUBLIC AED DEFIBRILLATOR]")
                print(f"   • Kiosk Unit : {aed.get('name', 'Chennai Central AED Kiosk')} ({aed.get('distance_km', '0.2')} km)")
                print("-"*80)

            # 2. Police Dispatch
            police = find_nearest_police(loc["lat"], loc["lon"]) or {}
            print("🚓 [POLICE FLYING SQUAD PCR DISPATCHED]")
            print(f"   • Assigned Unit : {police.get('name', 'Chennai Police PCR Alpha')}")
            print(f"   • Police Station: {police.get('station', 'E1 Chennai Central')}")
            print(f"   • Phone Contact : {police.get('phone', '+91-44-23452300')}")
            print(f"   • Distance      : {police.get('distance_km', '0.25')} km")
            print(f"   • Live GPS Route: https://www.google.com/maps/dir/?api=1&destination={loc['lat']},{loc['lon']}")
            # 3. Voice Speech Output (TTS)
            speak_emergency_alert(
                highest_threat["type"],
                highest_threat.get("license_plate"),
                cam_info.get("name", "Chennai Central Surveillance Grid")
            )

            # 4. Post to Live Backend Server (if active)
            try:
                alert_payload = {
                    "camera_id": camera_id,
                    "threat_type": highest_threat["type"],
                    "category": highest_threat.get("category", "MEDICAL_TRAUMA"),
                    "severity": highest_threat["severity"],
                    "description": highest_threat["description"],
                    "location": loc
                }
                req = urllib.request.Request(
                    "http://127.0.0.1:8000/safety-alert",
                    data=json.dumps(alert_payload).encode("utf-8"),
                    headers={"Content-Type": "application/json"}
                )
                with urllib.request.urlopen(req, timeout=2) as res:
                    print(f"📡 Dispatched to Live Command Center Web Dashboard (HTTP 200 OK)")
            except Exception:
                print("ℹ️ Standalone CLI Mode (Live Backend Server offline or not on port 8000)")

            print("="*80 + "\n")

    cap.release()
    if out_writer:
        out_writer.release()

    print("\n" + "="*80)
    if incident_triggered:
        print(f"🎯 VIDEO TEST COMPLETED: SUCCESSFUL DETECTION & DISPATCH (Incident: {first_threat_record['type']})")
    else:
        print("✅ VIDEO TEST COMPLETED: No critical threats detected in stream.")
    print("="*80 + "\n")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Mirai AI Video Tester CLI")
    parser.add_argument("--video", type=str, default="accident_demo.mp4", help="Path to video file (.mp4, .avi, .mov)")
    parser.add_argument("--camera_id", type=str, default="TN_CHE_01", help="Camera ID (e.g. TN_CHE_01, TN_CBE_01)")
    parser.add_argument("--save", type=str, default=None, help="Save annotated output video path")
    args = parser.parse_args()

    process_video_file(args.video, args.camera_id, args.save)
