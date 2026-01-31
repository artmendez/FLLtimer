#FLL Match Timer Application
#This application provides a timer for FLL matches with setup and match modes.
#It features a 1-minute setup timer and a 2-minute 30-second match timer with a pre-match countdown.
#The timer display changes color based on the mode and time remaining.
#Requires: Python 3.x, tkinter, Pillow (PIL)
# /A. Mendez, Jan 2026 version. mendez@tec.mx

#Controls Summary
#Start Setup / Start Match: Starts the timer. If paused (and in the correct mode), it Resumes.
#ESC (1st press): Pauses the timer.
#ESC (2nd press): Resets the timer to 00:00.
#
#Q: Quits the fullscreen application.

import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import os

class GameTimerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Game Match Timer")
        
        # Set Fullscreen
        self.root.attributes('-fullscreen', True)
        self.root.configure(bg="white")

        # --- Variables ---
        self.time_left = 0
        self.timer_running = False
        self.is_paused = False    
        self.current_mode = None  # "SETUP" or "MATCH"
        self.timer_id = None      

        # --- Key Bindings ---
        self.root.bind('<Escape>', self.handle_escape)
        self.root.bind('q', self.quit_app) # 'q' to close the app

        # --- UI Layout ---

        # 1. Top Section (Image container)
        top_frame = tk.Frame(root, bg="white")
        top_frame.pack(side=tk.TOP, fill=tk.X, padx=20, pady=20)

        # Image Handling
        self.image_label = tk.Label(top_frame, bg="white")
        self.image_label.pack(side=tk.RIGHT)
        self.load_image()

        # 2. Middle Section (The Timer Display)
        # Using a frame to center the label perfectly
        center_frame = tk.Frame(root, bg="white")
        center_frame.pack(expand=True)
        
        self.display_label = tk.Label(
            center_frame, 
            text="00:00", 
            font=("Helvetica", 200, "bold"), # Increased font for fullscreen
            bg="white", 
            fg="black"
        )
        self.display_label.pack()

        # 3. Bottom Section (Buttons)
        button_frame = tk.Frame(root, bg="white")
        button_frame.pack(side=tk.BOTTOM, pady=80)

        self.btn_setup = tk.Button(
            button_frame, 
            text="START SETUP (1:00)", 
            font=("Arial", 20, "bold"),
            bg="#ddd", 
            command=self.handle_setup_btn,
            width=20,
            height=2
        )
        self.btn_setup.pack(side=tk.LEFT, padx=30)

        self.btn_match = tk.Button(
            button_frame, 
            text="START MATCH (2:30)", 
            font=("Arial", 20, "bold"),
            bg="#ddd", 
            command=self.handle_match_btn,
            width=20,
            height=2
        )
        self.btn_match.pack(side=tk.LEFT, padx=30)

    def load_image(self):
        """Loads and resizes the image."""
        filename = "fll_unearthed_1240x860.jpg"
        if os.path.exists(filename):
            try:
                original_image = Image.open(filename)
                # Slightly larger image for fullscreen
                base_width = 300 
                w_percent = (base_width / float(original_image.size[0]))
                h_size = int((float(original_image.size[1]) * float(w_percent)))
                resized_image = original_image.resize((base_width, h_size), Image.Resampling.LANCZOS)
                self.photo = ImageTk.PhotoImage(resized_image)
                self.image_label.config(image=self.photo)
            except Exception as e:
                print(f"Error loading image: {e}")
                self.image_label.config(text="[Image Error]", fg="red")
        else:
            self.image_label.config(text="[Image Not Found]", fg="grey")

    def quit_app(self, event=None):
        self.root.destroy()

    def handle_escape(self, event):
        """Handles the ESC key logic: Pause -> Reset."""
        if self.timer_running:
            # PAUSE
            if self.timer_id:
                self.root.after_cancel(self.timer_id)
                self.timer_id = None
            
            self.timer_running = False
            self.is_paused = True
            print("Timer Paused")

        elif self.is_paused:
            # RESET
            self.reset_timer_state()
            self.display_label.config(text="00:00", fg="black")
            print("Timer Reset")

    def handle_setup_btn(self):
        """Decides whether to Start Fresh or Resume Setup."""
        if self.is_paused and self.current_mode == "SETUP":
            self.resume_timer()
        else:
            self.start_setup_mode()

    def handle_match_btn(self):
        """Decides whether to Start Fresh or Resume Match."""
        if self.is_paused and self.current_mode == "MATCH":
            self.resume_timer()
        else:
            self.initiate_match_sequence()

    def resume_timer(self):
        """Resumes the timer from current state."""
        self.is_paused = False
        self.timer_running = True
        self.update_timer()

    def reset_timer_state(self):
        """Cancels running timers and resets state flags."""
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
        self.timer_running = False
        self.is_paused = False

    def start_setup_mode(self):
        """Starts the 1 minute setup timer."""
        self.reset_timer_state()
        self.current_mode = "SETUP"
        self.time_left = 60
        self.update_display_color("dark blue")
        self.timer_running = True
        self.update_timer()

    def initiate_match_sequence(self):
        """Starts countdown then match timer."""
        self.reset_timer_state()
        self.current_mode = "MATCH"
        self.update_display_color("black")
        self.run_pre_countdown(3)

    def run_pre_countdown(self, count):
        """Recursive 3, 2, 1 logic."""
        if count > 0:
            # We treat countdown as 'running' so ESC can cancel it
            self.timer_running = True 
            self.display_label.config(text=str(count))
            self.timer_id = self.root.after(1000, lambda: self.run_pre_countdown(count - 1))
        else:
            if self.timer_running: 
                self.start_match_timer()

    def start_match_timer(self):
        self.time_left = 150
        self.update_display_color("green")
        self.timer_running = True
        self.update_timer()

    def update_display_color(self, color):
        self.display_label.config(fg=color)

    def update_timer(self):
        if self.timer_running and self.time_left >= 0:
            mins, secs = divmod(self.time_left, 60)
            time_string = "{:02d}:{:02d}".format(mins, secs)
            self.display_label.config(text=time_string)

            # Red alert logic for Match
            if self.current_mode == "MATCH" and self.time_left <= 10 and self.time_left > 0:
                self.update_display_color("red")
            
            self.time_left -= 1
            self.timer_id = self.root.after(1000, self.update_timer)
        
        elif self.timer_running and self.time_left < 0:
            self.timer_running = False
            self.display_label.config(text="00:00")

if __name__ == "__main__":
    root = tk.Tk()
    app = GameTimerApp(root)
    root.mainloop()