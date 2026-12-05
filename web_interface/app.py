
import json
import os
import socket
import time

from flask import Flask, jsonify, render_template

app = Flask(__name__)

MPV_SOCKET = "/tmp/mpvsocket"

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LYRICS_STATE_FILE = os.path.join(PROJECT_DIR, "web_interface", "lyrics_state.json")


def send_mpv_command(command):
    try:
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as connection:
            connection.settimeout(3)
            connection.connect(MPV_SOCKET)

            message = {
                "command": command,
                "request_id": 100
            }

            connection.sendall(
                (json.dumps(message) + "\n").encode()
            )

            reader = connection.makefile("r")

            while True:
                line = reader.readline()

                if not line:
                    return {
                        "success": False,
                        "error": "MPV closed the connection"
                    }

                response = json.loads(line)

                if response.get("request_id") == 100:
                    return {
                        "success": response.get("error") == "success",
                        "error": response.get("error")
                    }

    except Exception as error:
        return {
            "success": False,
            "error": str(error)
        }


def get_mpv_status():
    properties = [
        "media-title",
        "time-pos",
        "duration",
        "pause"
    ]

    result = {}

    try:
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as connection:
            connection.settimeout(3)
            connection.connect(MPV_SOCKET)

            reader = connection.makefile("r")

            for request_id, prop in enumerate(properties, start=1):
                command = {
                    "command": ["get_property", prop],
                    "request_id": request_id
                }

                connection.sendall(
                    (json.dumps(command) + "\n").encode()
                )

                while True:
                    line = reader.readline()

                    if not line:
                        raise ConnectionError("MPV closed the connection")

                    response = json.loads(line)

                    if response.get("request_id") == request_id:
                        if response.get("error") != "success":
                            result[prop] = None
                        else:
                            result[prop] = response.get("data")
                        break

        return {
            "connected": True,
            "title": result.get("media-title"),
            "position": result.get("time-pos"),
            "duration": result.get("duration"),
            "paused": result.get("pause")
        }

    except Exception as error:
        return {
            "connected": False,
            "error": str(error)
        }


def get_lyrics_status():
    default_state = {
        "engine_running": False,
        "mpv_connected": False,
        "title": "",
        "position": 0,
        "duration": 0,
        "paused": False,
        "lyrics_loaded": False,
        "status": "waiting",
        "error": None,
        "previous": "",
        "current": "Waiting for lyrics...",
        "next": "",
        "lcd_line1": "",
        "lcd_line2": ""
    }

    try:
        if not os.path.exists(LYRICS_STATE_FILE):
            return default_state

        with open(LYRICS_STATE_FILE, "r", encoding="utf-8") as file:
            state = json.load(file)

        if not isinstance(state, dict):
            return default_state

        default_state.update(state)

        updated_at = state.get("updated_at", 0)

        if not isinstance(updated_at, (int, float)):
            updated_at = 0

        if time.time() - updated_at > 3:
            default_state["engine_running"] = False
            default_state["status"] = "stale"

        return default_state

    except (OSError, json.JSONDecodeError, TypeError, ValueError) as error:
        default_state["status"] = "error"
        default_state["error"] = str(error)
        return default_state


@app.route("/")
def dashboard():
    return render_template("index.html")


@app.route("/api/mpv-status")
def mpv_status():
    return jsonify(get_mpv_status())


@app.route("/api/mpv-toggle", methods=["POST"])
def mpv_toggle():
    status = get_mpv_status()

    if not status.get("connected"):
        return jsonify({
            "success": False,
            "error": "MPV is not connected"
        }), 503

    result = send_mpv_command(["cycle", "pause"])

    return jsonify(result)


@app.route("/api/lyrics-status")
def lyrics_status():
    return jsonify(get_lyrics_status())


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )

