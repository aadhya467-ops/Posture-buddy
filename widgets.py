"""
Custom UI widgets for the application
"""
import tkinter as tk
from tkinter import ttk

class PostureIndicator:
    """Posture status indicator widget"""
    
    def __init__(self, parent):
        self.frame = ttk.LabelFrame(parent, text="📊 Posture Status", padding=5)
        
        # Status row
        self.status_row = ttk.Frame(self.frame)
        self.status_row.pack(fill='x')
        
        self.indicator = ttk.Label(self.status_row, 
                                  text="⏳ Waiting...",
                                  font=('Helvetica', 14, 'bold'),
                                  foreground='#666666',
                                  background='#0a0a0a')
        self.indicator.pack(side='left')
        
        self.detail = ttk.Label(self.status_row,
                               text="Calibrate to start",
                               font=('Helvetica', 10),
                               foreground='#888888',
                               background='#0a0a0a')
        self.detail.pack(side='right')
        
        # Progress bar
        self.progress = ttk.Progressbar(self.frame, 
                                       length=200,
                                       mode='determinate',
                                       maximum=3)
        self.progress.pack(pady=3, fill='x')
        self.progress['value'] = 0
    
    def update(self, status: str, detail: str, progress: float = 0, color: str = None):
        """Update indicator display"""
        if color is None:
            if status == "✅ Perfect Posture":
                color = "#00ff88"
            elif status == "⚠️ Warning":
                color = "#ffaa00"
            elif status == "🚨 Alert":
                color = "#ff4444"
            else:
                color = "#666666"
        
        self.indicator.config(text=status, foreground=color)
        self.detail.config(text=detail, foreground=color)
        self.progress['value'] = progress
    
    def pack(self, **kwargs):
        self.frame.pack(**kwargs)

class StatusBar:
    """Status bar widget"""
    
    def __init__(self, parent):
        self.frame = ttk.Frame(parent)
        
        self.status_label = ttk.Label(self.frame,
                                     text="🔄 Initializing...",
                                     font=('Helvetica', 12),
                                     foreground='#00ff88',
                                     background='#0a0a0a')
        self.status_label.pack()
        
        self.metric_label = ttk.Label(self.frame,
                                     text="📋 Waiting to calibrate...",
                                     font=('Helvetica', 11),
                                     foreground='#cccccc',
                                     background='#0a0a0a')
        self.metric_label.pack(pady=2)
    
    def update_status(self, text: str, color: str = "#00ff88"):
        self.status_label.config(text=text, foreground=color)
    
    def update_metric(self, text: str, color: str = "#cccccc"):
        self.metric_label.config(text=text, foreground=color)
    
    def pack(self, **kwargs):
        self.frame.pack(**kwargs)

class ControlButtons:
    """Control buttons widget"""
    
    def __init__(self, parent, style):
        self.frame = ttk.Frame(parent)
        self.style = style
        
        # Create buttons
        self.btn_camera = self._create_button("📷 Camera", 0, 0)
        self.btn_calibrate = self._create_button("🎯 Calibrate", 0, 1)
        self.btn_start = self._create_button("▶ Start", 1, 0)
        self.btn_stop = self._create_button("⏹ Stop", 1, 1)
        self.btn_exit = self._create_button("🚪 Exit", 2, 0, columnspan=2)
        
        # Initial states
        self.btn_start.config(state="disabled")
        self.btn_stop.config(state="disabled")
    
    def _create_button(self, text, row, col, columnspan=1):
        btn = ttk.Button(self.frame, 
                        text=text,
                        style='Modern.TButton',
                        width=12)
        btn.grid(row=row, column=col, columnspan=columnspan, padx=3, pady=3)
        return btn
    
    def pack(self, **kwargs):
        self.frame.pack(**kwargs)
    
    def get_buttons(self):
        """Return all buttons for event binding"""
        return {
            'camera': self.btn_camera,
            'calibrate': self.btn_calibrate,
            'start': self.btn_start,
            'stop': self.btn_stop,
            'exit': self.btn_exit
        }