"""
Core module for AI Posture Buddy
"""

from posture_detector import PostureDetector
from camera_manager import CameraManager
from notification_manager import NotificationManager

__all__ = ['PostureDetector', 'CameraManager', 'NotificationManager']

"""
UI module for AI Posture Buddy
"""

from .main_window import SmartDeskApp
from .widgets import PostureIndicator, StatusBar, ControlButtons

__all__ = ['SmartDeskApp', 'PostureIndicator', 'StatusBar', 'ControlButtons']
"""
Utility module for AI Posture Buddy
"""

from .helpers import *

__all__ = []
"""
Helper utilities
"""

import os

def ensure_directory(path):
    """Ensure directory exists"""
    os.makedirs(path, exist_ok=True)
    return path

def get_timestamp():
    """Get current timestamp as string"""
    from datetime import datetime
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def clamp(value, min_val, max_val):
    """Clamp value between min and max"""
    return max(min_val, min(max_val, value))