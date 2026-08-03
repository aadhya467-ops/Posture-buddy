"""
Posture detection using MediaPipe
"""
import os
import cv2
import numpy as np
from collections import deque
from mediapipe.tasks import python as mp_tasks
from mediapipe.tasks.python import vision
import mediapipe as mp

class PostureDetector:
    """Handles posture detection and analysis"""
    
    def __init__(self, model_path, config):
        self.model_path = model_path
        self.config = config
        self.landmarker = None
        self.baseline_distance = None
        self.distance_history = deque(maxlen=config.SMOOTHING_WINDOW)
        self.slouch_seconds = 0
        self.last_posture_status = "good"
        self.face_only_notification_sent = False
        
        self._setup_mediapipe()
    
    def _setup_mediapipe(self):
        """Initialize MediaPipe pose landmarker"""
        try:
            if self.model_path and os.path.exists(self.model_path):
                print(f"📂 Loading model from: {self.model_path}")
                base_options = mp_tasks.BaseOptions(model_asset_path=self.model_path)
                options = vision.PoseLandmarkerOptions(
                    base_options=base_options,
                    output_segmentation_masks=False,
                    running_mode=vision.RunningMode.IMAGE
                )
                self.landmarker = vision.PoseLandmarker.create_from_options(options)
                print("✅ MediaPipe initialized successfully!")
                return True
            else:
                print("❌ Model file not found!")
                return False
        except Exception as e:
            print(f"❌ MediaPipe initialization error: {e}")
            return False
    
    def detect_pose(self, frame):
        """Detect pose landmarks in frame"""
        if self.landmarker is None:
            return None
        
        try:
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
            return self.landmarker.detect(mp_image)
        except Exception as e:
            print(f"⚠️ Detection error: {e}")
            return None
    
    def get_posture_metric(self, detection_result):
        """Extract posture metric from landmarks"""
        try:
            if not detection_result or not detection_result.pose_landmarks:
                return None
            
            landmarks = detection_result.pose_landmarks[0]
            
            if len(landmarks) < 13:
                return None
            
            # Check visibility
            if (landmarks[0].visibility < self.config.MIN_VISIBILITY_THRESHOLD or
                landmarks[11].visibility < self.config.MIN_VISIBILITY_THRESHOLD or
                landmarks[12].visibility < self.config.MIN_VISIBILITY_THRESHOLD):
                return None
            
            # Calculate vertical distance (nose to shoulders)
            nose_y = landmarks[0].y
            left_shoulder_y = landmarks[11].y
            right_shoulder_y = landmarks[12].y
            avg_shoulder_y = (left_shoulder_y + right_shoulder_y) / 2
            
            return avg_shoulder_y - nose_y
            
        except Exception as e:
            print(f"⚠️ Error getting posture metric: {e}")
            return None
    
    def has_upper_body(self, detection_result):
        """Check if upper body (head and shoulders) is detected"""
        if not detection_result or not detection_result.pose_landmarks:
            return False
        
        landmarks = detection_result.pose_landmarks[0]
        
        if len(landmarks) < 13:
            return False
        
        # Check visibility
        if (landmarks[0].visibility < self.config.MIN_VISIBILITY_THRESHOLD or
            landmarks[11].visibility < self.config.MIN_VISIBILITY_THRESHOLD or
            landmarks[12].visibility < self.config.MIN_VISIBILITY_THRESHOLD):
            return False
        
        # Check shoulder distance
        shoulder_distance = abs(landmarks[11].x - landmarks[12].x)
        if shoulder_distance < self.config.MIN_SHOULDER_DISTANCE:
            return False
        
        return True
    
    def has_face_only(self, detection_result):
        """Check if only face is detected without shoulders"""
        if not detection_result or not detection_result.pose_landmarks:
            return False
        
        landmarks = detection_result.pose_landmarks[0]
        
        if len(landmarks) < 13:
            return False
        
        nose_visible = landmarks[0].visibility >= self.config.MIN_VISIBILITY_THRESHOLD
        left_shoulder_visible = landmarks[11].visibility >= self.config.MIN_VISIBILITY_THRESHOLD
        right_shoulder_visible = landmarks[12].visibility >= self.config.MIN_VISIBILITY_THRESHOLD
        
        return nose_visible and not (left_shoulder_visible and right_shoulder_visible)
    
    def has_partial_upper_body(self, detection_result):
        """Check if only partial upper body is detected"""
        if not detection_result or not detection_result.pose_landmarks:
            return False
        
        landmarks = detection_result.pose_landmarks[0]
        
        if len(landmarks) < 13:
            return False
        
        nose_visible = landmarks[0].visibility >= self.config.MIN_VISIBILITY_THRESHOLD
        left_shoulder_visible = landmarks[11].visibility >= self.config.MIN_VISIBILITY_THRESHOLD
        right_shoulder_visible = landmarks[12].visibility >= self.config.MIN_VISIBILITY_THRESHOLD
        
        if not nose_visible:
            return False
        
        # Only one shoulder visible
        if left_shoulder_visible and not right_shoulder_visible:
            return True
        if right_shoulder_visible and not left_shoulder_visible:
            return True
        
        # Both shoulders visible but too close
        if left_shoulder_visible and right_shoulder_visible:
            shoulder_distance = abs(landmarks[11].x - landmarks[12].x)
            if shoulder_distance < self.config.MIN_SHOULDER_DISTANCE:
                return True
        
        return False
    
    def analyze_posture(self, detection_result):
        """Analyze posture and return status"""
        result = {
            'status': 'unknown',
            'message': '',
            'deviation': 0,
            'slouch_time': 0,
            'direction': ''
        }
        
        if not self.has_upper_body(detection_result):
            return result
        
        current_distance = self.get_posture_metric(detection_result)
        
        if current_distance is None:
            return result
        
        self.distance_history.append(current_distance)
        
        if len(self.distance_history) >= 3:
            smoothed_distance = sum(self.distance_history) / len(self.distance_history)
        else:
            smoothed_distance = current_distance
        
        if self.baseline_distance is None:
            result['status'] = 'not_calibrated'
            result['message'] = 'Calibrate first!'
            return result
        
        # Calculate deviation
        deviation_percent = ((smoothed_distance - self.baseline_distance) / self.baseline_distance) * 100
        direction = "forward" if deviation_percent < 0 else "backward"
        
        is_good_posture = abs(deviation_percent) <= self.config.TOLERANCE_PERCENT * 100
        
        if is_good_posture:
            self.slouch_seconds = 0
            self.last_posture_status = "good"
            result['status'] = 'good'
            result['message'] = 'Perfect posture!'
            result['deviation'] = 0
        else:
            self.slouch_seconds += self.config.MONITOR_INTERVAL
            self.last_posture_status = "bad"
            result['status'] = 'bad'
            result['deviation'] = abs(deviation_percent)
            result['slouch_time'] = self.slouch_seconds
            result['direction'] = direction
            
            if self.slouch_seconds >= self.config.ALERT_THRESHOLD:
                result['status'] = 'alert'
        
        return result
    
    def calibrate(self, frame_getter, frames_to_collect=20):
        """Calibrate posture baseline"""
        distances = []
        
        for i in range(frames_to_collect):
            # Get frame from getter function
            if callable(frame_getter):
                frame = frame_getter()
            else:
                frame = frame_getter
            
            if frame is not None:
                detection_result = self.detect_pose(frame)
                
                if self.has_upper_body(detection_result):
                    distance = self.get_posture_metric(detection_result)
                    if distance is not None:
                        distances.append(distance)
            
            # Small delay between frames
            import time
            time.sleep(0.1)
        
        if len(distances) < 5:
            return False
        
        self.baseline_distance = sum(distances) / len(distances)
        self.distance_history.clear()
        self.slouch_seconds = 0
        self.last_posture_status = "good"
        
        return True
    
    def reset(self):
        """Reset all tracking data"""
        self.baseline_distance = None
        self.distance_history.clear()
        self.slouch_seconds = 0
        self.last_posture_status = "good"
        self.face_only_notification_sent = False