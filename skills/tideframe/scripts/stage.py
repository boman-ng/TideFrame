#!/usr/bin/env -S python3 -B -P
from __future__ import annotations

import argparse
import asyncio
import base64
import ctypes
import errno
import fcntl
import hashlib
import html
import json
import mimetypes
import os
import pty
import signal
import struct
import sys
import tempfile
import termios
from contextlib import suppress
from http import HTTPStatus
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

sys.dont_write_bytecode = True

type Reader = asyncio.StreamReader
type Writer = asyncio.StreamWriter

PAGE = """<!doctype html><meta charset="utf-8">
<link rel="icon" href="data:,">
<style>
html,body {margin:0;height:100%;background:#090d14}
body {display:grid;place-items:safe center;filter:FILTER}
iframe {border:0;width:100%;height:100%}
</style>
"""
TERMINAL = """
<link rel="stylesheet" href="/vendor/STYLES">
<div id="terminal"></div>
<script type="module">
import xtermPkg from "/vendor/MODULE";
const fitSize = Math.max(9, Math.min(SIZE,
  Math.floor((window.innerWidth - 16) / (COLS * 0.62)),
  Math.floor((window.innerHeight - 16) / (ROWS * 1.25))));
const term = new xtermPkg.Terminal({
  cols: COLS, rows: ROWS, fontSize: fitSize,
  fontFamily: '"JetBrains Mono", "Fira Code", "DejaVu Sans Mono", ' +
              '"Droid Sans Mono", "Droid Sans Fallback", monospace',
  convertEol: false, cursorBlink: false, cursorInactiveStyle: 'none',
  macOptionIsMeta: true, scrollback: 0, allowProposedApi: true,
  theme: {background: '#090d14'}
});
const root = document.querySelector('#terminal');
term.open(root);
const focus = () => term.focus();
window.addEventListener('focus', focus);
document.addEventListener('click', focus);
focus();
const ws = new WebSocket('ws://' + location.host + '/ws' + location.search);
ws.binaryType = 'arraybuffer';
ws.onmessage = event => term.write(new Uint8Array(event.data));
ws.onclose = () => { term.options.disableStdin = true; root.dataset.closed = "1"; };
const encoder = new TextEncoder();
term.onData(data => {
  const bytes = encoder.encode(data);
  if (ws.readyState === WebSocket.OPEN) ws.send(bytes);
  else if (ws.readyState === WebSocket.CONNECTING)
    ws.addEventListener('open', () => ws.send(bytes), {once:true});
});
</script>
"""


def vendor_files(override: Path | None) -> tuple[str, dict[str, Path]]:
    home = Path.home()
    roots = (
        (override,)
        if override
        else (
            root
            for pattern in (".t3/runtime/versions/*", ".cache/pnpm/**")
            for root in home.glob(pattern + "/node_modules/playwright-core/lib/vite/traceViewer")
        )
    )
    for root in roots:
        css = next(root.glob("xtermModule.*.css"), None)
        module = next(root.glob("assets/xtermModule-*.js"), None)
        if css and module:
            files = {
                "/vendor/" + path.relative_to(root).as_posix(): path
                for path in (css, *root.glob("assets/*.js"))
                if path.resolve().is_relative_to(root.resolve())
            }
            return TERMINAL.replace("STYLES", css.name).replace(
                "MODULE", "assets/" + module.name
            ), files
    message = "Missing offline xterm assets. Supply --xterm-dir <traceViewer>."
    raise FileNotFoundError(message)


def frame(data: bytes, opcode: int = 2) -> bytes:
    size = len(data)
    if size < 126:
        header = bytes([size])
    elif size <= 65535:
        header = struct.pack("!BH", 126, size)
    else:
        header = struct.pack("!BQ", 127, size)
    return bytes([128 | opcode]) + header + data


async def receive(reader: Reader, fragmented: bool) -> tuple[int, bool, bytes]:
    first, second = await reader.readexactly(2)
    opcode = first & 15
    if opcode not in (0, 1, 2, 8, 9, 10) or (opcode < 8 and (opcode == 0) != fragmented):
        message = "Invalid data frame"
        raise ValueError(message)
    size = second & 127
    if first & 112 or not second & 128:
        message = "Invalid WebSocket header"
        raise ValueError(message)
    if first & 8 and (size > 125 or not first & 128):
        message = "Invalid control frame"
        raise ValueError(message)
    if size >= 126:
        size = int.from_bytes(await reader.readexactly(2 if size == 126 else 8))
    if size > 1024 * 1024:
        message = "Oversized frame"
        raise ValueError(message)
    mask = await reader.readexactly(4)
    data = await reader.readexactly(size)
    return opcode, bool(first & 128), bytes(b ^ mask[i % 4] for i, b in enumerate(data))


