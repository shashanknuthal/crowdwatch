"""Dependency-free local server for the CrowdWatch demo."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from email.parser import BytesParser
from email.policy import default
from pathlib import Path
import json
import tempfile
from crowdwatch.analysis import analyze_video

ROOT = Path(__file__).resolve().parent

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def do_GET(self):
        if self.path == "/":
            self.path = "/templates/index.html"
            page = (ROOT / "templates/index.html").read_text().replace("/static/", "/static/")
            return self.send_body(200, page.encode(), "text/html; charset=utf-8")
        if self.path == "/api/health":
            return self.send_json(200, {"status": "ok", "mode": "local-demo"})
        if self.path.startswith("/static/"):
            target = (ROOT / self.path.lstrip("/")).resolve()
            if ROOT / "static" not in target.parents or not target.is_file():
                return self.send_json(404, {"error": "Not found"})
            content_type = "text/css" if target.suffix == ".css" else "text/javascript"
            return self.send_body(200, target.read_bytes(), content_type)
        return self.send_json(404, {"error": "Not found"})

    def do_POST(self):
        if self.path != "/api/analyze":
            return self.send_json(404, {"error": "Not found"})
        size = int(self.headers.get("Content-Length", "0"))
        if size > 200 * 1024 * 1024:
            return self.send_json(413, {"error": "Video exceeds the 200 MB limit."})
        message = BytesParser(policy=default).parsebytes(
            b"MIME-Version: 1.0\r\nContent-Type: " + self.headers.get("Content-Type", "").encode() + b"\r\n\r\n" + self.rfile.read(size))
        file_part = next((p for p in message.iter_parts() if p.get_param("name", header="content-disposition") == "video" and p.get_filename()), None)
        if not file_part:
            return self.send_json(400, {"error": "Choose a video file first."})
        suffix = Path(file_part.get_filename()).suffix.lower()
        if suffix not in {".mp4", ".mov", ".avi", ".mkv", ".webm"}:
            return self.send_json(400, {"error": "Use an MP4, MOV, AVI, MKV, or WebM video."})
        temp_path = None
        try:
            with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
                temp_path = tmp.name
                tmp.write(file_part.get_payload(decode=True) or b"")
            return self.send_json(200, analyze_video(temp_path))
        except (ValueError, RuntimeError) as exc:
            return self.send_json(422, {"error": str(exc)})
        finally:
            if temp_path:
                Path(temp_path).unlink(missing_ok=True)

    def send_json(self, status, data):
        self.send_body(status, json.dumps(data).encode(), "application/json")

    def send_body(self, status, data, content_type):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

if __name__ == "__main__":
    print("CrowdWatch is running at http://127.0.0.1:5000")
    ThreadingHTTPServer(("127.0.0.1", 5000), Handler).serve_forever()
