from ultralytics import YOLO
import cv2

class FootboardDetector:
    def __init__(self):
        self.model = YOLO("models/yolov8n.pt") # Ensure this file is in models/
        
    def detect(self, frame):
        h, w, _ = frame.shape
        # Define the Step Zone (Bottom 40% of screen)
        # format: [x1, y1, x2, y2]
        roi = [int(w*0.1), int(h*0.6), int(w*0.9), int(h*0.95)]
        
        results = self.model(frame, classes=[0], conf=0.4, verbose=False)
        is_danger = False
        
        for r in results:
            for box in r.boxes:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                # Track the feet (bottom center of bounding box)
                cx, cy = (x1 + x2) // 2, y2
                
                if roi[0] < cx < roi[2] and roi[1] < cy < roi[3]:
                    is_danger = True
                    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 3)
        
        return is_danger, roi