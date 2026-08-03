"""
Notification management for system alerts with voice support
"""
import warnings
import threading
import time
warnings.filterwarnings('ignore')

class NotificationManager:
    """Handles system notifications with desktop popups and voice alerts"""
    
    def __init__(self):
        self.toaster = None
        self.notification_available = False
        self.method = None
        self.voice_engine = None
        self.voice_available = False
        
        # Voice settings
        self.voice_enabled = True
        self.voice_rate = 180  # Words per minute
        self.voice_volume = 1.0  # 0.0 to 1.0
        
        self._setup_notifications()
        self._setup_voice()
    
    def _setup_notifications(self):
        """Initialize notification system with best available method"""
        # Method 1: win10toast (Windows 10/11) - Best for desktop notifications
        try:
            from win10toast import ToastNotifier
            self.toaster = ToastNotifier()
            self.notification_available = True
            self.method = "win10toast"
            print("✅ Win10Toast notifications enabled (bottom-right corner)")
            return
        except ImportError:
            print("⚠️ Win10Toast not available, trying plyer...")
        
        # Method 2: plyer (cross-platform)
        try:
            from plyer import notification
            self.notification_available = True
            self.method = "plyer"
            print("✅ Plyer notifications enabled (cross-platform)")
            return
        except ImportError:
            print("⚠️ Plyer not available. Install with: pip install plyer")
        
        # Method 3: Windows native
        try:
            import ctypes
            self.notification_available = True
            self.method = "windows_native"
            print("✅ Windows native notifications enabled")
        except:
            print("❌ No notification system available")
    
    def _setup_voice(self):
        """Initialize text-to-speech engine"""
        try:
            import pyttsx3
            self.voice_engine = pyttsx3.init()
            
            # Configure voice settings
            self.voice_engine.setProperty('rate', self.voice_rate)
            self.voice_engine.setProperty('volume', self.voice_volume)
            
            # Get available voices and try to find a good one
            voices = self.voice_engine.getProperty('voices')
            if voices:
                # Prefer female voices (often clearer for alerts)
                for voice in voices:
                    if 'female' in voice.name.lower() or 'zira' in voice.name.lower():
                        self.voice_engine.setProperty('voice', voice.id)
                        break
                    elif 'david' in voice.name.lower():
                        # Windows default male voice
                        self.voice_engine.setProperty('voice', voice.id)
            
            self.voice_available = True
            print(f"✅ Voice alerts enabled! Using voice: {self.voice_engine.getProperty('voices')[0].name if voices else 'default'}")
        except Exception as e:
            print(f"⚠️ Voice alerts not available: {e}")
            self.voice_available = False
    
    def send_notification(self, title, message, voice_message=None, urgent=False, show_popup=True):
        """
        Send notification with optional voice alert
        
        Args:
            title: Notification title
            message: Notification message text
            voice_message: Message to speak (if None, uses message)
            urgent: If True, repeats voice alert
            show_popup: If True, shows popup dialog
        """
        # Send desktop notification
        notification_sent = self._send_desktop_notification(title, message)
        
        # Send voice alert if enabled
        if self.voice_enabled and self.voice_available:
            voice_text = voice_message if voice_message else message
            self._speak_alert(voice_text, urgent)
        
        return notification_sent
    
    def _send_desktop_notification(self, title, message):
        """Send desktop notification using best available method"""
        try:
            if self.method == "win10toast" and self.toaster:
                # Win10Toast - shows in bottom-right corner
                self.toaster.show_toast(
                    title,
                    message,
                    duration=8,
                    threaded=True
                )
                print(f"🔔 Desktop notification sent: {title}")
                return True
            
            elif self.method == "plyer":
                from plyer import notification
                notification.notify(
                    title=title,
                    message=message,
                    app_name="AI Posture Buddy",
                    timeout=8
                )
                print(f"🔔 Plyer notification sent: {title}")
                return True
            
            elif self.method == "windows_native":
                import ctypes
                ctypes.windll.user32.MessageBoxW(0, message, title, 0)
                print(f"🔔 Windows native notification sent: {title}")
                return True
            
        except Exception as e:
            print(f"⚠️ Notification error: {e}")
            return False
        
        return False
    
    def _speak_alert(self, message, urgent=False):
        """Speak the alert message with optional repetition"""
        def speak():
            try:
                if urgent:
                    # Repeat the alert for urgent messages
                    for _ in range(3):
                        self.voice_engine.say(message)
                        self.voice_engine.runAndWait()
                        time.sleep(0.5)
                else:
                    self.voice_engine.say(message)
                    self.voice_engine.runAndWait()
            except Exception as e:
                print(f"⚠️ Voice alert error: {e}")
        
        # Run voice in separate thread to not block the UI
        thread = threading.Thread(target=speak, daemon=True)
        thread.start()
    
    def speak_message(self, message, urgent=False):
        """Speak a message without showing notification"""
        if self.voice_enabled and self.voice_available:
            self._speak_alert(message, urgent)
            return True
        return False
    
    def set_voice_settings(self, rate=None, volume=None, enabled=None):
        """Update voice settings"""
        if rate is not None:
            self.voice_rate = rate
            if self.voice_engine:
                self.voice_engine.setProperty('rate', rate)
        
        if volume is not None:
            self.voice_volume = max(0.0, min(1.0, volume))
            if self.voice_engine:
                self.voice_engine.setProperty('volume', self.voice_volume)
        
        if enabled is not None:
            self.voice_enabled = enabled
    
    def test_alert(self):
        """Test the notification and voice system"""
        self.send_notification(
            "🔔 Test Alert",
            "This is a test notification from AI Posture Buddy!",
            "Hello! This is a test of your alert system.",
            urgent=False
        )
        return True