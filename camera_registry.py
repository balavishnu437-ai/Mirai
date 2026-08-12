"""
camera_registry.py
Tamil Nadu Public Safety CCTV Network Topology & Registry.
Manages CCTV camera nodes across Chennai, Coimbatore, Madurai, Trichy, Salem, and local streams.
"""

from typing import List, Dict, Optional

# Complete Tamil Nadu Smart Surveillance Node Registry
CAMERA_NODES = {
    "TN_CHE_01": {
        "id": "TN_CHE_01",
        "name": "Chennai Central Railway Station - Main Concourse",
        "district": "Chennai",
        "zone": "Transit Hub",
        "lat": 13.0827,
        "lon": 80.2707,
        "address": "Grand Southern Trunk Rd, Park Town, Chennai, Tamil Nadu 600003",
        "status": "ONLINE",
        "risk_level": "HIGH_DENSITY",
        "police_station": "Chennai Central Railway Police Station (E1)"
    },
    "TN_CHE_02": {
        "id": "TN_CHE_02",
        "name": "T. Nagar Ranganathan Street Commercial Zone",
        "district": "Chennai",
        "zone": "Commercial / Retail",
        "lat": 13.0418,
        "lon": 80.2341,
        "address": "Ranganathan St, T. Nagar, Chennai, Tamil Nadu 600017",
        "status": "ONLINE",
        "risk_level": "HIGH_DENSITY",
        "police_station": "T. Nagar R1 Law & Order Police Station"
    },
    "TN_CHE_03": {
        "id": "TN_CHE_03",
        "name": "Marina Beach Promenade - Light House Zone",
        "district": "Chennai",
        "zone": "Public Promenade",
        "lat": 13.0500,
        "lon": 80.2824,
        "address": "Kamarajar Salai, Triplicane, Chennai, Tamil Nadu 600005",
        "status": "ONLINE",
        "risk_level": "NIGHT_CRITICAL",
        "police_station": "Marina Beach Police Station (D5)"
    },
    "TN_CHE_04": {
        "id": "TN_CHE_04",
        "name": "Anna Nagar 2nd Avenue Roundtana",
        "district": "Chennai",
        "zone": "Urban Intersection",
        "lat": 13.0850,
        "lon": 80.2100,
        "address": "2nd Ave, Anna Nagar, Chennai, Tamil Nadu 600040",
        "status": "ONLINE",
        "risk_level": "MEDIUM",
        "police_station": "Anna Nagar K4 Police Station"
    },
    "TN_CBE_01": {
        "id": "TN_CBE_01",
        "name": "Coimbatore Gandhipuram Central Bus Terminal",
        "district": "Coimbatore",
        "zone": "Transit Hub",
        "lat": 11.0168,
        "lon": 76.9558,
        "address": "Cross Cut Rd, Gandhipuram, Coimbatore, Tamil Nadu 641012",
        "status": "ONLINE",
        "risk_level": "HIGH_DENSITY",
        "police_station": "Gandhipuram B1 Police Station"
    },
    "TN_CBE_02": {
        "id": "TN_CBE_02",
        "name": "Coimbatore RS Puram DB Road",
        "district": "Coimbatore",
        "zone": "Commercial",
        "lat": 11.0086,
        "lon": 76.9450,
        "address": "Diwan Bahadur Rd, RS Puram, Coimbatore, Tamil Nadu 641002",
        "status": "ONLINE",
        "risk_level": "MEDIUM",
        "police_station": "RS Puram B2 Police Station"
    },
    "TN_MDU_01": {
        "id": "TN_MDU_01",
        "name": "Madurai Meenakshi Amman Temple North Gate",
        "district": "Madurai",
        "zone": "Heritage / Tourist",
        "lat": 9.9195,
        "lon": 78.1193,
        "address": "North Chithirai St, Madurai Main, Madurai, Tamil Nadu 625001",
        "status": "ONLINE",
        "risk_level": "HIGH_DENSITY",
        "police_station": "Temple Police Station / Madurai Town B1"
    },
    "TN_TRY_01": {
        "id": "TN_TRY_01",
        "name": "Tiruchirappalli Junction Central Stand",
        "district": "Tiruchirappalli",
        "zone": "Transit Hub",
        "lat": 10.7905,
        "lon": 78.7047,
        "address": "Bharathiyar Salai, Cantonment, Tiruchirappalli, Tamil Nadu 620001",
        "status": "ONLINE",
        "risk_level": "HIGH_DENSITY",
        "police_station": "Trichy Cantonment Police Station"
    },
    "TN_SLM_01": {
        "id": "TN_SLM_01",
        "name": "Salem Central Bus Stand",
        "district": "Salem",
        "zone": "Transit Hub",
        "lat": 11.6643,
        "lon": 78.1460,
        "address": "Meyyanur Bypass Rd, Salem, Tamil Nadu 636004",
        "status": "ONLINE",
        "risk_level": "HIGH_DENSITY",
        "police_station": "Salem Central Police Station"
    },
    "LIVE_LOCAL": {
        "id": "LIVE_LOCAL",
        "name": "Live Operator AI Camera Feed (Webcam)",
        "district": "Chennai",
        "zone": "Live Tactical Stream",
        "lat": 13.0827,
        "lon": 80.2707,
        "address": "Emergency Operations Center, Chennai, Tamil Nadu",
        "status": "ONLINE",
        "risk_level": "REALTIME",
        "police_station": "State Emergency Control Hub"
    }
}

# Cross-Camera Handoff Topology Graph
CAMERA_GRAPH: Dict[str, List[str]] = {
    "TN_CHE_01": ["TN_CHE_02", "TN_CHE_03", "TN_CHE_04"],
    "TN_CHE_02": ["TN_CHE_01", "TN_CHE_03"],
    "TN_CHE_03": ["TN_CHE_01", "TN_CHE_02"],
    "TN_CHE_04": ["TN_CHE_01"],
    "TN_CBE_01": ["TN_CBE_02"],
    "TN_CBE_02": ["TN_CBE_01"],
    "TN_MDU_01": ["TN_CHE_01"],
    "TN_TRY_01": ["TN_SLM_01"],
    "TN_SLM_01": ["TN_TRY_01"],
    "LIVE_LOCAL": ["TN_CHE_01", "TN_CHE_02"]
}

def get_camera(camera_id: str) -> Optional[dict]:
    """Retrieve camera metadata by ID with fallback default."""
    if not camera_id:
        return CAMERA_NODES.get("LIVE_LOCAL")
    return CAMERA_NODES.get(camera_id, {
        "id": camera_id,
        "name": f"Surveillance Node {camera_id}",
        "district": "Tamil Nadu",
        "zone": "Public Zone",
        "lat": 13.0827,
        "lon": 80.2707,
        "address": "Tamil Nadu Surveillance Grid",
        "status": "ONLINE",
        "risk_level": "MONITORED",
        "police_station": "Nearby Patrol Unit"
    })

def get_all_cameras() -> List[dict]:
    """Returns all registered CCTV nodes."""
    return list(CAMERA_NODES.values())

def get_next_cameras(camera_id: str) -> List[str]:
    """
    Returns neighboring cameras for cross-camera Re-ID handoff tracking.
    """
    if not isinstance(camera_id, str) or not camera_id.strip():
        return []
    
    camera_id = camera_id.strip()
    neighbors = CAMERA_GRAPH.get(camera_id, [])
    
    filtered = [cam for cam in neighbors if cam != camera_id and (cam in CAMERA_NODES or cam in CAMERA_GRAPH)]
    filtered.sort()
    return filtered

def register_camera(camera_id: str, camera_data: dict, neighbors: Optional[List[str]] = None) -> None:
    """Dynamically register or update a CCTV node."""
    if not camera_id:
        return
    CAMERA_NODES[camera_id] = {
        "id": camera_id,
        "name": camera_data.get("name", f"CCTV {camera_id}"),
        "district": camera_data.get("district", "Tamil Nadu"),
        "zone": camera_data.get("zone", "General"),
        "lat": float(camera_data.get("lat", 13.0827)),
        "lon": float(camera_data.get("lon", 80.2707)),
        "address": camera_data.get("address", "Tamil Nadu"),
        "status": "ONLINE",
        "risk_level": camera_data.get("risk_level", "NORMAL"),
        "police_station": camera_data.get("police_station", "Nearest Station")
    }
    if neighbors:
        CAMERA_GRAPH[camera_id] = neighbors
