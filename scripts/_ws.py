"""Minimal RFC 6455 WebSocket client using only the Python standard library.

Used by the helper scripts to talk to the TV. This module does not store
credentials and does not log payloads that may contain a client key.
"""

from __future__ import annotations

import base64
import hashlib
import os
import socket
import ssl
import struct
from typing import Optional
from urllib.parse import urlparse


class WebSocketError(Exception):
    """Raised when the WebSocket handshake or a frame is invalid."""


class WebSocket:
    def __init__(self, sock: socket.socket):
        self._sock = sock
        self._buf = bytearray()

    def send_text(self, text: str) -> None:
        payload = text.encode("utf-8")
        self._send_frame(0x1, payload)

    def recv_text(self, timeout: Optional[float] = None) -> str:
        if timeout is not None:
            self._sock.settimeout(timeout)
        while True:
            opcode, payload = self._recv_frame()
            if opcode == 0x1:
                return payload.decode("utf-8")
            if opcode == 0x2:
                return payload.decode("utf-8", errors="replace")
            if opcode == 0x8:
                raise WebSocketError("peer closed the WebSocket")
            if opcode == 0x9:
                self._send_frame(0xA, payload)
                continue
            if opcode == 0xA:
                continue
            raise WebSocketError(f"unsupported WebSocket opcode {opcode}")

    def close(self) -> None:
        try:
            self._send_frame(0x8, b"")
        except OSError:
            pass
        try:
            self._sock.close()
        except OSError:
            pass

    def _send_frame(self, opcode: int, payload: bytes) -> None:
        header = bytearray()
        header.append(0x80 | opcode)
        length = len(payload)
        mask_bit = 0x80
        if length < 126:
            header.append(mask_bit | length)
        elif length < 65536:
            header.append(mask_bit | 126)
            header.extend(struct.pack("!H", length))
        else:
            header.append(mask_bit | 127)
            header.extend(struct.pack("!Q", length))
        mask = os.urandom(4)
        header.extend(mask)
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        self._sock.sendall(header + masked)

    def _recv_frame(self) -> tuple[int, bytes]:
        while True:
            if len(self._buf) >= 2:
                b1, b2 = self._buf[0], self._buf[1]
                opcode = b1 & 0x0F
                masked = bool(b2 & 0x80)
                length = b2 & 0x7F
                idx = 2
                if length == 126:
                    if len(self._buf) < 4:
                        self._fill()
                        continue
                    length = struct.unpack("!H", self._buf[2:4])[0]
                    idx = 4
                elif length == 127:
                    if len(self._buf) < 10:
                        self._fill()
                        continue
                    length = struct.unpack("!Q", self._buf[2:10])[0]
                    idx = 10
                mask = b""
                if masked:
                    if len(self._buf) < idx + 4:
                        self._fill()
                        continue
                    mask = bytes(self._buf[idx : idx + 4])
                    idx += 4
                if len(self._buf) < idx + length:
                    self._fill()
                    continue
                payload = bytes(self._buf[idx : idx + length])
                del self._buf[: idx + length]
                if masked:
                    payload = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
                return opcode, payload
            self._fill()

    def _fill(self) -> None:
        chunk = self._sock.recv(4096)
        if not chunk:
            raise WebSocketError("connection closed while reading a frame")
        self._buf.extend(chunk)


def connect(url: str, timeout: float = 10.0, insecure_tls: bool = False) -> WebSocket:
    parsed = urlparse(url)
    if parsed.scheme not in ("ws", "wss"):
        raise WebSocketError(f"unsupported URL scheme: {parsed.scheme}")
    host = parsed.hostname
    if not host:
        raise WebSocketError("WebSocket URL is missing a host")
    port = parsed.port or (443 if parsed.scheme == "wss" else 80)
    path = parsed.path or "/"
    if parsed.query:
        path = f"{path}?{parsed.query}"

    raw = socket.create_connection((host, port), timeout=timeout)
    sock: socket.socket = raw
    if parsed.scheme == "wss":
        context = ssl.create_default_context()
        if insecure_tls:
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE
        sock = context.wrap_socket(raw, server_hostname=host)

    key = base64.b64encode(os.urandom(16)).decode("ascii")
    request = (
        f"GET {path} HTTP/1.1\r\n"
        f"Host: {host}:{port}\r\n"
        "Upgrade: websocket\r\n"
        "Connection: Upgrade\r\n"
        f"Sec-WebSocket-Key: {key}\r\n"
        "Sec-WebSocket-Version: 13\r\n"
        "\r\n"
    )
    sock.sendall(request.encode("ascii"))
    sock.settimeout(timeout)
    data = b""
    while b"\r\n\r\n" not in data:
        chunk = sock.recv(4096)
        if not chunk:
            sock.close()
            raise WebSocketError("connection closed during WebSocket handshake")
        data += chunk
        if len(data) > 65536:
            sock.close()
            raise WebSocketError("WebSocket handshake response is too large")

    header, rest = data.split(b"\r\n\r\n", 1)
    status_line = header.split(b"\r\n", 1)[0].decode("latin1", errors="replace")
    if "101" not in status_line:
        sock.close()
        raise WebSocketError(f"WebSocket handshake failed: {status_line}")

    accept_expected = base64.b64encode(
        hashlib.sha1((key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode("ascii")).digest()
    ).decode("ascii")
    headers = {}
    for line in header.decode("latin1", errors="replace").split("\r\n")[1:]:
        if ":" in line:
            name, value = line.split(":", 1)
            headers[name.strip().lower()] = value.strip()
    if headers.get("sec-websocket-accept") != accept_expected:
        sock.close()
        raise WebSocketError("WebSocket accept key mismatch")

    ws = WebSocket(sock)
    ws._buf.extend(rest)
    return ws
