#FLL Match Timer Application
#This application provides a timer for FLL matches with setup and match modes.
#It features a 1-minute setup timer and a 2-minute 30-second match timer with a pre-match countdown.
#The timer display changes color based on the mode and time remaining.
#Requires: Python 3.x, tkinter, Pillow (PIL), winsound (Windows only)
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
try:
    import winsound
except Exception:
    winsound = None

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
        # Fonts for normal display and countdown
        self.default_font = ("Helvetica", 200, "bold")
        self.countdown_font = ("Helvetica", 350, "bold")
        # Sound flags
        self.warning_played = False

        # --- Key Bindings ---
        self.root.bind('<Escape>', self.handle_escape)
        self.root.bind('q', self.quit_app) # 'q' to close the app

        # --- UI Layout using Grid ---
        # Create main grid container
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_rowconfigure(1, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_columnconfigure(1, weight=1)
        self.root.grid_columnconfigure(2, weight=1)

        # Top-left: logo-prepatec.png
        self.top_left_label = tk.Label(root, bg="white")
        self.top_left_label.grid(row=0, column=0, sticky="nw", padx=10, pady=10)
        self.load_image_to_label("logo-prepatec.png", self.top_left_label, max_width=250)

        # Top-right: fll_unearthed_1240x860.jpg
        self.top_right_label = tk.Label(root, bg="white")
        self.top_right_label.grid(row=0, column=2, sticky="ne", padx=20, pady=20)
        self.load_image_to_label("fll_unearthed_1240x860.jpg", self.top_right_label, max_width=250)

        # Lower-left: Logotipo-FRX.jpg
        self.lower_left_label = tk.Label(root, bg="white")
        self.lower_left_label.grid(row=1, column=0, sticky="sw", padx=20, pady=20)
        self.load_image_to_label("Logotipo-FRX.jpg", self.lower_left_label, max_width=250)

        # Center: Timer Display and Buttons
        center_frame = tk.Frame(root, bg="white")
        center_frame.grid(row=0, column=1, rowspan=2, sticky="nsew")

        self.display_label = tk.Label(
            center_frame,
            text="00:00",
            font=self.default_font,
            bg="white",
            fg="black"
        )
        self.display_label.pack(expand=True)

        button_frame = tk.Frame(center_frame, bg="white")
        button_frame.pack(side=tk.BOTTOM, pady=40)

        self.btn_setup = tk.Button(
            button_frame,
            text="START SETUP",
            font=("Arial", 20, "bold"),
            bg="#ddd",
            command=self.handle_setup_btn,
            width=20,
            height=2
        )
        self.btn_setup.pack(side=tk.LEFT, padx=30)

        self.btn_match = tk.Button(
            button_frame,
            text="START MATCH",
            font=("Arial", 20, "bold"),
            bg="#ddd",
            command=self.handle_match_btn,
            width=20,
            height=2
        )
        self.btn_match.pack(side=tk.LEFT, padx=30)

        # Lower-right: FLL-RGB_Challenge-horiz-stacked-full-color.jpg
        self.lower_right_label = tk.Label(root, bg="white")
        self.lower_right_label.grid(row=1, column=2, sticky="se", padx=20, pady=20)
        self.load_image_to_label("FLL-RGB_Challenge-horiz-stacked-full-color.jpg", self.lower_right_label, max_width=350)

    def load_image_to_label(self, filename, label_widget, max_width=200):
        """Loads and resizes an image to fit a label."""
        if os.path.exists(filename):
            try:
                original_image = Image.open(filename)
                base_width = max_width
                w_percent = (base_width / float(original_image.size[0]))
                h_size = int((float(original_image.size[1]) * float(w_percent)))
                resized_image = original_image.resize((base_width, h_size), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(resized_image)
                label_widget.config(image=photo)
                # Store a reference to prevent garbage collection
                label_widget.image = photo
            except Exception as e:
                print(f"Error loading image {filename}: {e}")
                label_widget.config(text=f"[{filename} Error]", fg="red")
        else:
            label_widget.config(text=f"[{filename} Not Found]", fg="grey")

    def play_sound(self, filename):
        """Plays a wav file asynchronously if available."""
        try:
            if winsound:
                winsound.PlaySound(filename, winsound.SND_FILENAME | winsound.SND_ASYNC)
            else:
                # winsound not available (non-Windows), silently skip
                print(f"Sound requested: {filename}")
        except Exception as e:
            print(f"Sound error for {filename}: {e}")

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
            # Play abort sound for user cancellation
            try:
                self.play_sound("abort.wav")
            except Exception:
                pass
            print("Timer Paused")

        elif self.is_paused:
            # RESET
            self.reset_timer_state()
            self.display_label.config(text="00:00", fg="black")
            try:
                self.play_sound("abort.wav")
            except Exception:
                pass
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
            # Color mapping for each countdown number
            color_map = {3: "purple", 2: "maroon", 1: "red"}
            color = color_map.get(count, "black")
            self.display_label.config(text=str(count), fg=color, font=self.countdown_font)
            self.timer_id = self.root.after(1000, lambda: self.run_pre_countdown(count - 1))
        else:
            if self.timer_running: 
                self.start_match_timer()

    def start_match_timer(self):
        self.time_left = 150
        # Reset font back to default and set match color
        self.display_label.config(font=self.default_font)
        self.update_display_color("green")
        # Reset warning flag and play start sound
        self.warning_played = False
        self.play_sound("start.wav")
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
                # Play warning once when reaching 10 seconds
                if self.time_left == 10 and not self.warning_played:
                    try:
                        self.play_sound("warning.wav")
                    except Exception:
                        pass
                    self.warning_played = True
            
            self.time_left -= 1
            self.timer_id = self.root.after(1000, self.update_timer)
        
        elif self.timer_running and self.time_left < 0:
            self.timer_running = False
            self.display_label.config(text="00:00")
            try:
                self.play_sound("end.wav")
            except Exception:
                pass

if __name__ == "__main__":
    root = tk.Tk()
    app = GameTimerApp(root)
    root.mainloop()