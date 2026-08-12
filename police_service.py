"""
police_service.py
Tamil Nadu Police Emergency Dispatch & Patrol Management Service.
Tracks police stations and rapid response patrol vehicles with dynamic GPS assignment.
"""

from copy import deepcopy
from datetime import datetime, timedelta
from utils_location import haversine

ASSIGNMENT_COOLDOWN_MINUTES = 2

# Tamil Nadu Police Patrol & Rapid Response Units
POLICE_UNITS = [
    {
        "_id": "TN_POL_01",
        "name": "Chennai Police PCR Patrol Alpha (Central)",
        "station": "E1 Chennai Central Station",
        "phone": "+91-44-23452300",
        "lat": 13.0810,
        "lon": 80.2690,
        "status": "AVAILABLE",
        "vehicle_no": "TN-01-G-1001",
        "officer_in_charge": "Insp. R. Sundaram",
        "last_assigned": None
    },
    {
        "_id": "TN_POL_02",
        "name": "T. Nagar Law & Order Flying Squad",
        "station": "R1 T. Nagar Police Station",
        "phone": "+91-44-23452301",
        "lat": 13.0430,
        "lon": 80.2320,
        "status": "AVAILABLE",
        "vehicle_no": "TN-01-G-2045",
        "officer_in_charge": "SI. M. Karthi",
        "last_assigned": None
    },
    {
        "_id": "TN_POL_03",
        "name": "Marina Coastal & Women Safety Patrol",
        "station": "D5 Marina Police Station",
        "phone": "+91-44-23452302",
        "lat": 13.0490,
        "lon": 80.2810,
        "status": "AVAILABLE",
        "vehicle_no": "TN-01-G-3120",
        "officer_in_charge": "Insp. Priya Lakshmi",
        "last_assigned": None
    },
    {
        "_id": "TN_POL_04",
        "name": "Anna Nagar Quick Reaction Team",
        "station": "K4 Anna Nagar Police Station",
        "phone": "+91-44-23452303",
        "lat": 13.0860,
        "lon": 80.2090,
        "status": "AVAILABLE",
        "vehicle_no": "TN-01-G-4450",
        "officer_in_charge": "SI. V. Selvam",
        "last_assigned": None
    },
    {
        "_id": "TN_POL_05",
        "name": "Coimbatore Gandhipuram Emergency PCR",
        "station": "B1 Gandhipuram Police Station",
        "phone": "+91-422-230100",
        "lat": 11.0180,
        "lon": 76.9570,
        "status": "AVAILABLE",
        "vehicle_no": "TN-37-G-1100",
        "officer_in_charge": "Insp. K. Saravanan",
        "last_assigned": None
    },
    {
        "_id": "TN_POL_06",
        "name": "Madurai Temple City Rapid Response",
        "station": "B2 Madurai Town Police Station",
        "phone": "+91-452-253010",
        "lat": 9.9180,
        "lon": 78.1180,
        "status": "AVAILABLE",
        "vehicle_no": "TN-58-G-5001",
        "officer_in_charge": "SI. A. Muthu",
        "last_assigned": None
    },
    {
        "_id": "TN_POL_07",
        "name": "Trichy Cantonment Flying Squad",
        "station": "Trichy Cantonment Police Station",
        "phone": "+91-431-241010",
        "lat": 10.7920,
        "lon": 78.7060,
        "status": "AVAILABLE",
        "vehicle_no": "TN-45-G-7800",
        "officer_in_charge": "Insp. S. Vijay",
        "last_assigned": None
    },
    {
        "_id": "TN_POL_08",
        "name": "Salem Central Emergency Patrol",
        "station": "Salem Town Police Station",
        "phone": "+91-427-221010",
        "lat": 11.6650,
        "lon": 78.1480,
        "status": "AVAILABLE",
        "vehicle_no": "TN-30-G-9021",
        "officer_in_charge": "SI. T. Balan",
        "last_assigned": None
    }
]

def get_all_police_units():
    """Return a list of all police patrol units."""
    return deepcopy(POLICE_UNITS)

def find_nearest_police(lat, lon):
    """
    Finds the closest available police unit based on Haversine distance.
    """
    try:
        lat = float(lat)
        lon = float(lon)
    except (TypeError, ValueError):
        return deepcopy(POLICE_UNITS[0])

    now = datetime.utcnow()
    cooldown_limit = now - timedelta(minutes=ASSIGNMENT_COOLDOWN_MINUTES)

    best = None
    best_dist = float("inf")

    # Priority 1: Check available units not in cooldown
    for unit in POLICE_UNITS:
        if unit.get("status") != "AVAILABLE":
            continue

        last = unit.get("last_assigned")
        if last and last > cooldown_limit:
            continue

        try:
            d = haversine(lat, lon, unit["lat"], unit["lon"])
        except Exception:
            continue

        if best is None or d < best_dist:
            best = unit
            best_dist = d

    # Priority 2: If none available, pick closest unit regardless of busy status
    if not best:
        for unit in POLICE_UNITS:
            try:
                d = haversine(lat, lon, unit["lat"], unit["lon"])
                if best is None or d < best_dist:
                    best = unit
                    best_dist = d
            except Exception:
                continue

    result = deepcopy(best) if best else deepcopy(POLICE_UNITS[0])
    if result:
        result["distance_km"] = round(best_dist, 2)
    return result

def dispatch_police_unit(unit_id):
    """Marks a police unit as dispatched."""
    now = datetime.utcnow()
    for unit in POLICE_UNITS:
        if unit["_id"] == unit_id:
            unit["status"] = "DISPATCHED"
            unit["last_assigned"] = now
            return deepcopy(unit)
    return None

def mark_police_arrived(unit_id):
    """Marks a police unit as arrived on scene."""
    for unit in POLICE_UNITS:
        if unit["_id"] == unit_id:
            unit["status"] = "ON_SCENE"
            return True
    return False

def release_police_unit(unit_id):
    """Resets a police unit to available status."""
    for unit in POLICE_UNITS:
        if unit["_id"] == unit_id:
            unit["status"] = "AVAILABLE"
            return True
    return False
