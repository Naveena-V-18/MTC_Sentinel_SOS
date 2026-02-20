import mediapipe as mp
import time
import cv2
import numpy as np

class SOSDetector:
    def __init__(self, model_path='models/hand_landmarker.task'):
        from mediapipe.tasks import python
        from mediapipe.tasks.python import vision
        
        base_options = python.BaseOptions(model_asset_path=model_path)
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            num_hands=1,
            min_hand_detection_confidence=0.6,
            min_hand_presence_confidence=0.6
        )
        self.detector = vision.HandLandmarker.create_from_options(options)
        
        self.state = "SEARCHING" 
        self.palm_time = 0
        self.fist_start_time = 0
        self.trigger_latch = False

    def is_sos(self, frame):
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
        res = self.detector.detect(mp_image)
        
        sos_flag = False

        if res.hand_landmarks:
            lm = res.hand_landmarks[0]
            wrist = lm[0]

            # Visual Debugger: Green dots for judges to see the AI brain
            for pt in lm:
                px, py = int(pt.x * frame.shape[1]), int(pt.y * frame.shape[0])
                cv2.circle(frame, (px, py), 2, (0, 255, 0), -1)

            def get_dist(p1, p2):
                return np.sqrt((p1.x - p2.x)**2 + (p1.y - p2.y)**2)

            # --- BIOMETRIC CHECK ---
            # Fingers folded if tip is closer to wrist than knuckle
            folded = sum(1 for t, k in [(8,5), (12,9), (16,13), (20,17)] 
                         if get_dist(lm[t], wrist) < get_dist(lm[k], wrist))

            # --- EXPERT STATE MACHINE ---
            if folded == 0: # OPEN PALM
                self.state = "PALM_VALIDATED"
                self.palm_time = time.time()
            
            elif folded >= 3 and self.state == "PALM_VALIDATED": # TRANSITION TO FIST
                if time.time() - self.palm_time < 2.0:
                    self.state = "FIST_HOLDING"
                    self.fist_start_time = time.time()
                else:
                    self.state = "SEARCHING"

            elif folded >= 3 and self.state == "FIST_HOLDING": # SUSTAINED HOLD
                if time.time() - self.fist_start_time > 1.2: # 1.2s to prevent child's play
                    sos_flag = True
            
            elif folded < 3 and self.state != "SEARCHING":
                self.state = "SEARCHING"

        # Display state on frame
        cv2.putText(frame, f"SYSTEM: {self.state}", (10, 30), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
        
        return sos_flag