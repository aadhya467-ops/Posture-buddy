"""
Configuration settings for AI Posture Buddy
"""
import os

class Config:
    # Application Settings
    APP_NAME = "AI Posture Buddy"
    APP_VERSION = "1.0.0"
    
    # Camera Settings
    CAMERA_WIDTH = 640
    CAMERA_HEIGHT = 480
    CAMERA_FPS = 30
    FRAME_SKIP = 2
    RESOLUTION_SCALE = 0.6
    PREVIEW_FPS = 20
    
    # Posture Settings
    TOLERANCE_PERCENT = 0.15  # 15% tolerance
    ALERT_THRESHOLD = 3  # seconds before alert
    SMOOTHING_WINDOW = 5
    MONITOR_INTERVAL = 1.0
    
    # Model Settings
    MODEL_URL = "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/1/pose_landmarker_full.task"
    MODEL_FILENAME = "pose_landmarker_full.task"
    
    # UI Settings
    WINDOW_WIDTH = 550
    WINDOW_HEIGHT = 650
    MIN_WINDOW_WIDTH = 400
    MIN_WINDOW_HEIGHT = 550
    
    # Detection Settings
    MIN_STABLE_FRAMES = 3
    MIN_VISIBILITY_THRESHOLD = 0.4
    MIN_SHOULDER_DISTANCE = 0.08
    
    @staticmethod
    def get_model_path():
        """Get model file path with priority"""
        possible_paths = [
            os.path.join(os.getcwd(), "models", Config.MODEL_FILENAME),
            os.path.join(os.getcwd(), Config.MODEL_FILENAME),
            os.path.join(os.path.dirname(os.path.abspath(__file__)), Config.MODEL_FILENAME),
            os.path.join(os.path.expanduser("~"), "Downloads", Config.MODEL_FILENAME),
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                return path
        
        # Default path
        return os.path.join(os.getcwd(), "models", Config.MODEL_FILENAME)