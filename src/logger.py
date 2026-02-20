import csv
import os
import cv2
from datetime import datetime

def log_event(event_type, severity):
    if not os.path.exists("reports"): os.makedirs("reports")
    file_path = "reports/logs.csv"
    file_exists = os.path.isfile(file_path)
    
    with open(file_path, "a", newline="") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["Timestamp", "Event", "Severity", "Action"])
        writer.writerow([datetime.now().strftime("%Y-%m-%d %H:%M:%S"), event_type, severity, "POLICE_NOTIFIED"])

def save_evidence(frame):
    if not os.path.exists("reports/evidence"): os.makedirs("reports/evidence")
    timestamp = datetime.now().strftime("%H%M%S")
    filename = f"reports/evidence/SOS_CAPTURE_{timestamp}.jpg"
    cv2.imwrite(filename, frame)
    return filename