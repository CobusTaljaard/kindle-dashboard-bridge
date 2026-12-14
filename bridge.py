
import json
import logging
import ssl
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.request import urlopen

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)

with open("/data/options.json", "r") as f:
    OPTIONS = json.load(f)

IMAGE_URL = OPTIONS["image_url"]
PORT = 8088


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"OK")
            return

        if self.path != "/image.png":
            self.send_error(404)
            return

        try:
            context = ssl._create_unverified_context()

            with urlopen(IMAGE_URL, context=context, timeout=20) as response:
                image = response.read()

            if not image.startswith(b"\x89PNG\r\n\x1a\n"):
                raise ValueError("Home Assistant did not return a valid PNG")

            self.send_response(200)
            self.send_header("Content-Type", "image/png")
            self.send_header("Content-Length", str(len(image)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(image)

            logging.info("Served dashboard image: %d bytes", len(image))

        except Exception:
            logging.exception("Could not retrieve dashboard image")
            self.send_error(502, "Could not retrieve dashboard image")


server = HTTPServer(("0.0.0.0", PORT), Handler)
logging.info("Kindle Dashboard Bridge listening on port %d", PORT)
server.serve_forever()
