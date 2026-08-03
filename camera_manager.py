"""
Camera management and frame processing
"""
import cv2
import numpy as np
from typing import Optional, Tuple
import time

class CameraManager:
    """Handles camera operations"""
    
    def __init__(self, config):
        self.config = config
        self.cap = None
        self.is_running = False
        self.frame_count = 0
    
    def open(self, camera_id: int = 0) -> bool:
        """Open camera connection"""
        try:
            self.cap = cv2.VideoCapture(camera_id)
            if not self.cap.isOpened():
                return False
            
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.config.CAMERA_WIDTH)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.config.CAMERA_HEIGHT)
            self.cap.set(cv2.CAP_PROP_FPS, self.config.CAMERA_FPS)
            
            self.is_running = True
            return True
        except Exception as e:
            print(f"❌ Camera open error: {e}")
            return False
    
    def read(self) -> Optional[np.ndarray]:
        """Read a frame from camera"""
        if self.cap is None or not self.cap.isOpened():
            return None
        
        ret, frame = self.cap.read()
        if not ret:
            return None
        
        self.frame_count += 1
        
        # Resize if needed
        if self.config.RESOLUTION_SCALE < 1.0:
            h, w = frame.shape[:2]
            new_h, new_w = int(h * self.config.RESOLUTION_SCALE), int(w * self.config.RESOLUTION_SCALE)
            frame = cv2.resize(frame, (new_w, new_h))
        
        return frame
    
    def get_frame_with_landmarks(self, frame: np.ndarray, detection_result) -> np.ndarray:
        """Draw landmarks on frame"""
        if not detection_result or not detection_result.pose_landmarks:
            return frame
        
        landmarks = detection_result.pose_landmarks[0]
        h, w, _ = frame.shape
        
        # Draw all landmarks
        for idx, landmark in enumerate(landmarks[:33]):
            x = int(landmark.x * w)
            y = int(landmark.y * h)
            
            if 0 <= x < w and 0 <= y < h:
                if idx == 0:  # Nose
                    cv2.circle(frame, (x, y), 6, (0, 0, 255), -1)
                elif idx in [11, 12]:  # Shoulders
                    cv2.circle(frame, (x, y), 6, (255, 0, 0), -1)
                elif idx in [13, 14]:  # Elbows
                    cv2.circle(frame, (x, y), 4, (0, 255, 255), -1)
                elif idx in [15, 16]:  # Wrists
                    cv2.circle(frame, (x, y), 4, (255, 255, 0), -1)
                else:
                    cv2.circle(frame, (x, y), 2, (0, 255, 0), -1)
        
        # Draw lines
        if len(landmarks) > 12:
            nose = (int(landmarks[0].x * w), int(landmarks[0].y * h))
            left_shoulder = (int(landmarks[11].x * w), int(landmarks[11].y * h))
            right_shoulder = (int(landmarks[12].x * w), int(landmarks[12].y * h))
            
            cv2.line(frame, left_shoulder, right_shoulder, (255, 255, 0), 2)
            shoulder_center = ((left_shoulder[0] + right_shoulder[0]) // 2,
                             (left_shoulder[1] + right_shoulder[1]) // 2)
            cv2.line(frame, nose, shoulder_center, (0, 255, 255), 2)
        
        return frame
    
    def get_lighting_level(self, frame: np.ndarray) -> float:
        """Get average brightness of frame"""
        try:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            return gray.mean()
        except:
            return 100.0
    
    def release(self):
        """Release camera resources"""
        if self.cap is not None:
            self.cap.release()
            self.cap = None
        self.is_running = False
    
    def warmup(self, frames: int = 10):
        """Warm up camera"""
        for _ in range(frames):
            self.read()
            time.sleep(0.05)