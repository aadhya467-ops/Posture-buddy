"""
AI Posture Buddy - Main Entry Point
A smart posture monitoring application using AI with voice alerts

Features:
- Real-time posture detection using MediaPipe
- Desktop notifications (bottom-right corner)
- Voice alerts with customizable settings
- Camera preview with landmark visualization
- Easy calibration and monitoring
"""

import tkinter as tk
import sys
import os

# Add the project root to path if needed
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from main_window import SmartDeskApp
from config import Config

def main():
    """
    Application entry point
    """
    # Create the root window
    root = tk.Tk()
    
    # Set window title and icon
    root.title(Config.APP_NAME)
    
    # Try to set icon (optional - you can add an icon.ico file)
    try:
        icon_path = os.path.join(os.path.dirname(__file__), "icon.ico")
        if os.path.exists(icon_path):
            root.iconbitmap(default=icon_path)
    except:
        pass  # Icon not found, continue without it
    
    # Create the application instance
    app = SmartDeskApp(root)
    
    # Set up cleanup on close
    def on_closing():
        try:
            # Stop monitoring if running
            if app.is_monitoring:
                app.stop_monitoring()
            # Release camera
            if app.camera_running:
                app.camera_running = False
                app.camera_manager.release()
            # Destroy window
            root.destroy()
        except:
            root.destroy()
    
    root.protocol("WM_DELETE_WINDOW", on_closing)
    
    # Start the main event loop
    try:
        root.mainloop()
    except KeyboardInterrupt:
        print("\n👋 Application closed by user")
        root.destroy()
    except Exception as e:
        print(f"❌ Application error: {e}")
        root.destroy()

if __name__ == "__main__":
    print("="*60)
    print("🧘 AI Posture Buddy")
    print("="*60)
    print(f"📌 Version: {Config.APP_VERSION}")
    print("🔊 Voice alerts enabled")
    print("📷 Desktop notifications enabled")
    print("="*60)
    print("\n🚀 Starting application...\n")
    
    # Run the application
    main()
    
    print("\n👋 Application closed. Goodbye!")