def controlling_terminal() -> None:
    os.setsid()
    fcntl.ioctl(0, termios.TIOCSCTTY, 0)
    if sys.platform.startswith("linux"):
        ctypes.CDLL(None).prctl(1, signal.SIGTERM)


def set_size(fd: int, cols: int, rows: int) -> None:
    fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", rows, cols, 0, 0))


class Terminal:
    def __init__(self, args: argparse.Namespace):
        self.args = args
        self.cols: int = args.cols
        self.rows: int = args.rows
        self.history = bytearray()
        self.cursor_hidden = False
        self.alt_screen = False
        self.mode_tail = b""
        self.redraw = False
        self.fd = -1
        self.child: asyncio.subprocess.Process | None = None
        self.client: Writer | None = None
        self.lock = asyncio.Lock()
        self.loop = asyncio.get_running_loop()
        self.writable = asyncio.Event()

    def dimensions(self, query: dict[str, list[str]]) -> tuple[int, int]:
        cols = dimension(query.get("cols", [str(self.args.cols)])[0])
        rows = dimension(query.get("rows", [str(self.args.rows)])[0])
        return cols, rows

    async def start(self) -> None:
        self.eof = False
        self.cursor_hidden = False
        self.alt_screen = False
        self.mode_tail = b""
        master, slave = pty.openpty()
        self.fd = master
        try:
            set_size(slave, self.cols, self.rows)
            os.set_blocking(master, False)
            env = dict(os.environ, TERM="xterm-256color", COLORTERM="truecolor", LANG="C.UTF-8")
            env.update(dict(pair.split("=", 1) for pair in self.args.env))
            self.child = await asyncio.create_subprocess_shell(
                self.args.cmd,
                stdin=slave,
                stdout=slave,
                stderr=slave,
                cwd=self.args.cwd,
                env=env,
                preexec_fn=controlling_terminal,
            )
        finally:
            os.close(slave)
        self.loop.add_reader(master, self.read)

    def _track_modes(self, data: bytes) -> None:
        data = self.mode_tail + data
        self.mode_tail = data[-7:]
        hide, show = data.rfind(b"\x1b[?25l"), data.rfind(b"\x1b[?25h")
        if hide != show:
            self.cursor_hidden = hide > show
        alt_on, alt_off = data.rfind(b"\x1b[?1049h"), data.rfind(b"\x1b[?1049l")
        if alt_on != alt_off:
            self.alt_screen = alt_on > alt_off

    def close_client(self) -> None:
        if self.client and not self.client.is_closing():
            self.client.write(frame(struct.pack("!H", 1000), 8))
            self.client.close()
        self.client = None

    def read(self) -> None:
        try:
            data = os.read(self.fd, 32768)
        except BlockingIOError:
            return
        except OSError as exc:
            if exc.errno != errno.EIO:
                raise
            data = b""
        if not data:
            self.loop.remove_reader(self.fd)
            self.loop.remove_writer(self.fd)
            self.writable.set()
            self.eof = True
            self.close_client()
            return
        self._track_modes(data)
        if self.redraw and b"\x1b[2J" in data:
            self.redraw = False
            self.history.clear()
            if self.cursor_hidden:
                self.history.extend(b"\x1b[?25l")
        self.history.extend(data)
        del self.history[:-262144]
        if self.client:
            if self.client.is_closing() or self.client.transport.get_write_buffer_size() > 1048576:
                self.client.close()
                self.client = None
            else:
                self.client.write(frame(data))

    async def write(self, writer: Writer, data: bytes) -> None:
        pending = memoryview(data)
        while pending and writer is self.client:
            try:
                pending = pending[os.write(self.fd, pending) :]
            except BlockingIOError:
                self.writable.clear()
                self.loop.add_writer(self.fd, self.writable.set)
                try:
                    await self.writable.wait()
                finally:
                    if writer is self.client:
                        self.loop.remove_writer(self.fd)
            except OSError as exc:
                if exc.errno not in (errno.EIO, errno.EBADF):
                    raise
                return

    async def stop(self) -> None:
        if self.client:
            self.client.close()
            self.client = None
        if self.fd >= 0:
            self.loop.remove_reader(self.fd)
            self.loop.remove_writer(self.fd)
            self.writable.set()
            os.close(self.fd)
            self.fd = -1
        if self.child:
            with suppress(ProcessLookupError):
                os.killpg(self.child.pid, signal.SIGTERM)
                await asyncio.sleep(0.25)
                os.killpg(self.child.pid, signal.SIGKILL)
            await self.child.wait()
            self.child = None
        self.history.clear()

    async def attach(
        self, writer: Writer, cols: int, rows: int, reset: bool, response: bytes
    ) -> None:
        async with self.lock:
            if self.client:
                self.client.close()
                self.loop.remove_writer(self.fd)
                self.writable.set()
                self.client = None
            resized = (cols, rows) != (self.cols, self.rows)
            self.cols, self.rows = cols, rows
            if reset:
                self.redraw = False
                await self.stop()
                await self.start()
            elif resized:
                self.redraw = True
                set_size(self.fd, cols, rows)
            writer.write(response)
            self.client = writer
            prefix = (b"\x1b[?1049h" if self.alt_screen else b"") + (
                b"\x1b[?25l" if self.cursor_hidden else b""
            )
            if prefix:
                writer.write(frame(prefix))
            if self.history:
                writer.write(frame(bytes(self.history)))
            if self.eof:
                self.close_client()
                return
            if not reset and self.child:
                with suppress(ProcessLookupError):
                    if not resized:
                        set_size(self.fd, cols, max(1, rows - 1))
                        os.killpg(self.child.pid, signal.SIGWINCH)
                        await asyncio.sleep(0.04)
                        set_size(self.fd, cols, rows)
                    os.killpg(self.child.pid, signal.SIGWINCH)

    async def interact(self, reader: Reader, writer: Writer) -> None:
        fragmented = False
        try:
            while self.client is writer:
                opcode, final, data = await receive(reader, fragmented)
                if opcode == 8:
                    writer.write(frame(data, 8))
                    break
                if opcode == 9:
                    writer.write(frame(data, 10))
                elif opcode != 10:
                    fragmented = not final
                    await self.write(writer, data)
                await writer.drain()
        except ValueError:
            writer.write(frame(struct.pack("!H", 1002), 8))
        finally:
            if self.client is writer:
                self.client = None


