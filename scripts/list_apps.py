#!/usr/bin/env python3
"""List installed apps and inputs from an LG webOS TV over SSAP.

The TV shows a pairing prompt on first use. After you accept it, the client
key is stored only in a local file that .gitignore excludes.

Ports:
  3001  wss (typical on recent webOS)
  3000  ws  (older firmware)

This script was not re-run against a TV while this repository was published.
Treat a first use as untested on your set until you confirm the result.
"""

from __future__ import annotations

import argparse
import json
import os
import stat
import sys
import time
from pathlib import Path
from typing import Any, Optional

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from _ws import WebSocket, WebSocketError, connect  # noqa: E402

DEFAULT_KEY_FILE = Path(".tv-client-key")

# Unsigned pairing manifest. Recent firmware often rejects the older signed
# test-remote manifest, so this script uses the unsigned form only.
PERMISSIONS = [
    "LAUNCH",
    "LAUNCH_WEBAPP",
    "APP_TO_APP",
    "CLOSE",
    "TEST_OPEN",
    "TEST_PROTECTED",
    "CONTROL_AUDIO",
    "CONTROL_DISPLAY",
    "CONTROL_INPUT_JOYSTICK",
    "CONTROL_INPUT_MEDIA_RECORDING",
    "CONTROL_INPUT_MEDIA_PLAYBACK",
    "CONTROL_INPUT_TV",
    "CONTROL_POWER",
    "CONTROL_TV_SCREEN",
    "READ_APP_STATUS",
    "READ_CURRENT_CHANNEL",
    "READ_INPUT_DEVICE_LIST",
    "READ_NETWORK_STATE",
    "READ_RUNNING_APPS",
    "READ_TV_CHANNEL_LIST",
    "WRITE_NOTIFICATION_TOAST",
    "READ_POWER_STATE",
    "READ_COUNTRY_INFO",
    "CONTROL_INPUT_TEXT",
    "CONTROL_MOUSE_AND_KEYBOARD",
    "READ_INSTALLED_APPS",
    "READ_SETTINGS",
    "READ_LGE_SDX",
    "READ_NOTIFICATIONS",
    "SEARCH",
    "WRITE_SETTINGS",
    "WRITE_NOTIFICATION_ALERT",
    "READ_UPDATE_INFO",
    "UPDATE_FROM_REMOTE_APP",
    "READ_LGE_TV_INPUT_EVENTS",
    "READ_TV_CURRENT_TIME",
]


class SsapError(Exception):
    """Raised when pairing or a TV request fails."""


def load_key(path: Path) -> Optional[str]:
    if not path.exists():
        return None
    value = path.read_text(encoding="utf-8").strip()
    return value or None


def save_key(path: Path, key: str) -> None:
    path.write_text(key + "\n", encoding="utf-8")
    os.chmod(path, stat.S_IRUSR | stat.S_IWUSR)


def registration_payload(client_key: Optional[str]) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "forcePairing": False,
        "pairingType": "PROMPT",
        "manifest": {
            "appVersion": "1.1",
            "manifestVersion": 1,
            "permissions": sorted(set(PERMISSIONS)),
        },
    }
    if client_key:
        payload["client-key"] = client_key
    return payload


def recv_json(ws: WebSocket, timeout: float) -> dict[str, Any]:
    raw = ws.recv_text(timeout=timeout)
    try:
        message = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise SsapError("TV sent a non-JSON SSAP message") from exc
    if not isinstance(message, dict):
        raise SsapError("TV sent an unexpected SSAP message")
    return message


