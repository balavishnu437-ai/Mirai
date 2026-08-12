"""
main.py
Mirai AI Guardian - Tamil Nadu Smart Police Command & Medical Emergency Dispatch Center.
Real-Time Road Accident Detection, Violence Prevention, and Automated Dual-Dispatch Hub.
"""

import os
import sys
import uuid
import json
import asyncio
import threading
from datetime import datetime
from typing import Dict, Any, Optional

try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from database import db, police_tracks_collection, audit_collection, ambulances_collection, hospitals_collection
from seed_all_emergency_data import seed_all
from police_service import (
    find_nearest_police,
    get_all_police_units,
    dispatch_police_unit,
    mark_police_arrived,
    release_police_unit
)
from police_dispatch import dispatch_police
from emergency_dispatch import dispatch_medical_emergency, find_nearest_ambulance, find_nearest_hospital, find_nearest_aed
from camera_registry import get_next_cameras, get_camera, get_all_cameras
from audit_service import log_event
from camera_stream import router as camera_router
from safety import router as safety_router
from track_update import router as track_router

# =========================
# APP INITIALIZATION
# =========================
app = FastAPI(
    title="Mirai AI Guardian - Unified Command Center",
    description="Real-Time Road Accident, Crime Detection, and Automated Ambulance & Police Dispatch Grid",
    version="2.5.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(camera_router)
app.include_router(safety_router)
app.include_router(track_router)

# Ensure static folder exists & seed data
static_dir = os.path.join(os.path.dirname(__file__), "static")
os.makedirs(static_dir, exist_ok=True)
app.mount("/static", StaticFiles(directory=static_dir), name="static")

try:
    seed_all()
except Exception as e:
    print(f"Seed warning: {e}")

# =====================================
# RESILIENT IN-MEMORY & REDIS STATE
# =====================================
class TrackingStore:
    def __init__(self):
        self.store: Dict[str, dict] = {}
        self.locks: Dict[str, float] = {}
        self.lock_obj = threading.Lock()

    def set_tracking(self, track_id: str, data: dict):
        with self.lock_obj:
            self.store[f"track:{track_id}"] = data

    def get_tracking(self, track_id: str) -> Optional[dict]:
        with self.lock_obj:
            return self.store.get(f"track:{track_id}")

    def lock_track(self, track_id: str, ttl_seconds: int = 15) -> bool:
        with self.lock_obj:
            now = datetime.utcnow().timestamp()
            lock_key = f"lock:{track_id}"
            if lock_key in self.locks and self.locks[lock_key] > now:
                return False
            self.locks[lock_key] = now + ttl_seconds
            return True

    def get_all_active_tracks(self):
        with self.lock_obj:
            return [v for k, v in self.store.items() if k.startswith("track:")]

    def flush(self):
        with self.lock_obj:
            self.store.clear()
            self.locks.clear()

tracking_store = TrackingStore()

try:
    import redis
    redis_client = redis.Redis(host="localhost", port=6379, decode_responses=True, socket_timeout=1)
    redis_client.ping()
    USE_REDIS = True
except Exception:
    USE_REDIS = False
    redis_client = None

def set_tracking(track_id: str, data: dict):
    tracking_store.set_tracking(track_id, data)
    if USE_REDIS and redis_client:
        try:
            redis_client.setex(f"track:{track_id}", 3600, json.dumps(data, default=str))
        except Exception:
            pass

def get_tracking(track_id: str):
    data = tracking_store.get_tracking(track_id)
    if data:
        return data
    if USE_REDIS and redis_client:
        try:
            rdata = redis_client.get(f"track:{track_id}")
            return json.loads(rdata) if rdata else None
        except Exception:
            pass
    return None

def lock_track(track_id: str) -> bool:
    return tracking_store.lock_track(track_id)

# =========================
# WEBSOCKET MANAGER
# =========================
class ConnectionManager:
    def __init__(self):
        self.active_connections = set()
        self.lock = threading.Lock()

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        with self.lock:
            self.active_connections.add(websocket)

    def disconnect(self, websocket: WebSocket):
        with self.lock:
            self.active_connections.discard(websocket)

    async def broadcast(self, message: dict):
        dead = []
        with self.lock:
            targets = list(self.active_connections)

        for conn in targets:
            try:
                await conn.send_json(message)
            except Exception:
                dead.append(conn)

        for d in dead:
            self.disconnect(d)

manager = ConnectionManager()

@app.websocket("/ws/police")
async def police_dashboard_websocket(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        await websocket.send_json({
            "event": "INITIAL_STATE",
            "cameras": get_all_cameras(),
            "police_units": get_all_police_units(),
            "ambulances": [serialize_doc(a) for a in ambulances_collection.find({})],
            "hospitals": [serialize_doc(h) for h in hospitals_collection.find({})],
            "active_tracks": [serialize_doc(t) for t in tracking_store.get_all_active_tracks()]
        })
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception:
        manager.disconnect(websocket)

# =====================================
# UNIFIED EMERGENCY DISPATCH FLOW
# =====================================
async def handle_safety_flow(
    camera_id: str,
    track_id: Optional[str],
    location: dict,
    threat_type: str = "ROAD_ACCIDENT",
    description: str = "Emergency incident detected",
    severity: str = "CRITICAL",
    category: str = "MEDICAL_TRAUMA",
    photo: Optional[str] = None
):
    if not track_id:
        track_id = f"EMG-{uuid.uuid4().hex[:6].upper()}"

    if not lock_track(track_id):
        return {"status": "LOCKED_OR_ALREADY_PROCESSING", "track_id": track_id}

    existing = get_tracking(track_id)
    if existing and existing.get("status") == "RESOLVED":
        return {"status": "INCIDENT_ALREADY_RESOLVED", "track_id": track_id}

    cam_info = get_camera(camera_id)
    lat = location.get("lat") or cam_info.get("lat", 13.0827)
    lon = location.get("lon") or cam_info.get("lon", 80.2707)
    address = location.get("address") or cam_info.get("address", "Tamil Nadu Emergency Grid")

    location_data = {"lat": lat, "lon": lon, "address": address}

    # 1. Dispatch Police Unit
    police = find_nearest_police(lat, lon)
    if police:
        dispatch_police_unit(police["_id"])
        dispatch_police(track_id, police, location_data)

    # 2. Dispatch Medical Infrastructure (Ambulance + Hospital + AED)
    medical_dispatch = dispatch_medical_emergency(track_id, location_data, threat_type)

    ambulance = medical_dispatch.get("ambulance")
    hospital = medical_dispatch.get("hospital")
    aed = medical_dispatch.get("aed")

    tracking_data = {
        "track_id": track_id,
        "status": "ACTIVE",
        "threat_type": threat_type,
        "severity": severity,
        "category": category,
        "description": description,
        "camera_id": camera_id,
        "camera_name": cam_info.get("name", camera_id),
        "location": location_data,
        "assigned_police": police.get("name") if police else "State Control Room",
        "police_phone": police.get("phone") if police else None,
        "assigned_ambulance": ambulance.get("vehicle_no") if ambulance else "TN-108-EMG",
        "ambulance_driver": ambulance.get("driver") if ambulance else "108 Driver",
        "ambulance_phone": ambulance.get("phone") if ambulance else "+91-108",
        "reserved_hospital": hospital.get("name") if hospital else "General Hospital",
        "hospital_beds": hospital.get("icu_beds_available") if hospital else "Reserved",
        "nearest_aed": aed.get("name") if aed else "Station AED Kiosk",
        "photo": photo,
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat()
    }

    set_tracking(track_id, tracking_data)

    # Broadcast to Web Command Center
    await manager.broadcast({
        "event": "THREAT_ALERT",
        "track_id": track_id,
        "threat_type": threat_type,
        "severity": severity,
        "category": category,
        "description": description,
        "camera_id": camera_id,
        "camera_name": cam_info.get("name", camera_id),
        "location": location_data,
        "assigned_police": police.get("name") if police else "Pending",
        "police_phone": police.get("phone") if police else None,
        "assigned_ambulance": ambulance.get("vehicle_no") if ambulance else "TN-108-EMG",
        "ambulance_driver": ambulance.get("driver") if ambulance else "108 Driver",
        "ambulance_phone": ambulance.get("phone") if ambulance else "+91-108",
        "reserved_hospital": hospital.get("name") if hospital else "General Hospital",
        "nearest_aed": aed.get("name") if aed else "Station AED",
        "photo": photo,
        "status": "ACTIVE",
        "timestamp": datetime.utcnow().isoformat()
    })

    return {
        "status": "DISPATCH_CONFIRMED",
        "track_id": track_id,
        "police": police.get("name") if police else "Pending",
        "ambulance": ambulance.get("vehicle_no") if ambulance else "Dispatched",
        "hospital": hospital.get("name") if hospital else "Reserved"
    }

# =========================
# REST API ENDPOINTS
# =========================
@app.get("/")
def root_endpoint():
    index_file = os.path.join(static_dir, "index.html")
    if os.path.exists(index_file):
        return FileResponse(index_file)
    return {
        "service": "Mirai AI Guardian Command Center",
        "status": "ONLINE",
        "version": "2.5.0",
        "dashboard_ui": "/static/index.html",
        "active_cameras": len(get_all_cameras())
    }

@app.get("/api/status")
def api_status():
    return {
        "service": "Mirai AI Guardian Command Center",
        "status": "ONLINE",
        "version": "2.5.0",
        "active_cameras": len(get_all_cameras()),
        "active_police_units": len(get_all_police_units()),
        "ambulances_count": ambulances_collection.count_documents({}),
        "hospitals_count": hospitals_collection.count_documents({})
    }

def serialize_doc(doc):
    if not isinstance(doc, dict):
        return doc
    d = dict(doc)
    if "_id" in d:
        d["_id"] = str(d["_id"])
    return d

@app.get("/api/cameras")
def list_cameras():
    return {"cameras": get_all_cameras()}

@app.get("/api/police-units")
def list_police_units():
    return {"police_units": get_all_police_units()}

@app.get("/api/ambulances")
def list_ambulances():
    return {"ambulances": [serialize_doc(a) for a in ambulances_collection.find({})]}

@app.get("/api/hospitals")
def list_hospitals():
    return {"hospitals": [serialize_doc(h) for h in hospitals_collection.find({})]}

@app.get("/api/tracks")
def list_active_tracks():
    return {"tracks": [serialize_doc(t) for t in tracking_store.get_all_active_tracks()]}

from fastapi import UploadFile, File
import shutil

@app.post("/api/upload-video")
async def upload_video_endpoint(file: UploadFile = File(...)):
    uploads_dir = os.path.join(os.path.dirname(__file__), "uploads")
    os.makedirs(uploads_dir, exist_ok=True)
    
    file_path = os.path.join(uploads_dir, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    return {
        "status": "UPLOAD_SUCCESS",
        "filename": file.filename,
        "file_path": file_path,
        "stream_url": f"/camera/live?video={file.filename}"
    }

@app.post("/safety-alert")
async def safety_alert_endpoint(request: Request):
    try:
        data = await request.json()
    except Exception:
        return {"status": "INVALID_JSON"}

    res = await handle_safety_flow(
        camera_id=data.get("camera_id", "TN_CHE_01"),
        track_id=data.get("track_id"),
        location=data.get("location") or {},
        threat_type=data.get("threat_type", "ROAD_ACCIDENT"),
        description=data.get("description", "Emergency event detected"),
        severity=data.get("severity", "CRITICAL"),
        category=data.get("category", "MEDICAL_TRAUMA"),
        photo=data.get("photo")
    )
    return res

@app.post("/mark-caught")
async def mark_caught_endpoint(request: Request):
    try:
        data = await request.json()
    except Exception:
        return {"status": "INVALID_JSON"}

    track_id = data.get("track_id")
    if not track_id:
        return {"status": "TRACK_ID_REQUIRED"}

    existing = get_tracking(track_id) or {}
    existing["status"] = "RESOLVED"
    existing["resolved_at"] = datetime.utcnow().isoformat()
    set_tracking(track_id, existing)

    # Release assigned resources
    police_id = existing.get("police_unit_id")
    if police_id:
        release_police_unit(police_id)

    log_event(track_id, "INCIDENT_RESOLVED", {"track_id": track_id})

    await manager.broadcast({
        "event": "TRACK_RESOLVED",
        "track_id": track_id,
        "status": "RESOLVED"
    })

    return {"status": "INCIDENT_RESOLVED", "track_id": track_id}

@app.post("/reset")
def reset_endpoint():
    tracking_store.flush()
    for unit in get_all_police_units():
        release_police_unit(unit["_id"])
    return {"status": "SYSTEM_RESET_COMPLETE"}