def reply(writer: Writer, status: HTTPStatus, body: bytes, kind: str = "text/plain") -> None:
    writer.write(
        (
            f"HTTP/1.1 {status.value} {status.phrase}\r\nContent-Type: {kind}\r\n"
            f"Content-Length: {len(body)}\r\nCache-Control: no-store\r\n"
            "X-Frame-Options: DENY\r\nConnection: close\r\n\r\n"
        ).encode()
        + body
    )


def handshake(headers: dict[str, str]) -> bytes:
    key = headers.get("sec-websocket-key", "")
    if (
        headers.get("upgrade", "").lower() != "websocket"
        or "upgrade" not in headers.get("connection", "").lower()
        or headers.get("sec-websocket-version") != "13"
        or len(base64.b64decode(key, validate=True)) != 16
    ):
        message = "Invalid WebSocket handshake"
        raise ValueError(message)
    digest = hashlib.sha1(
        (key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode(), usedforsecurity=False
    )
    return (
        b"HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\n"
        b"Connection: Upgrade\r\nSec-WebSocket-Accept: "
        + base64.b64encode(digest.digest())
        + b"\r\n\r\n"
    )


def dimension(value: str) -> int:
    number = int(value)
    if not 1 <= number <= 1000:
        message = "Dimension outside allowed range"
        raise ValueError(message)
    return number


class Stage:
    def __init__(self, args: argparse.Namespace):
        self.url = ""
        self.mode: str = args.mode
        self.clients: set[Writer] = set()
        self.files: dict[str, Path] = {}
        self.term: Terminal | None = None
        if self.mode == "pty":
            self.term = Terminal(args)
            template, self.files = vendor_files(args.xterm_dir)
            self.content = template.replace("SIZE", str(args.font_size))
        else:
            self.content = f'<iframe src="{html.escape(args.target_url)}"></iframe>'

    def health(self) -> bytes:
        result: dict[str, object] = {"ok": True, "mode": self.mode, "url": self.url}
        if term := self.term:
            result.update(
                cols=term.cols,
                rows=term.rows,
                child_alive=term.child is not None and term.child.returncode is None,
            )
        return json.dumps(result).encode()

    async def route(self, reader: Reader, writer: Writer, request: bytes) -> None:
        line, *fields = request.decode("latin1").split("\r\n")
        method, target, _ = line.split()
        headers = {k.lower(): v.strip() for k, _, v in (s.partition(":") for s in fields)}
        if method != "GET" or "http://" + headers.get("host", "") != self.url:
            reply(writer, HTTPStatus.FORBIDDEN, b"Forbidden")
            return
        url = urlsplit(target)
        query = parse_qs(url.query)
        if url.path == "/healthz":
            reply(writer, HTTPStatus.OK, self.health(), "application/json")
        elif url.path in self.files:
            path = self.files[url.path]
            reply(
                writer,
                HTTPStatus.OK,
                path.read_bytes(),
                mimetypes.guess_type(path)[0] or "text/plain",
            )
        elif url.path == "/":
            self.page(writer, query)
        elif url.path == "/ws" and self.term:
            cols, rows = self.term.dimensions(query)
            if headers.get("origin", self.url) != self.url:
                reply(writer, HTTPStatus.FORBIDDEN, b"Forbidden")
                return
            await self.term.attach(
                writer, cols, rows, query.get("reset") == ["1"], handshake(headers)
            )
            await self.term.interact(reader, writer)
        else:
            reply(writer, HTTPStatus.NOT_FOUND, b"Not found")

    def page(self, writer: Writer, query: dict[str, list[str]]) -> None:
        content = self.content
        if self.term:
            cols, rows = self.term.dimensions(query)
            content = content.replace("COLS", str(cols)).replace("ROWS", str(rows))
        effect = "grayscale(1)" if query.get("grayscale") == ["1"] else "none"
        reply(
            writer,
            HTTPStatus.OK,
            (PAGE.replace("FILTER", effect) + content).encode(),
            "text/html; charset=utf-8",
        )

    async def handle(self, reader: Reader, writer: Writer) -> None:
        self.clients.add(writer)
        try:
            request = await asyncio.wait_for(reader.readuntil(b"\r\n\r\n"), 5)
            await self.route(reader, writer, request)
            await writer.drain()
        except (ValueError, asyncio.LimitOverrunError):
            reply(writer, HTTPStatus.BAD_REQUEST, b"Bad request")
        except (ConnectionError, TimeoutError, asyncio.IncompleteReadError):
            pass
        finally:
            writer.close()
            self.clients.discard(writer)


def ready(path: Path | None, url: str, port: int) -> None:
    record = json.dumps({"url": url, "port": port, "pid": os.getpid()})
    if path:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=path.parent, mode="w", delete=False) as file:
            file.write(record)
        os.replace(file.name, path)
    sys.stdout.write(record + "\n")
    sys.stdout.flush()


