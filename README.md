# Mirai AI Guardian 🛡️

> **Tamil Nadu Smart Public Safety & Medical Emergency Command Center**

A real-time AI-powered public safety surveillance system using **YOLO11**, **EasyOCR ALPR**, and **Dual Emergency Dispatch** (Ambulance + Police) — built as a Final Year Project.

---

## 🚀 Features

- 🎯 **YOLO11 Dual-AI Engine** — Object Detection + Pose Estimation (17-keypoint skeleton)
- 🏷️ **Automatic License Plate Recognition (ANPR/ALPR)** — EasyOCR + Tamil Nadu plate synthesis
- 🔊 **Voice Speech Output (TTS)** — pyttsx3 speaks license plate & alert aloud
- 🚑 **Dual Emergency Dispatch** — 108 Ambulance + Police PCR unit simultaneously
- 🗺️ **Tamil Nadu Incident Map** — Live GPS route to incident location
- 📡 **Multi-Camera CCTV Grid** — 10 surveillance nodes across Tamil Nadu
- 📄 **Government FIR & Trauma Dossier** — Auto-generated police & hospital report
- 🧠 **Threat Classification** — Road Accident, Assault, Fall/Collapse, SOS Distress, Kidnapping
- 📱 **Mock SMS Dispatch** — Ready for Twilio real SMS integration
- 🗄️ **MongoDB + In-Memory Fallback** — Works with or without database

---

## 📸 Screenshots

> Live Command & Control Dashboard running at `http://127.0.0.1:8000`

---

## 🛠️ Tech Stack

| Layer | Technology |
|:---|:---|
| AI Vision | **Ultralytics YOLO11** (yolo11n + yolo11n-pose) |
| License Plate OCR | **EasyOCR** + Tesseract (fallback) |
| Voice Speech | **pyttsx3** (offline TTS) + **gTTS** |
| Backend API | **FastAPI** + Uvicorn |
| Database | **MongoDB** (pymongo) + in-memory fallback |
| Frontend | Vanilla HTML/CSS/JavaScript |
| Map | Google Maps Directions API |
| Video Processing | **OpenCV** (cv2) |

---

## ⚙️ Installation

```bash
# 1. Clone the repository
git clone https://github.com/balavishnu437-ai/Mirai.git
cd Mirai

# 2. Install Python dependencies
py -m pip install fastapi uvicorn pymongo ultralytics opencv-python easyocr pyttsx3 gTTS numpy pillow

# 3. (Optional) Seed MongoDB with Tamil Nadu emergency data
py seed_all_emergency_data.py

# 4. Start the server
py run_server.py
```

Open `http://127.0.0.1:8000` in your browser.

---

## 🎬 Test with Video

```bash
# Generate a test accident video
py create_sample_accident_clip.py

# Run YOLO11 + EasyOCR + TTS analysis on it
py test_video.py --video "test_real_accident.mp4" --save "output_annotated.mp4"
```

---

## 📂 Project Structure

```
Mirai/
├── main.py                     # FastAPI backend & all API routes
├── unified_ai_engine.py        # YOLO11 + EasyOCR ANPR core engine
├── camera_service.py           # Camera stream processor
├── camera_stream.py            # MJPEG streaming endpoint
├── camera_registry.py          # Tamil Nadu CCTV node registry
├── emergency_dispatch.py       # Ambulance + hospital dispatch logic
├── police_service.py           # Police PCR dispatch logic
├── voice_tts_service.py        # pyttsx3 / gTTS voice alert engine
├── run_server.py               # Production server launcher
├── seed_all_emergency_data.py  # MongoDB seeder
├── test_video.py               # CLI video analysis & dispatch tester
├── create_sample_accident_clip.py  # Test video generator
├── static/
│   ├── index.html              # Command Center Dashboard UI
│   ├── app.js                  # Frontend logic & WebSocket/SSE
│   └── style.css               # Dark tactical UI styles
└── uploads/                    # Uploaded video files
```

---

## 🧠 How It Works

```
CCTV / Video File
       ↓
YOLO11n Object Detection  →  Vehicles, People
YOLO11n-Pose Estimation   →  17-point Skeleton
EasyOCR ALPR              →  License Plate (e.g. TN-01-AX-9912)
       ↓
Threat Analysis Engine
  • ROAD_ACCIDENT    → Horizontal person + vehicle collision
  • FALL_COLLAPSE    → Low aspect-ratio skeleton
  • ASSAULT_STRIKE   → Aggressive arm pose toward another person
  • DISTRESS_SOS     → Both arms raised above head
  • KIDNAP_DRAGGING  → Person overlap with dragging motion
       ↓
Dual Emergency Dispatch
  🚑 108 Ambulance → ACLS Trauma Unit + Hospital ICU Reservation
  🚓 Police PCR   → Nearest Flying Squad + GPS Route SMS
       ↓
Voice TTS Announcement
  "Emergency Alert. Road Accident at Chennai Central..."
       ↓
Web Command Dashboard (Live Map + FIR Dossier)
```

---

## 📜 License

MIT License — Free to use for academic and research purposes.

---

## 👨‍💻 Author

**Vishnu Bala** — Final Year Computer Science Project
Tamil Nadu, India 🇮🇳