def open_socket(host: str, port: Optional[int], timeout: float) -> tuple[WebSocket, int]:
    attempts: list[tuple[str, int, bool]] = []
    if port == 3000:
        attempts.append((f"ws://{host}:3000/", 3000, False))
    elif port == 3001:
        attempts.append((f"wss://{host}:3001/", 3001, True))
    elif port is None:
        attempts.append((f"wss://{host}:3001/", 3001, True))
        attempts.append((f"ws://{host}:3000/", 3000, False))
    else:
        attempts.append((f"wss://{host}:{port}/", port, True))
        attempts.append((f"ws://{host}:{port}/", port, False))

    errors = []
    for url, used_port, tls in attempts:
        try:
            return connect(url, timeout=timeout, insecure_tls=tls), used_port
        except (OSError, WebSocketError) as exc:
            errors.append(f"{url}: {exc}")
    raise SsapError("could not open an SSAP socket:\n  " + "\n  ".join(errors))


def pair(ws: WebSocket, client_key: Optional[str], timeout: float) -> str:
    ws.send_text(
        json.dumps(
            {
                "type": "register",
                "id": "register_0",
                "payload": registration_payload(client_key),
            }
        )
    )
    deadline = time.time() + timeout
    prompted = False
    while True:
        remaining = deadline - time.time()
        if remaining <= 0:
            raise SsapError(
                "pairing timed out. Accept the prompt on the TV and retry."
            )
        message = recv_json(ws, timeout=remaining)
        msg_type = message.get("type")
        payload = message.get("payload") or {}
        if msg_type == "response" and payload.get("pairingType") == "PROMPT":
            if not prompted:
                print("Accept the pairing prompt on the TV.")
                prompted = True
            continue
        if msg_type == "registered":
            key = payload.get("client-key") or client_key
            if not key:
                raise SsapError("TV registered the client without a client key")
            return key
        if msg_type == "error":
            error_text = str(message.get("error") or payload)
            raise SsapError(f"pairing failed: {error_text}")


def request(ws: WebSocket, uri: str, timeout: float) -> dict[str, Any]:
    req_id = f"req_{uri.replace('/', '_')}"
    full_uri = uri if uri.startswith("ssap://") else f"ssap://{uri}"
    ws.send_text(
        json.dumps({"type": "request", "id": req_id, "uri": full_uri, "payload": {}})
    )
    deadline = time.time() + timeout
    while True:
        remaining = deadline - time.time()
        if remaining <= 0:
            raise SsapError(f"timed out waiting for {full_uri}")
        message = recv_json(ws, timeout=remaining)
        if message.get("id") != req_id:
            continue
        if message.get("type") == "error":
            raise SsapError(f"{full_uri} failed: {message.get('error')}")
        payload = message.get("payload")
        if not isinstance(payload, dict):
            raise SsapError(f"{full_uri} returned no payload")
        if payload.get("returnValue") is False:
            raise SsapError(
                f"{full_uri} failed: {payload.get('errorText') or payload}"
            )
        return payload


def summarize_apps(payload: dict[str, Any]) -> list[dict[str, str]]:
    rows = []
    apps = payload.get("launchPoints") or payload.get("apps") or []
    if not isinstance(apps, list):
        return rows
    for app in apps:
        if not isinstance(app, dict):
            continue
        app_id = app.get("id")
        if not isinstance(app_id, str) or not app_id:
            continue
        title = app.get("title") or app.get("id")
        rows.append({"id": app_id, "title": str(title)})
    rows.sort(key=lambda row: (row["title"].lower(), row["id"]))
    return rows


def summarize_inputs(payload: dict[str, Any]) -> list[dict[str, str]]:
    rows = []
    devices = payload.get("devices") or payload.get("inputs") or []
    if not isinstance(devices, list):
        return rows
    for device in devices:
        if not isinstance(device, dict):
            continue
        app_id = device.get("appId") or device.get("id") or ""
        label = device.get("label") or device.get("id") or app_id
        input_id = f"input:{app_id}" if app_id else ""
        rows.append(
            {
                "id": str(device.get("id") or ""),
                "appId": str(app_id),
                "layoutId": input_id,
                "label": str(label),
            }
        )
    return rows


