import tkinter as tk
import cv2
from PIL import Image, ImageTk
from detection import VideoReader

# ---------- GLOBAL ----------
emergency_mode = False

# ---------- LAMPU ----------
class TrafficLight(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)

        self.canvas = tk.Canvas(self, width=50, height=150, bg="black")
        self.canvas.pack()

        self.red = self.canvas.create_oval(5, 5, 45, 45, fill="gray")
        self.yellow = self.canvas.create_oval(5, 55, 45, 95, fill="gray")
        self.green = self.canvas.create_oval(5, 105, 45, 145, fill="gray")

    def set_light(self, color):
        for c in (self.red, self.yellow, self.green):
            self.canvas.itemconfig(c, fill="gray")

        if color == "red":
            self.canvas.itemconfig(self.red, fill="red")
        elif color == "yellow":
            self.canvas.itemconfig(self.yellow, fill="yellow")
        elif color == "green":
            self.canvas.itemconfig(self.green, fill="green")


# ---------- FRAME ARAH ----------
class DirectionFrame(tk.Frame):
    def __init__(self, parent, name):
        super().__init__(parent, bd=2, relief="groove")

        self.state = "red"
        self.time_left = 10
        self.running = True

        tk.Label(self, text=name, font=("Arial", 14, "bold")).pack(pady=5)

        body = tk.Frame(self)
        body.pack(pady=5)

        self.light = TrafficLight(body)
        self.light.pack(side="left", padx=5)

        self.video_frame = tk.Frame(body, width=300, height=200, bg="gray")
        self.video_frame.pack(side="left", padx=5)
        self.video_frame.pack_propagate(False)

        self.video_label = tk.Label(self.video_frame)
        self.video_label.pack(expand=True)

        self.timer_label = tk.Label(self, text="10", font=("Arial", 12))
        self.timer_label.pack()

        self.vehicle_label = tk.Label(self, text="Kendaraan: 0", font=("Arial", 11))
        self.vehicle_label.pack()

        self.video_reader = None

        self.light.set_light("red")
        self.countdown()

    # ---------- VIDEO ----------
    def load_video(self, path):
        self.video_reader = VideoReader(path)
        self.update_video()

    def update_video(self):
        if not self.video_reader or emergency_mode:
            return

        ret, frame = self.video_reader.read()
        if not ret:
            return

        frame = cv2.resize(frame, (300, 200))
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        img = Image.fromarray(frame)
        imgtk = ImageTk.PhotoImage(img)

        self.video_label.config(image=imgtk)
        self.video_label.image = imgtk

        self.after(30, self.update_video)

    # ---------- LAMPU STATE MACHINE ----------
    def countdown(self):
        if not self.running:
            return

        self.timer_label.config(text=str(self.time_left))

        if self.time_left > 0:
            self.time_left -= 1
            self.after(1000, self.countdown)
            return

        if self.state == "red":
            self.state = "yellow_to_green"
            self.time_left = 3
            self.light.set_light("yellow")

        elif self.state == "yellow_to_green":
            self.state = "green"
            self.time_left = 10
            self.light.set_light("green")

        elif self.state == "green":
            self.state = "yellow_to_red"
            self.time_left = 3
            self.light.set_light("yellow")

        elif self.state == "yellow_to_red":
            self.state = "red"
            self.time_left = 10
            self.light.set_light("red")

        self.after(1000, self.countdown)

    def enter_emergency(self):
        self.running = False
        self.light.set_light("red")
        self.timer_label.config(text="STOP")

    def exit_emergency(self):
        self.running = True
        self.state = "red"
        self.time_left = 10
        self.light.set_light("red")
        self.countdown()


# ---------- EMERGENCY ----------
def toggle_emergency():
    global emergency_mode
    emergency_mode = not emergency_mode

    if emergency_mode:
        btn.config(text="EMERGENCY ACTIVE", bg="darkred")
        for f in frames.values():
            f.enter_emergency()
    else:
        btn.config(text="EMERGENCY STOP", bg="red")
        for f in frames.values():
            f.exit_emergency()
        frames["Utara"].update_video()


# ---------- APP ----------
root = tk.Tk()
root.title("Traffic Control")
root.geometry("900x700")

root.rowconfigure((0, 1), weight=1)
root.columnconfigure((0, 1), weight=1)

frames = {
    "Utara": DirectionFrame(root, "UTARA"),
    "Timur": DirectionFrame(root, "TIMUR"),
    "Selatan": DirectionFrame(root, "SELATAN"),
    "Barat": DirectionFrame(root, "BARAT"),
}

frames["Utara"].grid(row=0, column=0, sticky="nsew")
frames["Timur"].grid(row=0, column=1, sticky="nsew")
frames["Selatan"].grid(row=1, column=0, sticky="nsew")
frames["Barat"].grid(row=1, column=1, sticky="nsew")

control = tk.Frame(root)
control.grid(row=2, column=0, columnspan=2, sticky="ew")

btn = tk.Button(
    control,
    text="EMERGENCY STOP",
    bg="red",
    fg="white",
    font=("Arial", 12, "bold"),
    command=toggle_emergency
)
btn.pack(fill="x", padx=10, pady=5)

# >>> VIDEO CUMA DI UTARA <<<
frames["Utara"].load_video("video.mp4")

root.mainloop()
