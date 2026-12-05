
def receive_video(data):
    global video_time, video_duration
    global video_rate, video_paused
    global video_title, last_update

    with lock:
        video_time = max(
            0.0, float(data.get("currentTime", 0))
        )

        video_duration = max(
            0.0, float(data.get("duration", 0))
        )

        video_rate = max(
            0.1, float(data.get("playbackRate", 1))
        )

        video_paused = bool(data.get("paused", True))
        video_title = str(data.get("title", "YouTube"))

        last_update = time.monotonic()

