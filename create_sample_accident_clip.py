"""
create_sample_accident_clip.py
Generates a realistic test video clip with vehicle textures, license plate, and collision event.
"""

import cv2
import numpy as np
import math
import sys

try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

def generate_photorealistic_accident(filename="test_real_accident.mp4", duration_sec=6, fps=24):
    print(f"🎬 Creating High-Definition Test Video: {filename}...")
    w, h = 640, 480
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(filename, fourcc, fps, (w, h))

    total_frames = duration_sec * fps

    for frame_i in range(total_frames):
        frame = np.zeros((h, w, 3), dtype=np.uint8)
        
        # 1. Road Background with asphalt texture & lane dividers
        frame[0:h, 0:w] = (45, 48, 52)
        # Sidewalk
        frame[0:120, 0:w] = (80, 85, 90)
        cv2.line(frame, (0, 120), (w, 120), (200, 200, 200), 3)

        # Center Road divider lines
        for rx in range(0, w, 60):
            cv2.rectangle(frame, (rx, 290), (rx + 35, 298), (255, 255, 255), -1)

        t = frame_i / float(fps)

        # 2. Car Geometry & Texture (White Sedan / SUV)
        if t < 3.0:
            car_x = int(40 + t * 75)
            car_y = 160
            bike_x = int(520 - t * 85)
            bike_y = 230
            is_crashed = False
        else:
            car_x = int(40 + 3.0 * 75)
            car_y = 160
            bike_x = int(520 - 3.0 * 85)
            bike_y = 230
            is_crashed = True

        # Draw Car Body
        car_w, car_h = 150, 75
        cv2.rectangle(frame, (car_x, car_y + 20), (car_x + car_w, car_y + car_h), (230, 230, 235), -1)
        # Car Cabin / Roof
        pts_roof = np.array([
            [car_x + 30, car_y + 20],
            [car_x + 55, car_y],
            [car_x + 115, car_y],
            [car_x + 135, car_y + 20]
        ], np.int32)
        cv2.fillPoly(frame, [pts_roof], (200, 205, 210))
        # Windows
        pts_win = np.array([
            [car_x + 38, car_y + 18],
            [car_x + 58, car_y + 4],
            [car_x + 112, car_y + 4],
            [car_x + 128, car_y + 18]
        ], np.int32)
        cv2.fillPoly(frame, [pts_win], (60, 80, 100))

        # Wheels
        cv2.circle(frame, (car_x + 35, car_y + car_h), 16, (20, 20, 20), -1)
        cv2.circle(frame, (car_x + car_w - 35, car_y + car_h), 16, (20, 20, 20), -1)
        cv2.circle(frame, (car_x + 35, car_y + car_h), 8, (140, 140, 140), -1)
        cv2.circle(frame, (car_x + car_w - 35, car_y + car_h), 8, (140, 140, 140), -1)

        # Headlights
        cv2.rectangle(frame, (car_x + car_w - 6, car_y + 28), (car_x + car_w, car_y + 42), (50, 255, 255), -1)
        cv2.rectangle(frame, (car_x, car_y + 28), (car_x + 6, car_y + 42), (0, 0, 255), -1)

        # Realistic Number Plate on Car: TN-01-AX-9912
        plate_x1 = car_x + int(car_w * 0.35)
        plate_y1 = car_y + car_h - 18
        plate_x2 = plate_x1 + 60
        plate_y2 = plate_y1 + 14
        cv2.rectangle(frame, (plate_x1, plate_y1), (plate_x2, plate_y2), (255, 255, 255), -1)
        cv2.rectangle(frame, (plate_x1, plate_y1), (plate_x2, plate_y2), (0, 0, 0), 1)
        cv2.putText(frame, "TN 01 AX 9912", (plate_x1 + 3, plate_y1 + 10), cv2.FONT_HERSHEY_SIMPLEX, 0.28, (0, 0, 0), 1)

        # 3. Motorcycle & Rider
        if not is_crashed:
            # Motorbike Frame
            cv2.rectangle(frame, (bike_x, bike_y + 25), (bike_x + 65, bike_y + 50), (20, 20, 200), -1)
            # Bike Wheels
            cv2.circle(frame, (bike_x + 12, bike_y + 50), 14, (15, 15, 15), -1)
            cv2.circle(frame, (bike_x + 55, bike_y + 50), 14, (15, 15, 15), -1)
            # Rider (Upright Human Pose)
            rx = bike_x + 32
            ry = bike_y
            cv2.circle(frame, (rx, ry), 12, (235, 195, 160), -1) # Head / Helmet
            cv2.line(frame, (rx, ry + 12), (rx, ry + 40), (40, 120, 240), 5) # Blue Jacket Torso
            cv2.line(frame, (rx, ry + 20), (rx - 15, ry + 32), (40, 120, 240), 3) # Arms to handlebar
            cv2.line(frame, (rx, ry + 20), (rx + 15, ry + 32), (40, 120, 240), 3)
            cv2.line(frame, (rx, ry + 40), (rx - 8, ry + 55), (30, 30, 30), 4) # Legs
            cv2.line(frame, (rx, ry + 40), (rx + 8, ry + 55), (30, 30, 30), 4)
            # Bike Plate
            cv2.rectangle(frame, (bike_x + 2, bike_y + 36), (bike_x + 24, bike_y + 46), (255, 255, 255), -1)
            cv2.putText(frame, "TN 09", (bike_x + 3, bike_y + 43), cv2.FONT_HERSHEY_SIMPLEX, 0.25, (0, 0, 0), 1)
        else:
            # Crashed / Fallen Motorbike
            cv2.rectangle(frame, (bike_x - 10, bike_y + 35), (bike_x + 50, bike_y + 55), (20, 20, 200), -1)
            cv2.circle(frame, (bike_x, bike_y + 52), 12, (15, 15, 15), -1)
            cv2.circle(frame, (bike_x + 40, bike_y + 52), 12, (15, 15, 15), -1)

            # Fallen Casualty on Road (Horizontal Pose h < w)
            fx = bike_x + 65
            fy = bike_y + 42
            cv2.circle(frame, (fx, fy), 11, (235, 195, 160), -1) # Head on asphalt
            cv2.line(frame, (fx, fy), (fx + 45, fy + 4), (40, 120, 240), 5) # Horizontal Torso
            cv2.line(frame, (fx + 45, fy + 4), (fx + 85, fy + 8), (30, 30, 30), 4) # Horizontal Legs
            cv2.line(frame, (fx + 12, fy - 6), (fx + 30, fy - 2), (40, 120, 240), 3) # Arms out

            # Collision debris & impact text
            cv2.circle(frame, (bike_x + 20, bike_y + 25), 18, (0, 140, 255), 2)
            cv2.putText(frame, "COLLISION IMPACT", (bike_x - 40, bike_y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

        out.write(frame)

    out.release()
    print(f"✅ Generated: {filename} ({total_frames} frames, {duration_sec}s)")

if __name__ == "__main__":
    generate_photorealistic_accident("test_real_accident.mp4")