async def run(args: argparse.Namespace) -> None:
    stage = Stage(args)
    stop = asyncio.Event()
    for sig in (signal.SIGINT, signal.SIGTERM):
        asyncio.get_running_loop().add_signal_handler(sig, stop.set)
    server = await asyncio.start_server(stage.handle, args.host, args.port, start_serving=False)
    try:
        async with server:
            port = int(server.sockets[0].getsockname()[1])
            host = f"[{args.host}]" if ":" in args.host else args.host
            stage.url = f"http://{host}:{port}"
            if stage.term:
                await stage.term.start()
            await server.start_serving()
            ready(args.ready_file, stage.url, port)
            await stop.wait()
            for writer in stage.clients:
                writer.close()
    finally:
        if stage.term:
            async with stage.term.lock:
                await stage.term.stop()


def main() -> None:
    parser = argparse.ArgumentParser()
    modes = parser.add_subparsers(dest="mode", required=True)
    terminal = modes.add_parser("pty")
    web = modes.add_parser("web")
    for mode in (terminal, web):
        mode.add_argument("--host", default="127.0.0.1")
        mode.add_argument("--port", type=int, default=0)
        mode.add_argument("--ready-file", type=Path)
    terminal.add_argument("--cmd", required=True)
    terminal.add_argument("--cols", type=dimension, default=120)
    terminal.add_argument("--rows", type=dimension, default=36)
    terminal.add_argument("--font-size", type=dimension, default=14)
    terminal.add_argument("--cwd", type=Path)
    terminal.add_argument("--env", action="extend", nargs="+", default=[])
    terminal.add_argument("--xterm-dir", type=Path)
    web.add_argument("--target-url", required=True)
    args = parser.parse_args()
    if args.mode == "web" and urlsplit(str(args.target_url)).scheme not in ("http", "https"):
        parser.error("Expected an HTTP or HTTPS target")
    if args.mode == "pty" and any(
        not pair.partition("=")[0] or "=" not in pair for pair in args.env
    ):
        parser.error("Expected KEY=VALUE")
    asyncio.run(run(args))


if __name__ == "__main__":
    main()
