import base64
import hashlib
import http.client
import json
import os
import select
import socket
import subprocess
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "skills/tideframe/scripts/human_stage.py"
HOST = "127.0.0.1"


class StageTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    @contextmanager
    def stage(self, mode, *args):
        ready = self.root / "ready.json"
        with subprocess.Popen(
            [SCRIPT, mode, "--host", HOST, "--port", "0", "--ready-file", ready, *args],
            cwd=self.root, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        ) as process:
            try:
                # The server flushes its readiness record after replacing the file.
                self.assertTrue(select.select([process.stdout], [], [], 10)[0], "startup timeout")
                record = process.stdout.readline()
                if not record:
                    self.fail(process.stderr.read().decode())
                info = json.loads(ready.read_text())
                self.assertEqual(info, json.loads(record))
                self.assertEqual(info["pid"], process.pid)
                self.port = info["port"]
                self.url = f"http://{HOST}:{self.port}"
                self.assertEqual(info["url"], self.url)
                yield
                self.assertIsNone(process.poll())
            finally:
                process.terminate()
                try:
                    _, errors = process.communicate(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.communicate()
                    self.fail("SIGTERM shutdown timed out")
            self.assertEqual(process.returncode, 0, errors.decode())

    def get(self, path, status=200, **headers):
        connection = http.client.HTTPConnection(HOST, self.port, timeout=5)
        try:
            connection.request("GET", path, headers=headers)
            response = connection.getresponse()
            self.assertEqual(response.status, status)
            return response.read().decode()
        finally:
            connection.close()

    def test_web_iframe_grayscale_and_host(self):
        with self.stage("web", "--target-url", "https://example.org/?a=1&b=2"):
            self.assertEqual(json.loads(self.get("/healthz")),
                             {"ok": True, "mode": "web", "url": self.url})
            page = self.get("/")
            self.assertIn('<iframe src="https://example.org/?a=1&amp;b=2"></iframe>', page)
            self.assertIn("filter:none", page)
            self.assertIn("filter:grayscale(1)", self.get("/?grayscale=1"))
            self.assertEqual(self.get("/", 403, Host="example.org"), "Forbidden")

    def install_assets(self):
        assets = {"xtermModule.0.css": "body{}", "assets/xtermModule-0.js": "export {}"}
        (self.root / "assets").mkdir()
        for name, content in assets.items():
            (self.root / name).write_text(content)
        return assets

    def test_pty_exit_closes_websocket_after_output(self):
        self.install_assets()
        with self.stage("pty", "--cmd", "printf 'bye'", "--xterm-dir", self.root):
            for path in ("/ws", "/ws?reset=1"):
                with socket.create_connection((HOST, self.port), timeout=5) as sock:
                    with sock.makefile("rb") as stream:
                        self.upgrade(sock, stream, path)
                        self.assertEqual(stream.read(5), b"\x82\x03bye")
                        self.assertEqual(stream.read(4), b"\x88\x02\x03\xe8")

    def test_pty_assets_health_and_websocket(self):
        assets = self.install_assets()
        # Uppercase output distinguishes the child response from local PTY echo.
        with self.stage("pty", "--cmd", "exec tr a-z A-Z", "--xterm-dir", self.root):
            health = json.loads(self.get("/healthz"))
            self.assertEqual(health["mode"], "pty")
            self.assertTrue(health["child_alive"])
            for name, content in assets.items():
                self.assertEqual(self.get("/vendor/" + name), content)
            with socket.create_connection((HOST, self.port), timeout=5) as sock:
                with sock.makefile("rb") as stream:
                    self.upgrade(sock, stream)
                    payload = b"roundtrip\n"
                    mask = os.urandom(4)
                    masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
                    sock.sendall(bytes([0x82, 0x80 | len(payload)]) + mask + masked)
                    output = bytearray()
                    while b"ROUNDTRIP" not in output:
                        # Only short, unmasked binary frames are expected here.
                        header = stream.read(2)
                        self.assertEqual(len(header), 2, "WebSocket closed early")
                        self.assertEqual(header[0], 0x82)
                        self.assertIn(header[1], range(1, 126))
                        output.extend(stream.read(header[1]))
                        self.assertLess(len(output), 1024)

    def upgrade(self, sock, stream, path="/ws"):
        key = base64.b64encode(os.urandom(16)).decode()
        sock.sendall((
            f"GET {path} HTTP/1.1\r\nHost: {HOST}:{self.port}\r\nOrigin: {self.url}\r\n"
            "Connection: Upgrade\r\nUpgrade: websocket\r\n"
            f"Sec-WebSocket-Version: 13\r\nSec-WebSocket-Key: {key}\r\n\r\n"
        ).encode())
        self.assertEqual(stream.readline(), b"HTTP/1.1 101 Switching Protocols\r\n")
        headers = http.client.parse_headers(stream)
        self.assertEqual(headers["Upgrade"].lower(), "websocket")
        self.assertEqual(headers["Connection"].lower(), "upgrade")
        guid = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
        digest = hashlib.sha1((key + guid).encode(), usedforsecurity=False).digest()
        self.assertEqual(headers["Sec-WebSocket-Accept"], base64.b64encode(digest).decode())
