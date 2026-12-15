#!/usr/bin/env python3
"""Preview the site on your computer.

    python3 tools/preview.py          # then open http://localhost:8000
    python3 tools/preview.py 8080     # use another port

Works like `python3 -m http.server`, with two extras that match GitHub Pages:
  - /photography.json is built from the files in assets/photography, so photos
    you haven't pushed yet show up in the gallery.
  - /photography opens photography.html (pages work without ".html").
"""

import json
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
PHOTOS = SITE / "assets" / "photography"


def photo_files():
    """Same list GitHub Pages puts in photography.json."""
    if not PHOTOS.is_dir():
        return []
    files = []
    for path in sorted(PHOTOS.rglob("*")):
        rel = path.relative_to(SITE)
        if path.is_file() and not any(p.startswith((".", "_")) for p in rel.parts):
            files.append("/" + rel.as_posix())
    return files


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        route = self.path.split("?", 1)[0].split("#", 1)[0]
        if route == "/photography.json":
            body = json.dumps({"files": photo_files()}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
            return
        if route != "/" and "." not in route.rsplit("/", 1)[-1]:
            if (SITE / (route.lstrip("/") + ".html")).is_file():
                self.path = route + ".html"
        super().do_GET()


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    server = ThreadingHTTPServer(("127.0.0.1", port), partial(Handler, directory=str(SITE)))
    print(f"Previewing {SITE}")
    print(f"Open http://localhost:{port}  (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print()


if __name__ == "__main__":
    main()
