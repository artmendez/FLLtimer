import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import os

class GameTimerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Game Match Timer")
        self.root.geometry("800x600")
        self.root.configure(bg="white")

        # --- Variables ---
        self.time_left = 0
        self.timer_running = False
        self.is_paused = False    # New variable to track pause state
        self.current_mode = None  # "SETUP" or "MATCH"
        self.timer_id = None      # To store the .after() reference

        # --- Key Bindings ---
        # Bind the Escape key to the handler
        self.root.bind('<Escape>', self.handle_escape)

        # --- UI Layout ---

        # 1. Top Section (Image container)
        top_frame = tk.Frame(root, bg="white")
        top_frame.pack(side=tk.TOP, fill=tk.X, padx=10, pady=10)

        # Image Handling
        self.image_label = tk.Label(top_frame, bg="white")
        self.image_label.pack(side=tk.RIGHT)
        self.load_image()

        # 2. Middle Section (The Timer Display)
        self.display_label = tk.Label(
            root, 
            text="00:00", 
            font=("Helvetica", 160, "bold"), 
            bg="white", 
            fg="black"
        )
        self.display_label.pack(expand=True)

        # 3. Bottom Section (Buttons)
        button_frame = tk.Frame(root, bg="white")
        button_frame.pack(side=tk.BOTTOM, pady=50)

        self.btn_setup = tk.Button(
            button_frame, 
            text="START SETUP (1:00)", 
            font=("Arial", 14, "bold"),
            bg="#ddd", 
            command=self.start_setup_mode,
            width=20,
            height=2
        )
        self.btn_setup.pack(side=tk.LEFT, padx=20)

        self.btn_match = tk.Button(
            button_frame, 
            text="START MATCH (2:30)", 
            font=("Arial", 14, "bold"),
            bg="#ddd", 
            command=self.initiate_match_sequence,
            width=20,
            height=2
        )
        self.btn_match.pack(side=tk.LEFT, padx=20)

    def load_image(self):
        """Loads and resizes the image."""
        filename = "fll_unearthed_1240x860.jpg"
        if os.path.exists(filename):
            try:
                original_image = Image.open(filename)
                base_width = 250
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

    def handle_escape(self, event):
        """Handles the ESC key logic: Pause -> Reset."""
        
        # Scenario 1: Timer is currently counting down -> PAUSE
        if self.timer_running:
            if self.timer_id:
                self.root.after_cancel(self.timer_id) # Stop the loop
                self.timer_id = None
            
            self.timer_running = False
            self.is_paused = True
            # Optional: Visual indicator that it is paused
            current_text = self.display_label.cget("text")
            self.display_label.config(text=f"{current_text}") 
            print("Timer Paused")

        # Scenario 2: Timer is already paused -> RESET
        elif self.is_paused:
            self.reset_timer_state() # Fully clear variables
            self.display_label.config(text="00:00", fg="black")
            print("Timer Reset")

    def reset_timer_state(self):
        """Cancels running timers and resets state flags."""
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
        self.timer_running = False
        self.is_paused = False # Ensure pause flag is cleared on reset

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
        # If user hits ESC during countdown, timer_running is False, so we stop
        if count > 0:
            # We treat countdown as 'running' so ESC can cancel it
            self.timer_running = True 
            self.display_label.config(text=str(count))
            self.timer_id = self.root.after(1000, lambda: self.run_pre_countdown(count - 1))
        else:
            if self.timer_running: # Only start if not cancelled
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