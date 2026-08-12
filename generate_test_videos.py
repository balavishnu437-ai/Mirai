"""
generate_test_videos.py
Generates realistic demonstration video clips (MP4) for Road Accident and Crime Altercation testing.
"""

import cv2
import numpy as np
import math
import sys

try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

def generate_accident_video(filename="accident_demo.mp4", duration_sec=5, fps=24):
    """
    Generates a 5-second simulated road accident clip:
    - Moving car and motorcycle
    - Collision impact at t=2.5s
    - Motorcyclist falls to ground level
    """
    print(f"🎬 Generating Road Accident Test Clip: {filename}...")
    w, h = 640, 480
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(filename, fourcc, fps, (w, h))

    total_frames = duration_sec * fps

    for i in range(total_frames):
        frame = np.zeros((h, w, 3), dtype=np.uint8)
        frame[:] = (40, 45, 50) # Road tarmac color

        # Road markings
        cv2.line(frame, (0, 240), (w, 240), (255, 255, 255), 2)
        for rx in range(0, w, 40):
            cv2.line(frame, (rx, 340), (rx + 20, 340), (200, 200, 0), 2)

        # Time progress
        t = i / float(fps)

        if t < 2.2:
            # Car moving left to right
            car_x = int(50 + t * 90)
            car_y = 200
            # Motorcyclist moving right to left
            bike_x = int(550 - t * 110)
            bike_y = 260
            person_fallen = False
        else:
            # Post-crash: Car stopped, bike crashed, person on ground
            car_x = int(50 + 2.2 * 90)
            car_y = 200
            bike_x = int(550 - 2.2 * 110)
            bike_y = 260
            person_fallen = True

        # Draw Car (Blue Box)
        cv2.rectangle(frame, (car_x, car_y), (car_x + 90, car_y + 45), (220, 100, 20), -1)
        cv2.putText(frame, "CAR", (car_x + 15, car_y + 28), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

        # Draw Motorcycle & Rider
        if not person_fallen:
            # Motorbike
            cv2.rectangle(frame, (bike_x, bike_y), (bike_x + 45, bike_y + 25), (0, 180, 255), -1)
            # Rider (Upright Person)
            px = bike_x + 15
            py = bike_y - 30
            cv2.circle(frame, (px, py), 12, (255, 220, 180), -1) # Head
            cv2.line(frame, (px, py), (px, py + 30), (0, 255, 100), 4) # Torso
            cv2.line(frame, (px - 15, py + 10), (px + 15, py + 10), (0, 255, 100), 3) # Arms
            cv2.line(frame, (px, py + 30), (px - 10, py + 50), (0, 255, 100), 3) # Legs
            cv2.line(frame, (px, py + 30), (px + 10, py + 50), (0, 255, 100), 3)
        else:
            # Fallen Motorbike
            cv2.rectangle(frame, (bike_x, bike_y + 10), (bike_x + 45, bike_y + 30), (0, 180, 255), -1)
            # Person Fallen Horizontally on Ground (Aspect Ratio w > h)
            fx = bike_x + 40
            fy = bike_y + 35
            cv2.circle(frame, (fx, fy), 10, (255, 220, 180), -1) # Head on ground
            cv2.line(frame, (fx, fy), (fx + 40, fy), (0, 0, 255), 4) # Horizontal Torso
            cv2.line(frame, (fx + 40, fy), (fx + 70, fy + 5), (0, 0, 255), 3) # Legs horizontal
            cv2.line(frame, (fx + 10, fy - 8), (fx + 25, fy - 5), (0, 0, 255), 3) # Arms out

            # Collision impact marker
            cv2.putText(frame, "💥 IMPACT / CRASH", (bike_x - 30, bike_y - 15), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

        out.write(frame)

    out.release()
    print(f"✅ Generated: {filename} ({duration_sec}s, {total_frames} frames)")

def generate_crime_video(filename="crime_assault_demo.mp4", duration_sec=5, fps=24):
    """
    Generates a 5-second simulated physical assault clip:
    - 2 Persons facing each other
    - Attacker throws punches at victim's head/torso at t=2.0s
    - Victim enters distress / defensive shielding posture
    """
    print(f"🎬 Generating Crime / Assault Test Clip: {filename}...")
    w, h = 640, 480
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(filename, fourcc, fps, (w, h))

    total_frames = duration_sec * fps

    for i in range(total_frames):
        frame = np.zeros((h, w, 3), dtype=np.uint8)
        frame[:] = (35, 38, 42) # Dim alley / street background

        t = i / float(fps)

        # Person 1 (Attacker on Left)
        p1_x = 260
        p1_y = 200

        # Person 2 (Victim on Right)
        p2_x = 360
        p2_y = 200

        # Attacker Head & Body
        cv2.circle(frame, (p1_x, p1_y), 15, (255, 200, 180), -1)
        cv2.line(frame, (p1_x, p1_y + 15), (p1_x, p1_y + 70), (255, 100, 100), 4) # Torso
        cv2.line(frame, (p1_x, p1_y + 70), (p1_x - 15, p1_y + 130), (255, 100, 100), 3) # Left Leg
        cv2.line(frame, (p1_x, p1_y + 70), (p1_x + 15, p1_y + 130), (255, 100, 100), 3) # Right Leg

        # Victim Head & Body
        cv2.circle(frame, (p2_x, p2_y), 15, (255, 220, 190), -1)
        cv2.line(frame, (p2_x, p2_y + 15), (p2_x, p2_y + 70), (100, 200, 255), 4) # Torso
        cv2.line(frame, (p2_x, p2_y + 70), (p2_x - 15, p2_y + 130), (100, 200, 255), 3)
        cv2.line(frame, (p2_x, p2_y + 70), (p2_x + 15, p2_y + 130), (100, 200, 255), 3)

        if t < 1.8:
            # Standing normally
            cv2.line(frame, (p1_x, p1_y + 25), (p1_x + 25, p1_y + 50), (255, 100, 100), 3)
            cv2.line(frame, (p2_x, p2_y + 25), (p2_x - 25, p2_y + 50), (100, 200, 255), 3)
        else:
            # Assault / Punch strike motion
            strike_offset = int(math.sin(i * 0.8) * 35)
            # Attacker arm thrusting forward
            cv2.line(frame, (p1_x, p1_y + 25), (p1_x + 60 + strike_offset, p1_y + 15), (255, 0, 0), 4)
            # Victim defensive / shielding hands
            cv2.line(frame, (p2_x, p2_y + 25), (p2_x - 20, p2_y), (0, 255, 255), 4)
            cv2.line(frame, (p2_x, p2_y + 25), (p2_x - 10, p2_y - 10), (0, 255, 255), 4)
            cv2.putText(frame, "🥊 AGGRESSIVE STRIKE", (220, 150), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 0, 255), 2)

        out.write(frame)

    out.release()
    print(f"✅ Generated: {filename} ({duration_sec}s, {total_frames} frames)")

if __name__ == "__main__":
    generate_accident_video("accident_demo.mp4")
    generate_crime_video("crime_assault_demo.mp4")
