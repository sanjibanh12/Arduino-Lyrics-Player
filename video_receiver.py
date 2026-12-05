
from http.server import BaseHTTPRequestHandler, HTTPServer
import json

HOST = "127.0.0.1"
PORT = 8765


class VideoHandler(BaseHTTPRequestHandler):

    def do_POST(self):
        if self.path != "/video":
            self.send_error(404)
            return

        length = int(self.headers.get("Content-Length", 0))
        raw_data = self.rfile.read(length)

        try:
            data = json.loads(raw_data.decode("utf-8"))

            current_time = data.get("currentTime", 0)
            duration = data.get("duration", 0)
            paused = data.get("paused", True)
            title = data.get("title", "Unknown")

            print(
                f"\rVideo: {title[:35]:35} | "
                f"Time: {current_time:7.2f}s | "
                f"Duration: {duration:7.2f}s | "
                f"{'Paused' if paused else 'Playing'}",
                end="",
                flush=True
            )

            self.send_response(200)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Content-Length", "2")
            self.end_headers()
            self.wfile.write(b"OK")

        except (ValueError, UnicodeDecodeError):
            self.send_error(400, "Invalid JSON")

    def log_message(self, format, *args):
        pass


server = HTTPServer((HOST, PORT), VideoHandler)

print(f"Video receiver running at http://{HOST}:{PORT}")
print("Waiting for Firefox video information...")

try:
    server.serve_forever()
except KeyboardInterrupt:
    print("\nStopping server...")
    server.server_close()

