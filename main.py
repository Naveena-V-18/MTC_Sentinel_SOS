import cv2
import time
import os
import numpy as np
from src.sos_logic import SOSDetector
from src.report_gen import generate_incident_report

# Initialize
detector = SOSDetector()
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
cap = cv2.VideoCapture(0)

# State Variables
report_done = False
os.makedirs('reports/evidence', exist_ok=True)

# Helper function to build the Hardware-Style Dashboard
def create_driver_dash(is_alert, w_size=800):
    dash = np.zeros((300, w_size, 3), dtype=np.uint8)
    if is_alert:
        # Flashing Red Alert Background
        bg_toggle = (0, 0, 160) if int(time.time() * 4) % 2 == 0 else (0, 0, 40)
        dash[:] = bg_toggle
        cv2.putText(dash, "!!! SILENT SOS SIGNAL DETECTED !!!", (50, 80), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3)
        
        # Negotiation Script Box
        cv2.rectangle(dash, (30, 130), (w_size-30, 260), (255, 255, 255), -1)
        cv2.putText(dash, "INSTRUCTION FOR DRIVER (Negotiation Script):", (50, 160), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
        cv2.putText(dash, "'Attention Passengers: Vehicle safety protocol engaged.'", (50, 200), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
        cv2.putText(dash, "'Live monitoring is active. Police have been alerted.'", (50, 235), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
    else:
        dash[:] = (20, 20, 20) # Sleek Dark Grey
        cv2.putText(dash, "MTC SENTINEL: SYSTEM SECURE", (50, 100), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        # Pulse indicator to show system is alive
        pulse = int(abs(np.sin(time.time() * 2)) * 8)
        cv2.circle(dash, (w_size-60, 100), 10 + pulse, (0, 255, 0), -1)
    return dash

print("--- MTC-SENTINEL: STARTING DUAL-CONSOLE MODE ---")

while cap.isOpened():
    ret, frame = cap.read()
    if not ret: break
    
    # 1. AI Logic Processing
    is_sos = detector.is_sos(frame)
    ai_view = frame.copy()
    h, w, _ = frame.shape
    
    # 2. Driver Dashboard Rendering
    dash_view = create_driver_dash(is_sos, w_size=w)

    if is_sos:
        # Visual cues on the camera feed
        cv2.rectangle(ai_view, (0,0), (w,h), (0,0,255), 10)
        
        # Evidence Extraction
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)
        timestamp = int(time.time())
        
        for i, (x, y, fw, fh) in enumerate(faces):
            cv2.rectangle(ai_view, (x, y), (x+fw, y+fh), (0, 0, 255), 2)
            if not report_done:
                face_crop = frame[y:y+fh, x:x+fw]
                cv2.imwrite(f"reports/evidence/FACE_{timestamp}_{i}.jpg", face_crop)

        if not report_done:
            snapshot_path = f"reports/evidence/INCIDENT_{timestamp}.jpg"
            cv2.imwrite(snapshot_path, ai_view)
            generate_incident_report(timestamp, snapshot_path, "SOS")
            report_done = True
    else:
        report_done = False

    # 3. Stack the windows or show separately
    # Showing separately simulates a real 2-monitor hardware setup
    cv2.imshow("WINDOW 1: AI SURVEILLANCE BRAIN", ai_view)
    cv2.imshow("WINDOW 2: MTC DRIVER CONSOLE", dash_view)

    if cv2.waitKey(1) & 0xFF == ord('q'): break

cap.release()
cv2.destroyAllWindows()