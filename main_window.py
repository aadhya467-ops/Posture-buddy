"""
Main application window with enhanced notifications and voice feedback
NO POPUP VERSION - All messages shown in status bar with voice
"""
import tkinter as tk
from tkinter import ttk, messagebox, Toplevel, Scale, Checkbutton, BooleanVar
from PIL import Image, ImageTk
import threading
import time
import cv2
import os

from widgets import PostureIndicator, StatusBar, ControlButtons
from posture_detector import PostureDetector
from camera_manager import CameraManager
from notification_manager import NotificationManager
from config import Config

class SmartDeskApp:
    """Main application class - No Popups Version"""
    
    def __init__(self, root):
        self.root = root
        self.config = Config
        
        # Setup window
        self._setup_window()
        
        # Initialize managers
        self.notification_manager = NotificationManager()
        self.camera_manager = CameraManager(self.config)
        self.model_path = self.config.get_model_path()
        self.posture_detector = PostureDetector(self.model_path, self.config)
        
        # Application state
        self.is_monitoring = False
        self.camera_running = False
        self.frame_count = 0
        self.notification_active = False
        self.face_only_notification_sent = False
        self.welcome_message_sent = False
        
        # Setup UI
        self._setup_ui()
        
        # Check model
        self._check_model()
        
        # Send welcome message
        self._send_welcome_message()
        
        # Handle close
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def _setup_window(self):
        """Setup main window"""
        self.root.title(self.config.APP_NAME)
        self.root.geometry(f"{self.config.WINDOW_WIDTH}x{self.config.WINDOW_HEIGHT}")
        self.root.configure(bg='#0a0a0a')
        self.root.minsize(self.config.MIN_WINDOW_WIDTH, self.config.MIN_WINDOW_HEIGHT)
        self.root.resizable(True, True)
        
        # Configure styles
        self._setup_styles()
    
    def _setup_styles(self):
        """Configure ttk styles"""
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure('Title.TLabel',
                       background='#0a0a0a',
                       foreground='#00ff88',
                       font=('Helvetica', 20, 'bold'))
        
        style.configure('Status.TLabel',
                       background='#0a0a0a',
                       foreground='#00ff88',
                       font=('Helvetica', 12))
        
        style.configure('Metric.TLabel',
                       background='#0a0a0a',
                       foreground='#cccccc',
                       font=('Helvetica', 11))
        
        style.configure('Debug.TLabel',
                       background='#0a0a0a',
                       foreground='#666666',
                       font=('Helvetica', 8))
        
        style.configure('TFrame', background='#0a0a0a')
        style.configure('TLabelframe', background='#0a0a0a', foreground='#00ff88')
        style.configure('TLabelframe.Label', background='#0a0a0a', foreground='#00ff88')
        
        style.configure('Modern.TButton',
                       background='#2d2d2d',
                       foreground='#00ff88',
                       borderwidth=0,
                       focuscolor='none',
                       font=('Helvetica', 10, 'bold'),
                       padding=8)
        style.map('Modern.TButton',
                 background=[('active', '#3d3d3d'), ('pressed', '#1d1d1d')],
                 foreground=[('active', '#00ffaa'), ('disabled', '#666666')])
    
    def _send_welcome_message(self):
        """Send welcome voice message"""
        if not self.welcome_message_sent:
            self.welcome_message_sent = True
            self.notification_manager.speak_message(
                "Welcome to AI Posture Buddy! Please click Calibrate to set your posture baseline."
            )
            self.status_bar.update_status("👋 Welcome!", "#00ff88")
            self.status_bar.update_metric("Click 'Calibrate' to start", "#00ff88")
    
    def _setup_ui(self):
        """Create all UI elements"""
        main_container = ttk.Frame(self.root)
        main_container.pack(fill='both', expand=True, padx=15, pady=10)
        
        # Header
        self._create_header(main_container)
        
        # Posture indicator
        self.posture_indicator = PostureIndicator(main_container)
        self.posture_indicator.pack(fill='x', pady=5)
        
        # Status
        self.status_bar = StatusBar(main_container)
        self.status_bar.pack(fill='x', pady=3)
        
        # Camera preview
        self._create_camera_preview(main_container)
        
        # Controls
        self.controls = ControlButtons(main_container, ttk.Style())
        self.controls.pack(pady=8)
        
        # Bind button events
        buttons = self.controls.get_buttons()
        buttons['camera'].config(command=self.toggle_camera)
        buttons['calibrate'].config(command=self.calibrate_posture)
        buttons['start'].config(command=self.start_monitoring)
        buttons['stop'].config(command=self.stop_monitoring)
        buttons['exit'].config(command=self.on_closing)
        
        # Voice settings button
        self.voice_settings_btn = ttk.Button(
            main_container,
            text="🔊 Voice Settings",
            command=self.show_voice_settings,
            style='Modern.TButton'
        )
        self.voice_settings_btn.pack(pady=3)
        
        # Status bar
        self._create_status_bar(main_container)
    
    def _create_header(self, parent):
        """Create header section"""
        header_frame = ttk.Frame(parent)
        header_frame.pack(fill='x', pady=(0, 8))
        
        top_row = ttk.Frame(header_frame)
        top_row.pack(fill='x')
        
        title_label = ttk.Label(top_row,
                               text="🧘 AI Posture Buddy",
                               style='Title.TLabel')
        title_label.pack(side='left')
        
        self.btn_know_about = ttk.Button(top_row,
                                        text="📖",
                                        command=self.show_know_about,
                                        style='Modern.TButton',
                                        width=3)
        self.btn_know_about.pack(side='right', padx=(5,0))
        
        subtitle_label = ttk.Label(header_frame,
                                  text="Your Personal Posture Coach",
                                  style='Debug.TLabel',
                                  font=('Helvetica', 9),
                                  foreground='#888888')
        subtitle_label.pack()
    
    def _create_camera_preview(self, parent):
        """Create camera preview section"""
        preview_frame = ttk.LabelFrame(parent,
                                      text="📷 Camera View",
                                      padding=5)
        preview_frame.pack(pady=5, fill="both", expand=True)
        
        self.camera_label = ttk.Label(preview_frame,
                                     text="👤 Camera preview will appear here",
                                     background='#1a1a1a',
                                     foreground='#666666',
                                     font=('Helvetica', 10),
                                     anchor='center')
        self.camera_label.pack(pady=3, fill='both', expand=True)
    
    def _create_status_bar(self, parent):
        """Create bottom status bar"""
        status_bottom = ttk.Frame(parent)
        status_bottom.pack(pady=3)
        
        self.lighting_label = ttk.Label(status_bottom,
                                       text="💡 Good",
                                       style='Debug.TLabel',
                                       font=('Helvetica', 9),
                                       foreground='#00ff88')
        self.lighting_label.pack(side='left', padx=5)
        
        if self.notification_manager.notification_available:
            self.notif_label = ttk.Label(status_bottom,
                                        text="🔔 Enabled",
                                        style='Debug.TLabel',
                                        font=('Helvetica', 9),
                                        foreground='#00ff88')
        else:
            self.notif_label = ttk.Label(status_bottom,
                                        text="⚠️ No notifications",
                                        style='Debug.TLabel',
                                        font=('Helvetica', 9),
                                        foreground='#ffaa00')
        self.notif_label.pack(side='right', padx=5)
        
        status_bar = ttk.Label(parent,
                              text="💡 Sit up straight! I'm watching 👀",
                              style='Debug.TLabel',
                              font=('Helvetica', 8))
        status_bar.pack(side='bottom', pady=(5, 0))
    
    def show_know_about(self):
        """Show about info in status bar instead of popup"""
        info_text = "📖 AI Posture Buddy v1.0 - Click Calibrate, then Start. Voice alerts enabled!"
        self.status_bar.update_status("📖 Info", "#00ff88")
        self.status_bar.update_metric(info_text, "#cccccc")
        self.notification_manager.speak_message(
            "AI Posture Buddy. Click Calibrate, then Start monitoring. Voice alerts are enabled."
        )
    
    def _check_model(self):
        """Check if model is loaded - NO POPUPS"""
        if self.posture_detector.landmarker is None:
            self.status_bar.update_status("❌ Model Missing!", "#ff4444")
            self.status_bar.update_metric("📥 Downloading model automatically...", "#ffaa00")
            
            # Auto-download without asking
            if self._download_model():
                self.posture_detector._setup_mediapipe()
                if self.posture_detector.landmarker is not None:
                    self.status_bar.update_status("✅ System Ready!", "#00ff88")
                    self.status_bar.update_metric("📋 Ready to calibrate", "#00ff88")
                    self.controls.btn_calibrate.config(state="normal")
                    self.controls.btn_camera.config(state="normal")
                    self.notification_manager.speak_message("Model downloaded successfully. Ready to calibrate.")
                else:
                    self.status_bar.update_status("❌ Model Failed!", "#ff4444")
                    self.status_bar.update_metric("Please download model manually", "#ff4444")
            else:
                self.status_bar.update_status("❌ Download Failed!", "#ff4444")
                self.status_bar.update_metric("Check internet connection", "#ff4444")
                self.notification_manager.speak_message("Model download failed. Please check your internet connection.")
        else:
            self.status_bar.update_status("✅ System Ready!", "#00ff88")
            self.status_bar.update_metric("📋 Ready to calibrate", "#00ff88")
            self.controls.btn_calibrate.config(state="normal")
            self.controls.btn_camera.config(state="normal")
    
    def _download_model(self):
        """Download the model file"""
        import urllib.request
        
        model_dir = os.path.join(os.getcwd(), "models")
        os.makedirs(model_dir, exist_ok=True)
        model_path = os.path.join(model_dir, self.config.MODEL_FILENAME)
        
        print("\n" + "="*50)
        print("📥 Downloading AI model...")
        print("="*50)
        
        try:
            def report_progress(block_num, block_size, total_size):
                downloaded = block_num * block_size
                if total_size > 0:
                    percent = min(100, (downloaded / total_size) * 100)
                    if block_num % 10 == 0:
                        print(f"⏳ Downloading: {percent:.0f}% complete")
                        # Update status bar
                        self.root.after(0, lambda p=percent: self.status_bar.update_metric(
                            f"📥 Downloading... {p:.0f}%", "#ffaa00"
                        ))
            
            urllib.request.urlretrieve(self.config.MODEL_URL, model_path, report_progress)
            self.model_path = model_path
            print("\n✅ Download complete!")
            self.status_bar.update_metric("✅ Model downloaded!", "#00ff88")
            return True
        except Exception as e:
            print(f"\n❌ Download failed: {e}")
            self.status_bar.update_metric(f"❌ Error: {str(e)[:50]}...", "#ff4444")
            return False
    
    def toggle_camera(self):
        """Toggle camera on/off"""
        if self.camera_running:
            self._stop_camera()
        else:
            self._start_camera()
    
    def _start_camera(self):
        """Start camera preview"""
        if not self.camera_manager.open():
            self.status_bar.update_status("❌ Camera Error", "#ff4444")
            self.status_bar.update_metric("Could not access camera", "#ff4444")
            self.notification_manager.speak_message("Camera error. Please check your camera connection.")
            return
        
        self.camera_running = True
        self.controls.btn_camera.config(text="📷 Hide")
        self.status_bar.update_status("📷 Camera Started", "#00ff88")
        self.status_bar.update_metric("Camera preview active", "#00ff88")
        threading.Thread(target=self._camera_preview_loop, daemon=True).start()
    
    def _stop_camera(self):
        """Stop camera preview"""
        self.camera_running = False
        self.controls.btn_camera.config(text="📷 Camera")
        self.camera_manager.release()
        self.camera_label.config(image="", text="👤 Camera preview stopped")
        self.camera_label.image = None
        self.status_bar.update_status("📷 Camera Stopped", "#888888")
        self.status_bar.update_metric("Camera preview closed", "#888888")
    
    def _camera_preview_loop(self):
        """Camera preview loop"""
        try:
            self.camera_manager.warmup()
            
            while self.camera_running:
                frame = self.camera_manager.read()
                if frame is None:
                    time.sleep(0.01)
                    continue
                
                # Detect pose
                detection_result = self.posture_detector.detect_pose(frame)
                
                # Draw landmarks
                if detection_result:
                    frame = self.camera_manager.get_frame_with_landmarks(frame, detection_result)
                    
                    # Update lighting
                    brightness = self.camera_manager.get_lighting_level(frame)
                    if brightness < 50:
                        self.lighting_label.config(text="🌑 Dark!", foreground="#ff4444")
                    else:
                        self.lighting_label.config(text="💡 Good", foreground="#00ff88")
                
                # Convert to PhotoImage
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(frame_rgb)
                img_tk = ImageTk.PhotoImage(image=img)
                
                self.root.after(0, lambda img=img_tk: self._update_camera_image(img))
                
                time.sleep(0.01)
            
        except Exception as e:
            print(f"❌ Camera preview error: {e}")
        finally:
            self._stop_camera()
    
    def _update_camera_image(self, img_tk):
        """Update camera label with image"""
        if self.camera_running:
            self.camera_label.config(image=img_tk)
            self.camera_label.image = img_tk
    
    def calibrate_posture(self):
        """Calibrate posture with voice feedback - NO POPUPS"""
        if not self.camera_running:
            self._start_camera()
            time.sleep(0.5)
        
        self.status_bar.update_status("🔄 Calibrating...", "#ffaa00")
        self.status_bar.update_metric("🧘 Sit straight, show upper body...", "#ffaa00")
        self.posture_indicator.update("⏳ Calibrating", "Sit straight...", 0, "#ffaa00")
        
        # Voice feedback for calibration start
        self.notification_manager.speak_message(
            "Calibrating your posture. Please sit up straight and look at the camera."
        )
        self.root.update()
        
        # Check camera
        if not self.camera_manager.cap or not self.camera_manager.cap.isOpened():
            if not self.camera_manager.open():
                self.notification_manager.speak_message(
                    "Camera error. Please check your camera connection."
                )
                self.status_bar.update_status("❌ Camera Error", "#ff4444")
                self.status_bar.update_metric("Could not access camera", "#ff4444")
                return
        
        # Warm up
        self.camera_manager.warmup()
        
        # Collect samples - pass a frame getter function
        frame_getter = self.camera_manager.read
        
        if self.posture_detector.calibrate(frame_getter):
            self.status_bar.update_status("✅ Calibrated!", "#00ff88")
            self.status_bar.update_metric("🎯 Perfect posture saved! Ready to track!", "#00ff88")
            self.posture_indicator.update("✅ Calibrated!", "Ready to track!", 0, "#00ff88")
            self.controls.btn_start.config(state="normal")
            
            # Voice feedback for successful calibration
            self.notification_manager.send_notification(
                "✅ Calibration Complete!",
                "Posture calibrated successfully! You can now start monitoring.",
                voice_message="Posture calibration complete! You can now start monitoring.",
                urgent=False
            )
        else:
            self.status_bar.update_status("❌ Calibration Failed!", "#ff4444")
            self.status_bar.update_metric("😕 Can't see you clearly. Try again!", "#ff4444")
            self.posture_indicator.update("❌ Failed", "Try again", 0, "#ff4444")
            
            # Voice feedback for failed calibration
            self.notification_manager.speak_message(
                "Calibration failed. Please make sure your head and shoulders are clearly visible."
            )
    
    def start_monitoring(self):
        """Start monitoring with voice feedback - NO POPUPS"""
        self.is_monitoring = True
        self.controls.btn_start.config(state="disabled")
        self.controls.btn_calibrate.config(state="disabled")
        self.controls.btn_camera.config(state="disabled")
        self.controls.btn_stop.config(state="normal")
        
        self.status_bar.update_status("👀 Tracking Started!", "#00ff88")
        self.status_bar.update_metric("🎯 Watching your posture...", "#00ff88")
        self.posture_indicator.update("⏳ Detecting", "Waiting for upper body...", 0, "#ffaa00")
        
        # Voice feedback for monitoring start
        self.notification_manager.send_notification(
            "🔍 Monitoring Started",
            "AI Posture Buddy is now tracking your posture!",
            voice_message="Monitoring started. I will alert you if you slouch.",
            urgent=False
        )
        
        if not self.camera_running:
            self._start_camera()
        
        threading.Thread(target=self._monitor_loop, daemon=True).start()
    
    def _monitor_loop(self):
        """Main monitoring loop"""
        if not self.camera_manager.cap or not self.camera_manager.cap.isOpened():
            self.camera_manager.open()
        
        self.camera_manager.warmup()
        
        stable_frames = 0
        
        while self.is_monitoring:
            start_time = time.time()
            
            frame = self.camera_manager.read()
            if frame is None:
                time.sleep(0.1)
                continue
            
            detection_result = self.posture_detector.detect_pose(frame)
            
            if detection_result:
                has_upper = self.posture_detector.has_upper_body(detection_result)
                
                if has_upper:
                    stable_frames += 1
                    
                    if stable_frames >= self.config.MIN_STABLE_FRAMES:
                        self._process_posture(detection_result)
                    else:
                        self.status_bar.update_status(f"⏳ Detecting... ({stable_frames}/{self.config.MIN_STABLE_FRAMES})", "#ffaa00")
                        self.status_bar.update_metric("👤 Please stay still", "#ffaa00")
                        self.posture_indicator.update("⏳ Detecting", "Stay still...", 0, "#ffaa00")
                else:
                    stable_frames = 0
                    self._handle_no_upper_body(detection_result)
            else:
                stable_frames = 0
                self._handle_no_upper_body(None)
            
            elapsed = time.time() - start_time
            sleep_time = max(0, self.config.MONITOR_INTERVAL - elapsed)
            time.sleep(sleep_time)
        
        self._stop_monitoring()
    
    def _process_posture(self, detection_result):
        """Process posture detection result with voice alerts - NO POPUPS"""
        result = self.posture_detector.analyze_posture(detection_result)
        
        if result['status'] == 'not_calibrated':
            self.status_bar.update_metric("⚠️ Please calibrate first!", "#ffaa00")
            self.status_bar.update_status("⚠️ Calibrate to start", "#ffaa00")
            self.posture_indicator.update("⏳ Not Calibrated", "Calibrate first!", 0, "#ffaa00")
            return
        
        if result['status'] == 'good':
            self.posture_detector.slouch_seconds = 0
            self.status_bar.update_status("✅ Posture: Perfect!", "#00ff88")
            self.status_bar.update_metric("🌟 Great job! Keep it up!", "#00ff88")
            self.posture_indicator.update("✅ Perfect", "Sitting straight!", 0, "#00ff88")
            
            # Give positive feedback when posture improves
            if self.notification_active:
                self.notification_manager.speak_message(
                    "Good job! Your posture is back to normal. Keep it up!"
                )
            
            self.notification_active = False
        
        elif result['status'] in ['bad', 'alert']:
            direction = result['direction']
            deviation = result['deviation']
            slouch_time = result['slouch_time']
            
            if slouch_time >= self.config.ALERT_THRESHOLD:
                self.status_bar.update_status("🚨 Alert: Poor Posture!", "#ff4444")
                self.posture_indicator.update("🚨 Alert", f"Leaning {direction}!", slouch_time, "#ff4444")
                
                if not self.notification_active:
                    # Create clear alert message
                    alert_message = f"You are leaning {direction} by {deviation:.1f} percent!"
                    
                    # Send notification with voice - NO POPUP
                    self.notification_manager.send_notification(
                        "🚨 Posture Alert!",
                        alert_message,
                        voice_message=f"Posture alert! {alert_message} Please sit up straight immediately!",
                        urgent=True  # This repeats the voice alert
                    )
                    
                    # 🚫 NO POPUP - Just status bar update
                    self.status_bar.update_metric(f"🚨 {alert_message}", "#ff4444")
                    
                    self.notification_active = True
                    self.root.after(5000, lambda: setattr(self, 'notification_active', False))
            
            elif slouch_time >= 2:
                self.status_bar.update_status("⚠️ Warning: Adjust Posture", "#ffaa00")
                self.posture_indicator.update("⚠️ Warning", f"Leaning {direction}", slouch_time, "#ffaa00")
                
                # Early warning with voice alert
                if slouch_time >= 2.5 and not self.notification_active:
                    warning_message = f"You are starting to lean {direction}. Please adjust your posture."
                    
                    self.notification_manager.send_notification(
                        "⚠️ Posture Warning",
                        warning_message,
                        voice_message=warning_message,
                        urgent=False
                    )
                    self.notification_active = True
                    self.root.after(3000, lambda: setattr(self, 'notification_active', False))
            
            else:
                self.status_bar.update_status("🔴 Bad Posture!", "#ffaa00")
                self.posture_indicator.update("🔴 Bad", f"Leaning {direction}", slouch_time, "#ffaa00")
                
                # First sign of bad posture - gentle reminder
                if slouch_time >= 1.5 and not self.notification_active:
                    self.notification_manager.speak_message(
                        f"Slight slouching detected. You're leaning {direction}. Sit up straight."
                    )
                    self.notification_active = True
                    self.root.after(2000, lambda: setattr(self, 'notification_active', False))
            
            self.status_bar.update_metric(f"🔴 {direction}! ({slouch_time:.1f}s, {deviation:.1f}%)", "#ffaa00")
    
    def _handle_no_upper_body(self, detection_result):
        """Handle case when no upper body is detected with voice feedback - NO POPUPS"""
        if detection_result is None:
            self.status_bar.update_metric("👤 Show head & shoulders", "#ffaa00")
            self.status_bar.update_status("⏳ Waiting...", "#ffaa00")
            self.posture_indicator.update("⏳ Waiting", "Show upper body", 0, "#666666")
            return
        
        if self.posture_detector.has_face_only(detection_result):
            self.status_bar.update_metric("📷 Only face! Show shoulders", "#ffaa00")
            self.status_bar.update_status("⚠️ Adjust camera", "#ffaa00")
            self.posture_indicator.update("📷 Face Only", "Show shoulders!", 0, "#ffaa00")
            
            if not self.posture_detector.face_only_notification_sent:
                self.posture_detector.face_only_notification_sent = True
                self.notification_manager.send_notification(
                    "📷 Camera Adjustment",
                    "Only your face is visible! Please step back.",
                    voice_message="Only your face is visible. Please step back so I can see your shoulders.",
                    urgent=False
                )
                # 🚫 NO POPUP - Status bar only
        
        elif self.posture_detector.has_partial_upper_body(detection_result):
            self.status_bar.update_metric("📷 Partial view! Both shoulders", "#ffaa00")
            self.status_bar.update_status("⚠️ Adjust camera", "#ffaa00")
            self.posture_indicator.update("📷 Partial", "Show both shoulders", 0, "#ffaa00")
            
            if not self.posture_detector.face_only_notification_sent:
                self.posture_detector.face_only_notification_sent = True
                self.notification_manager.send_notification(
                    "📷 Camera Adjustment",
                    "Your shoulders aren't fully visible!",
                    voice_message="Please adjust your camera so both shoulders are visible.",
                    urgent=False
                )
        
        else:
            self.status_bar.update_metric("👤 Show head & shoulders", "#ffaa00")
            self.status_bar.update_status("⏳ Waiting...", "#ffaa00")
            self.posture_indicator.update("⏳ Waiting", "Show upper body", 0, "#666666")
            self.posture_detector.face_only_notification_sent = False
    
    def stop_monitoring(self):
        """Stop monitoring with voice feedback - NO POPUPS"""
        self.is_monitoring = False
        self.controls.btn_start.config(state="normal")
        self.controls.btn_calibrate.config(state="normal")
        self.controls.btn_camera.config(state="normal")
        self.controls.btn_stop.config(state="disabled")
        
        self.status_bar.update_status("⏹ Stopped", "#00ff88")
        self.status_bar.update_metric("📋 Ready to start again", "#00ff88")
        self.posture_indicator.update("⏹ Stopped", "Ready to start", 0, "#666666")
        
        # Voice feedback for stopping
        self.notification_manager.speak_message(
            "Monitoring stopped. Take a break and stretch!"
        )
        
        self.posture_detector.reset()
        self.notification_active = False
        
        if self.camera_manager.cap is not None:
            self.camera_manager.release()
    
    def _stop_monitoring(self):
        """Internal stop monitoring"""
        self.root.after(0, self.stop_monitoring)
    
    def show_voice_settings(self):
        """Show voice settings dialog - NO POPUPS"""
        settings_window = Toplevel(self.root)
        settings_window.title("🔊 Voice Alert Settings")
        settings_window.geometry("400x350")
        settings_window.configure(bg='#0a0a0a')
        settings_window.resizable(False, False)
        
        # Center the window
        settings_window.transient(self.root)
        settings_window.grab_set()
        
        # Main frame
        main_frame = ttk.Frame(settings_window)
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Enable voice checkbox
        voice_enabled_var = BooleanVar(value=self.notification_manager.voice_enabled)
        
        ttk.Label(
            main_frame,
            text="🔊 Voice Alerts",
            font=('Helvetica', 14, 'bold'),
            foreground='#00ff88',
            background='#0a0a0a'
        ).pack(pady=(0, 15))
        
        enable_check = ttk.Checkbutton(
            main_frame,
            text="Enable Voice Alerts",
            variable=voice_enabled_var,
            command=lambda: self.notification_manager.set_voice_settings(
                enabled=voice_enabled_var.get()
            )
        )
        enable_check.pack(pady=5)
        
        # Rate slider
        ttk.Label(
            main_frame,
            text="Speaking Speed",
            foreground='#cccccc',
            background='#0a0a0a'
        ).pack(pady=(15, 5))
        
        rate_var = tk.IntVar(value=self.notification_manager.voice_rate)
        rate_slider = ttk.Scale(
            main_frame,
            from_=100,
            to=300,
            orient='horizontal',
            variable=rate_var,
            command=lambda v: self.notification_manager.set_voice_settings(
                rate=int(float(v))
            )
        )
        rate_slider.pack(fill='x', padx=10)
        
        rate_label = ttk.Label(
            main_frame,
            text=f"{rate_var.get()} words/min",
            foreground='#00ff88',
            background='#0a0a0a'
        )
        rate_label.pack()
        
        # Volume slider
        ttk.Label(
            main_frame,
            text="Volume",
            foreground='#cccccc',
            background='#0a0a0a'
        ).pack(pady=(15, 5))
        
        volume_var = tk.DoubleVar(value=self.notification_manager.voice_volume)
        volume_slider = ttk.Scale(
            main_frame,
            from_=0.0,
            to=1.0,
            orient='horizontal',
            variable=volume_var,
            command=lambda v: self.notification_manager.set_voice_settings(
                volume=float(v)
            )
        )
        volume_slider.pack(fill='x', padx=10)
        
        volume_label = ttk.Label(
            main_frame,
            text=f"{int(volume_var.get() * 100)}%",
            foreground='#00ff88',
            background='#0a0a0a'
        )
        volume_label.pack()
        
        # Test button
        ttk.Button(
            main_frame,
            text="🔊 Test Voice Alert",
            command=lambda: self.notification_manager.test_alert(),
            style='Modern.TButton'
        ).pack(pady=15)
        
        # Update labels when sliders change
        def update_rate_label(value):
            rate_label.config(text=f"{int(float(value))} words/min")
        
        def update_volume_label(value):
            volume_label.config(text=f"{int(float(value) * 100)}%")
        
        rate_slider.config(command=update_rate_label)
        volume_slider.config(command=update_volume_label)
        
        # Close button
        ttk.Button(
            main_frame,
            text="Close",
            command=settings_window.destroy,
            style='Modern.TButton'
        ).pack(pady=5)
    
    def on_closing(self):
        """Handle window close - NO POPUPS, just save and exit"""
        self.camera_running = False
        self.is_monitoring = False
        self.camera_manager.release()
        self.notification_manager.speak_message("Goodbye! Keep your posture straight!")
        self.root.destroy()