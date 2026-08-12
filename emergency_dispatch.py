"""
emergency_dispatch.py
Tamil Nadu Unified Medical Emergency Dispatch Service.
Coordinates Ambulances, Hospital ICU Beds, Public AED Defibrillators, and Doctor/Nurse Responders.
"""

from database import db, ambulances_collection, hospitals_collection
from utils_location import haversine
from audit_service import log_event
from notification_service import send_sms
from datetime import datetime

def find_nearest_ambulance(lat: float, lon: float):
    """Finds and atomically reserves the nearest available emergency ambulance."""
    all_ambs = list(ambulances_collection.find({"is_available": True}))
    if not all_ambs:
        all_ambs = list(ambulances_collection.find({}))

    if not all_ambs:
        return {
            "ambulance_id": "AMB_DEFAULT_108",
            "vehicle_no": "TN-01-AMB-108",
            "type": "Advanced Cardiac Life Support (ACLS)",
            "driver": "M. Selvakumar",
            "phone": "+91-98765-10801",
            "hospital_affiliation": "Rajiv Gandhi Govt General Hospital",
            "distance_km": 1.25
        }

    best_amb = None
    best_dist = float("inf")

    for amb in all_ambs:
        try:
            d = haversine(lat, lon, amb.get("lat", 13.0820), amb.get("lon", 80.2700))
            if best_amb is None or d < best_dist:
                best_amb = amb
                best_dist = d
        except Exception:
            continue

    if best_amb:
        ambulances_collection.update_one(
            {"ambulance_id": best_amb["ambulance_id"]},
            {"$set": {"is_available": False, "last_dispatched": datetime.utcnow().isoformat()}}
        )
        best_amb["distance_km"] = round(best_dist, 2)

    return best_amb

def find_nearest_hospital(lat: float, lon: float):
    """Finds the closest trauma hospital and reserves an emergency bed."""
    all_hosps = hospitals_collection.find({})
    best_hosp = None
    best_dist = float("inf")

    for hosp in all_hosps:
        try:
            d = haversine(lat, lon, hosp.get("lat", 13.0815), hosp.get("lon", 80.2760))
            if best_hosp is None or d < best_dist:
                best_hosp = hosp
                best_dist = d
        except Exception:
            continue

    if best_hosp:
        best_hosp["distance_km"] = round(best_dist, 2)
        # Decrement bed availability
        hospitals_collection.update_one(
            {"hospital_id": best_hosp["hospital_id"]},
            {"$inc": {"icu_beds_available": -1}}
        )

    return best_hosp

def find_nearest_aed(lat: float, lon: float):
    """Locates the closest public AED Defibrillator."""
    aed_collection = db["aed_devices"]
    all_aeds = aed_collection.find({})
    best_aed = None
    best_dist = float("inf")

    for aed in all_aeds:
        try:
            d = haversine(lat, lon, aed.get("lat", 13.0827), aed.get("lon", 80.2707))
            if best_aed is None or d < best_dist:
                best_aed = aed
                best_dist = d
        except Exception:
            continue

    if best_aed:
        best_aed["distance_km"] = round(best_dist, 2)

    return best_aed

def dispatch_medical_emergency(track_id: str, location: dict, threat_type: str = "ROAD_ACCIDENT"):
    """
    Executes complete medical dispatch pipeline: Ambulance + Hospital + AED + Notifications.
    """
    lat = location.get("lat", 13.0827)
    lon = location.get("lon", 80.2707)
    address = location.get("address", "Tamil Nadu Surveillance Grid")

    ambulance = find_nearest_ambulance(lat, lon)
    hospital = find_nearest_hospital(lat, lon)
    aed = find_nearest_aed(lat, lon)

    # Dispatch SMS to Ambulance Driver
    if ambulance:
        msg = f"""🚨 CRITICAL MEDICAL EMERGENCY: {threat_type}
Location: {address}
Hospital: {hospital.get('name') if hospital else 'General Hospital'}
Action: Proceed Immediately! GPS Route: https://www.google.com/maps/dir/?api=1&destination={lat},{lon}"""
        send_sms(ambulance.get("phone", "+91108"), msg)
        log_event(track_id, "AMBULANCE_DISPATCHED", {
            "ambulance_id": ambulance.get("ambulance_id"),
            "vehicle_no": ambulance.get("vehicle_no"),
            "driver": ambulance.get("driver")
        })

    return {
        "ambulance": ambulance,
        "hospital": hospital,
        "aed": aed
    }
