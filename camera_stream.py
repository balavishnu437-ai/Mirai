"""
camera_stream.py
FastAPI Streaming Router for Live CCTV Feeds and Uploaded Video Files with Real-Time YOLOv8 + ANPR Overlays.
"""

import os
import cv2
import threading
import time
import math
import numpy as np
from fastapi import APIRouter, Query
from fastapi.responses import StreamingResponse
from camera_service import get_processor

router = APIRouter(tags=["Camera Streaming"])

STREAM_WIDTH = 720
STREAM_HEIGHT = 480
MAX_FPS = 24

def create_synthetic_frame(camera_id: str, frame_num: int):
    frame = np.zeros((STREAM_HEIGHT, STREAM_WIDTH, 3), dtype=np.uint8)
    frame[:] = (20, 24, 28)

    for x in range(0, STREAM_WIDTH, 40):
        cv2.line(frame, (x, 0), (x, STREAM_HEIGHT), (30, 36, 42), 1)
    for y in range(0, STREAM_HEIGHT, 40):
        cv2.line(frame, (0, y), (STREAM_WIDTH, y), (30, 36, 42), 1)

    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    cv2.putText(frame, f"CCTV NODE: {camera_id} [STANDBY]", (25, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 230, 115), 2)
    cv2.putText(frame, f"AI POSE + ANPR ACTIVE | {timestamp}", (25, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (180, 180, 180), 1)

    center_x = int(STREAM_WIDTH / 2 + math.sin(frame_num * 0.05) * 120)
    center_y = int(STREAM_HEIGHT / 2 + 30)

    head_pos = (center_x, center_y - 60)
    cv2.circle(frame, head_pos, 16, (0, 255, 255), -1)
    cv2.line(frame, head_pos, (center_x, center_y), (0, 255, 100), 3)
    cv2.line(frame, (center_x - 30, center_y - 30), (center_x + 30, center_y - 30), (0, 255, 100), 3)
    cv2.line(frame, (center_x, center_y), (center_x - 25, center_y + 60), (0, 255, 100), 3)
    cv2.line(frame, (center_x, center_y), (center_x + 25, center_y + 60), (0, 255, 100), 3)

    cv2.rectangle(frame, (center_x - 45, center_y - 85), (center_x + 45, center_y + 70), (0, 255, 100), 2)
    cv2.putText(frame, "ID:1 | NORMAL", (center_x - 45, center_y - 95), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 100), 2)

    return frame

def generate_stream_frames(camera_id: str = "LIVE_LOCAL", video_name: str = None):
    source = 0
    base_dir = os.path.dirname(__file__)

    if video_name:
        cand1 = os.path.join(base_dir, "uploads", video_name)
        cand2 = os.path.join(base_dir, video_name)
        if os.path.exists(cand1):
            source = cand1
        elif os.path.exists(cand2):
            source = cand2
        else:
            source = video_name

    processor_key = f"VID_{video_name}" if video_name else camera_id
    processor = get_processor(processor_key, source=source)
    frame_delay = 1.0 / MAX_FPS
    frame_count = 0

    while True:
        start_time = time.time()
        frame, result = processor.get_latest_frame(annotate=True)

        if frame is None:
            frame = create_synthetic_frame(camera_id, frame_count)
            frame_count += 1

        try:
            frame_resized = cv2.resize(frame, (STREAM_WIDTH, STREAM_HEIGHT))
            _, buffer = cv2.imencode(".jpg", frame_resized, [cv2.IMWRITE_JPEG_QUALITY, 85])
            frame_bytes = buffer.tobytes()

            yield (
                b"--frame\r\n"
                b"Content-Type: image/jpeg\r\n\r\n"
                + frame_bytes +
                b"\r\n"
            )
        except Exception as e:
            time.sleep(0.05)
            continue

        elapsed = time.time() - start_time
        sleep_time = frame_delay - elapsed
        if sleep_time > 0:
            time.sleep(sleep_time)

@router.get("/camera/live")
def camera_feed(
    camera_id: str = Query("LIVE_LOCAL", description="Surveillance Camera ID"),
    video: str = Query(None, description="Optional uploaded video file name")
):
    """Streams live MJPEG camera feed or video file with real-time AI bounding boxes and ANPR license plates."""
    return StreamingResponse(
        generate_stream_frames(camera_id, video),
        media_type="multipart/x-mixed-replace; boundary=frame"
    )