def print_table(title: str, rows: list[dict[str, str]], columns: list[str]) -> None:
    print(title)
    if not rows:
        print("  (none)")
        print()
        return
    widths = {col: len(col) for col in columns}
    for row in rows:
        for col in columns:
            widths[col] = max(widths[col], len(row.get(col, "")))
    header = "  ".join(col.ljust(widths[col]) for col in columns)
    print(header)
    print("  ".join("-" * widths[col] for col in columns))
    for row in rows:
        print("  ".join(row.get(col, "").ljust(widths[col]) for col in columns))
    print()


def self_test() -> int:
    fresh = registration_payload(None)
    reused = registration_payload("placeholder-key")
    assert fresh["pairingType"] == "PROMPT"
    assert "client-key" not in fresh
    assert reused["client-key"] == "placeholder-key"
    assert "READ_INSTALLED_APPS" in fresh["manifest"]["permissions"]
    apps = summarize_apps(
        {"launchPoints": [{"id": "netflix", "title": "Netflix"}]}
    )
    assert apps == [{"id": "netflix", "title": "Netflix"}]
    inputs = summarize_inputs(
        {"devices": [{"id": "HDMI_1", "appId": "com.webos.app.hdmi1", "label": "HDMI 1"}]}
    )
    assert inputs[0]["layoutId"] == "input:com.webos.app.hdmi1"
    print("self-test passed")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="List installed apps and inputs over SSAP. Pairing happens on the TV."
    )
    parser.add_argument("--host", help="TV address, for example <TV-IP>")
    parser.add_argument(
        "--port",
        type=int,
        help="SSAP port. Default: try 3001 (wss), then 3000 (ws)",
    )
    parser.add_argument(
        "--key-file",
        default=str(DEFAULT_KEY_FILE),
        help="Local file for the client key (default: .tv-client-key)",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=40.0,
        help="Seconds to wait for pairing or a reply (default 40)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print machine-readable JSON instead of tables",
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run local checks without contacting a TV",
    )
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.self_test:
        return self_test()
    if not args.host:
        parser.error("--host <TV-IP> is required unless --self-test is used")

    key_path = Path(args.key_file)
    client_key = load_key(key_path)
    ws = None
    try:
        ws, used_port = open_socket(args.host, args.port, timeout=min(args.timeout, 10.0))
        print(f"connected on port {used_port}")
        new_key = pair(ws, client_key, timeout=args.timeout)
        if new_key != client_key:
            save_key(key_path, new_key)
            print(f"stored client key in {key_path} (gitignored; do not commit this file)")
        else:
            print(f"reused client key from {key_path}")

        launch_points = None
        apps = None
        inputs = None
        errors = []
        try:
            launch_points = summarize_apps(
                request(ws, "com.webos.applicationManager/listLaunchPoints", args.timeout)
            )
        except SsapError as exc:
            errors.append(str(exc))
        try:
            apps = summarize_apps(
                request(ws, "com.webos.applicationManager/listApps", args.timeout)
            )
        except SsapError as exc:
            errors.append(str(exc))
        try:
            inputs = summarize_inputs(
                request(ws, "tv/getExternalInputList", args.timeout)
            )
        except SsapError as exc:
            errors.append(str(exc))

        result = {
            "launchPoints": launch_points or [],
            "apps": apps or [],
            "inputs": inputs or [],
            "errors": errors,
        }
        if args.json:
            print(json.dumps(result, indent=2))
        else:
            print_table("Launch points (home-screen candidates)", result["launchPoints"], ["id", "title"])
            print_table("Installed apps", result["apps"], ["id", "title"])
            print_table(
                "Inputs (layoutId is the form current Home uses for pinned inputs)",
                result["inputs"],
                ["layoutId", "appId", "label"],
            )
            if errors:
                print("Some queries failed:")
                for item in errors:
                    print(f"  {item}")
        return 0 if (launch_points or apps or inputs) else 1
    except (SsapError, WebSocketError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    finally:
        if ws is not None:
            ws.close()


if __name__ == "__main__":
    sys.exit(main())
