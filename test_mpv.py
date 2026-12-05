import socket
import json
import time

SOCKET_PATH = "/tmp/mpvsocket"

def get_mpv_property(sock, property_name, request_id):
    command = {
        "command": ["get_property", property_name],
        "request_id": request_id
    }

    sock.sendall((json.dumps(command) + "\n").encode())
    response = json.loads(sock.makefile("r").readline())

    if response.get("error") != "success":
        return None

    return response.get("data")


try:
    sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    sock.settimeout(3)
    sock.connect(SOCKET_PATH)

    print("Connected to MPV. Tracking playback...")
    print("Press Ctrl+C to stop.\n")

    request_id = 0

    while True:
        position = get_mpv_property(sock, "time-pos", request_id)
        request_id += 1

        paused = get_mpv_property(sock, "pause", request_id)
        request_id += 1

        if position is not None:
            status = "PAUSED" if paused else "PLAYING"
            minutes = int(position // 60)
            seconds = int(position % 60)

            print(
                f"\r{status} | "
                f"{minutes:02}:{seconds:02} | "
                f"{position:.2f} seconds",
                end="",
                flush=True
            )

        time.sleep(1)

except KeyboardInterrupt:
    print("\nStopped.")

except Exception as error:
    print(f"\nError: {error}")

finally:
    try:
        sock.close()
    except NameError:
        pass
