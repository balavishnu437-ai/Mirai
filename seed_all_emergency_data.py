"""
seed_all_emergency_data.py
Unified Seeder for Tamil Nadu Emergency Response Infrastructure:
Ambulances, Hospitals, AED Defibrillators, Medical Responders, and Police Patrol Units.
"""

from database import db, ambulances_collection, hospitals_collection

def seed_all():
    # 1. SEED AMBULANCES
    ambulances_data = [
        {
            "ambulance_id": "AMB_CHE_01",
            "vehicle_no": "TN-01-AMB-108",
            "driver": "M. Selvakumar",
            "phone": "+91-98765-10801",
            "type": "Advanced Cardiac Life Support (ACLS)",
            "district": "Chennai",
            "lat": 13.0820,
            "lon": 80.2700,
            "is_available": True,
            "hospital_affiliation": "Rajiv Gandhi Govt General Hospital"
        },
        {
            "ambulance_id": "AMB_CHE_02",
            "vehicle_no": "TN-01-AMB-109",
            "driver": "K. Murugan",
            "phone": "+91-98765-10802",
            "type": "Trauma Emergency Ambulance",
            "district": "Chennai",
            "lat": 13.0420,
            "lon": 80.2335,
            "is_available": True,
            "hospital_affiliation": "Apollo Hospitals Greams Road"
        },
        {
            "ambulance_id": "AMB_CBE_01",
            "vehicle_no": "TN-37-AMB-108",
            "driver": "S. Rajesh",
            "phone": "+91-98765-10803",
            "type": "Critical Care ICU Ambulance",
            "district": "Coimbatore",
            "lat": 11.0175,
            "lon": 76.9565,
            "is_available": True,
            "hospital_affiliation": "KMCH Coimbatore"
        },
        {
            "ambulance_id": "AMB_MDU_01",
            "vehicle_no": "TN-58-AMB-108",
            "driver": "P. Pandian",
            "phone": "+91-98765-10804",
            "type": "Rapid Medical Response Ambulance",
            "district": "Madurai",
            "lat": 9.9190,
            "lon": 78.1190,
            "is_available": True,
            "hospital_affiliation": "Apollo Speciality Hospital Madurai"
        },
        {
            "ambulance_id": "AMB_TRY_01",
            "vehicle_no": "TN-45-AMB-108",
            "driver": "V. Senthil",
            "phone": "+91-98765-10805",
            "type": "Emergency Trauma Unit",
            "district": "Tiruchirappalli",
            "lat": 10.7910,
            "lon": 78.7050,
            "is_available": True,
            "hospital_affiliation": "Cauvery Hospital Trichy"
        }
    ]

    for amb in ambulances_data:
        ambulances_collection.update_one(
            {"ambulance_id": amb["ambulance_id"]},
            {"$set": amb},
            upsert=True
        )

    # 2. SEED HOSPITALS
    hospitals_data = [
        {
            "hospital_id": "HOSP_CHE_01",
            "name": "Rajiv Gandhi Govt General Hospital (Trauma Care)",
            "district": "Chennai",
            "address": "EVR Periyar Salai, Park Town, Chennai, Tamil Nadu 600003",
            "phone": "+91-44-25305000",
            "lat": 13.0815,
            "lon": 80.2760,
            "icu_beds_available": 8,
            "emergency_doctor_on_duty": "Dr. A. Ramanathan (Chief Trauma Surgeon)"
        },
        {
            "hospital_id": "HOSP_CHE_02",
            "name": "Apollo Hospitals - Greams Road",
            "district": "Chennai",
            "address": "21 Greams Lane, Thousand Lights, Chennai, Tamil Nadu 600006",
            "phone": "+91-44-28290200",
            "lat": 13.0585,
            "lon": 80.2520,
            "icu_beds_available": 5,
            "emergency_doctor_on_duty": "Dr. K. Shalini (Emergency Medicine)"
        },
        {
            "hospital_id": "HOSP_CBE_01",
            "name": "Kovai Medical Center and Hospital (KMCH)",
            "district": "Coimbatore",
            "address": "Avinashi Rd, Peelamedu, Coimbatore, Tamil Nadu 641014",
            "phone": "+91-422-4323800",
            "lat": 11.0250,
            "lon": 77.0120,
            "icu_beds_available": 6,
            "emergency_doctor_on_duty": "Dr. M. Natarajan (Trauma Head)"
        },
        {
            "hospital_id": "HOSP_MDU_01",
            "name": "Apollo Speciality Hospitals Madurai",
            "district": "Madurai",
            "address": "Lake View Road, K.K. Nagar, Madurai, Tamil Nadu 625020",
            "phone": "+91-452-2580880",
            "lat": 9.9280,
            "lon": 78.1470,
            "icu_beds_available": 4,
            "emergency_doctor_on_duty": "Dr. S. Karthikeyan"
        }
    ]

    for hosp in hospitals_data:
        hospitals_collection.update_one(
            {"hospital_id": hosp["hospital_id"]},
            {"$set": hosp},
            upsert=True
        )

    # 3. SEED AED DEFIBRILLATORS
    aed_collection = db["aed_devices"]
    aed_data = [
        {
            "aed_id": "AED_CHE_CENTRAL_01",
            "name": "Chennai Central Railway Station Platform 1 AED",
            "location_desc": "Near Station Master Office & Escalator",
            "district": "Chennai",
            "lat": 13.0827,
            "lon": 80.2707,
            "battery_level": "98%",
            "status": "OPERATIONAL"
        },
        {
            "aed_id": "AED_CHE_TNAGAR_01",
            "name": "T. Nagar Bus Terminus Public AED Kiosk",
            "location_desc": "Main Terminal Entrance",
            "district": "Chennai",
            "lat": 13.0418,
            "lon": 80.2341,
            "battery_level": "95%",
            "status": "OPERATIONAL"
        },
        {
            "aed_id": "AED_CBE_01",
            "name": "Gandhipuram Bus Stand Smart AED Box",
            "location_desc": "Platform 2 Emergency Booth",
            "district": "Coimbatore",
            "lat": 11.0168,
            "lon": 76.9558,
            "battery_level": "100%",
            "status": "OPERATIONAL"
        }
    ]

    for aed in aed_data:
        aed_collection.update_one(
            {"aed_id": aed["aed_id"]},
            {"$set": aed},
            upsert=True
        )

    # 4. SEED CERTIFIED RESPONDERS (DOCTORS & NURSES)
    trained_people_collection = db["trained_people"]
    responders_data = [
        {
            "responder_id": "RESP_CHE_01",
            "name": "Dr. Arvind Swaminathan",
            "role": "Trauma Care Specialist & Cardiologist",
            "phone": "+91-94440-12345",
            "hospital": "Rajiv Gandhi Govt General Hospital",
            "priority": 1,
            "is_available": True,
            "lat": 13.0825,
            "lon": 80.2710
        },
        {
            "responder_id": "RESP_CHE_02",
            "name": "Nurse Revathi Sundar",
            "role": "Certified Advanced Life Support Nurse",
            "phone": "+91-94440-67890",
            "hospital": "Apollo Emergency Response",
            "priority": 2,
            "is_available": True,
            "lat": 13.0422,
            "lon": 80.2345
        }
    ]

    for resp in responders_data:
        trained_people_collection.update_one(
            {"responder_id": resp["responder_id"]},
            {"$set": resp},
            upsert=True
        )

    print("✅ All Emergency Medical Infrastructure (Ambulances, Hospitals, AEDs, Doctors) Seeded Successfully!")

if __name__ == "__main__":
    seed_all()
