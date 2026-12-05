
import tkinter as tk
from tkinter import ttk, messagebox
import serial
import time
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread, Lock

PORT = "/dev/ttyACM0"
BAUD_RATE = 9600

LYRICS = [
    (0, "Music begins", "Get ready!"),
    (4, "Walking alone", "Under the stars"),
    (8, "Dreams come true", "If you believe"),
    (12, "Keep moving on", "Follow your heart"),
    (16, "Never give up", "Reach for the sky"),
    (20, "End of song", "Thank you!")
]

arduino = None
lock = Lock()

video_time = 0.0
video_paused = True
video_title = "Waiting for YouTube..."
last_lyric = -1
last_lcd_message = None


def send_lcd(line1, line2):
    global last_lcd_message

    message = (line1[:16], line2[:16])

    with lock:
        if arduino and arduino.is_open:
            if message != last_lcd_message:
                arduino.write(
                    f"{message[0]}|{message[1]}\n".encode("utf-8")
                )
                last_lcd_message = message


def get_lyric_index(seconds):
    index = -1

    for i, lyric in enumerate(LYRICS):
        if seconds >= lyric[0]:
            index = i
        else:
            break

    return index


def receive_video(data):
    global video_time, video_paused, video_title, last_lyric

    with lock:
        old_time = video_time

        video_time = float(data.get("currentTime", 0))
        video_paused = bool(data.get("paused", True))
        video_title = str(data.get("title", "YouTube"))

        if abs(video_time - old_time) > 1.5:
            last_lyric = -1


class VideoHandler(BaseHTTPRequestHandler):

    def do_POST(self):
        if self.path != "/video":
            self.send_error(404)
            return

        length = int(self.headers.get("Content-Length", 0))

        try:
            data = json.loads(
                self.rfile.read(length).decode("utf-8")
            )

            receive_video(data)

            self.send_response(200)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Content-Length", "2")
            self.end_headers()
            self.wfile.write(b"OK")

        except (ValueError, TypeError, UnicodeDecodeError):
            self.send_error(400)

    def log_message(self, format, *args):
        pass


def start_server():
    server = HTTPServer(("127.0.0.1", 8765), VideoHandler)
    server.serve_forever()


def timer():
    global last_lyric

    with lock:
        current = video_time
        paused = video_paused
        title = video_title

    index = get_lyric_index(current)

    if index >= 0 and index != last_lyric:
        _, line1, line2 = LYRICS[index]

        send_lcd(line1, line2)

        lyric_label.config(text=f"{line1}\n{line2}")
        last_lyric = index

    elif index == -1 and last_lyric != -1:
        send_lcd("Waiting for lyrics", "Video started")
        lyric_label.config(text="Waiting for lyrics")
        last_lyric = -1

    status_label.config(
        text="Paused" if paused else "Playing"
    )

    title_label.config(text=title[:65])

    time_label.config(
        text=f"Video position: {int(current // 60):02}:"
             f"{int(current % 60):02}"
    )

    root.after(200, timer)


def close_app():
    if arduino and arduino.is_open:
        send_lcd("Goodbye!", "See you again")
        arduino.close()

    root.destroy()


# Connect Arduino
try:
    arduino = serial.Serial(PORT, BAUD_RATE, timeout=1)
    time.sleep(2)

except serial.SerialException as error:
    print("Arduino connection error:", error)
    raise SystemExit(1)


# Start local Firefox receiver
Thread(target=start_server, daemon=True).start()


# GUI
root = tk.Tk()
root.title("YouTube Arduino Lyrics Player")
root.geometry("520x360")

ttk.Label(
    root,
    text="YOUTUBE LYRICS PLAYER",
    font=("Arial", 18, "bold")
).pack(pady=15)

title_label = ttk.Label(
    root,
    text="Waiting for YouTube...",
    wraplength=470
)
title_label.pack(pady=10)

status_label = ttk.Label(root, text="Paused")
status_label.pack(pady=5)

lyric_label = ttk.Label(
    root,
    text="Lyrics will appear here",
    font=("Arial", 17),
    justify="center"
)
lyric_label.pack(pady=25)

time_label = ttk.Label(root, text="Video position: 00:00")
time_label.pack(pady=10)

send_lcd("Lyrics Player", "Waiting...")

root.protocol("WM_DELETE_WINDOW", close_app)

root.after(200, timer)
root.mainloop()

