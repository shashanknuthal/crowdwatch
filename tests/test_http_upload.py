"""AI-assisted HTTP regression tests; no real video or detector accuracy claims."""
import http.client
import json
import threading
import unittest
from unittest.mock import patch

import app


class UploadTests(unittest.TestCase):
    def setUp(self):
        self.server = app.ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        self.worker = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.worker.start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.worker.join, 5)
        self.addCleanup(self.server.shutdown)

    def request(self, method, path, body=None, headers=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=5)
        try:
            conn.request(method, path, body=body, headers=headers or {})
            response = conn.getresponse()
            return response.status, json.loads(response.read())
        finally:
            conn.close()

    def test_health(self):
        status, data = self.request("GET", "/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(data["status"], "ok")

    def test_empty_upload(self):
        self.assertEqual(self.request("POST", "/api/analyze", b"")[0], 400)

    def test_oversized_request_rejected_before_read(self):
        self.assertEqual(self.request("POST", "/api/analyze", b"", {
            "Content-Length": str(app.MAX_UPLOAD + 1)
        })[0], 413)

    def test_wrong_content_type(self):
        self.assertEqual(self.request("POST", "/api/analyze", b"x", {
            "Content-Type": "text/plain"
        })[0], 415)

    def test_busy(self):
        self.assertTrue(app.UPLOAD_SLOT.acquire(blocking=False))
        try:
            self.assertEqual(self.request("POST", "/api/analyze", b"x")[0], 503)
        finally:
            app.UPLOAD_SLOT.release()

    def test_valid_upload_calls_analyzer_and_cleans_up(self):
        from pathlib import Path
        body = (b"--testboundary\r\nContent-Disposition: form-data; name=\"video\"; "
                b"filename=\"sample.mp4\"\r\nContent-Type: video/mp4\r\n\r\n"
                b"fake-video\r\n--testboundary--\r\n")
        paths = []
        def analyze(path):
            paths.append(Path(path))
            self.assertEqual(paths[0].read_bytes(), b"fake-video")
            return {"peak": 2}
        with patch.object(app, "analyze_video", side_effect=analyze):
            status, data = self.request("POST", "/api/analyze", body, {
                "Content-Type": "multipart/form-data; boundary=testboundary"
            })
        self.assertEqual((status, data), (200, {"peak": 2}))
        self.assertEqual(len(paths), 1)
        self.assertFalse(paths[0].exists())


if __name__ == "__main__":
    unittest.main()
