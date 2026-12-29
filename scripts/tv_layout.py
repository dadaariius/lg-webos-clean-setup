#!/usr/bin/env python3
"""Read, back up, apply, or restore the Clean Your TV Home layout.

The Home app stores tile order in localStorage under the key tvhome.layout.
This script talks to the Developer Mode web inspector on <TV-IP>:9998 using
the Chrome DevTools Protocol.

The Home app must be open on the TV. Developer Mode must be active.

Current Home (checked against launcher/app-library.js in
Razdva122/clean-your-tv-lg-webos) expects JSON with at least:
  version (must be 1), ids, hidden, catalog
and may also store showAddApp and catalogConfirmed.

A short file that only contains ids and hidden is accepted. This script
then copies catalog and the other fields from the live value so Home does
not reject the write.

This script was not re-run against a TV while this repository was published.
Treat a first use as untested on your set until you confirm the result.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional
from urllib.parse import urlparse, urlunparse

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from _ws import WebSocketError, connect  # noqa: E402

LAYOUT_KEY = "tvhome.layout"
HOME_APP_ID = "com.gathin.tvhome"
DEFAULT_BACKUP_DIR = Path("backups")
INSPECTOR_PORT = 9998


class LayoutError(Exception):
    """Raised when the layout or inspector response is unusable."""


def http_get_json(url: str, timeout: float = 8.0) -> Any:
    request = urllib.request.Request(url, headers={"Accept": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read()
    except urllib.error.URLError as exc:
        raise LayoutError(
            f"could not reach the inspector at {url}. "
            "Confirm Developer Mode is on, the TV is reachable, and Home is open."
        ) from exc
    try:
        return json.loads(raw.decode("utf-8"))
    except json.JSONDecodeError as exc:
        raise LayoutError(f"inspector at {url} did not return JSON") from exc


def list_targets(host: str, port: int) -> list[dict[str, Any]]:
    last_error: Optional[Exception] = None
    for path in ("/json/list", "/json"):
        url = f"http://{host}:{port}{path}"
        try:
            data = http_get_json(url)
        except LayoutError as exc:
            last_error = exc
            continue
        if isinstance(data, list):
            return data
        last_error = LayoutError(f"{url} did not return a target list")
    raise LayoutError(str(last_error) if last_error else "no inspector targets")


def pick_home_target(targets: list[dict[str, Any]]) -> dict[str, Any]:
    pages = [t for t in targets if t.get("type") in (None, "page") or "webSocketDebuggerUrl" in t]
    matches = []
    for target in pages:
        blob = " ".join(
            str(target.get(key, "")) for key in ("url", "title", "description")
        ).lower()
        if HOME_APP_ID in blob or "tvhome" in blob or blob.strip() == "home":
            matches.append(target)
    if len(matches) == 1:
        return matches[0]
    if len(matches) > 1:
        return matches[0]
    titles = []
    for target in pages:
        titles.append(
            f"  title={target.get('title')!r} url={target.get('url')!r}"
        )
    listed = "\n".join(titles) if titles else "  (none)"
    raise LayoutError(
        "could not find the Clean Your TV Home page on the inspector.\n"
        "Open Home on the TV, then retry. Visible targets:\n"
        f"{listed}"
    )


class CdpSession:
    def __init__(self, ws_url: str, timeout: float = 10.0):
        self._ws = connect(ws_url, timeout=timeout, insecure_tls=False)
        self._next_id = 1
        self._timeout = timeout

    def call(self, method: str, params: Optional[dict[str, Any]] = None) -> Any:
        msg_id = self._next_id
        self._next_id += 1
        payload = {"id": msg_id, "method": method}
        if params:
            payload["params"] = params
        self._ws.send_text(json.dumps(payload))
        deadline = time.time() + self._timeout
        while True:
            remaining = deadline - time.time()
            if remaining <= 0:
                raise LayoutError(f"timed out waiting for {method}")
            raw = self._ws.recv_text(timeout=remaining)
            try:
                message = json.loads(raw)
            except json.JSONDecodeError:
                continue
            if message.get("id") != msg_id:
                continue
            if "error" in message:
                raise LayoutError(f"{method} failed: {message['error']}")
            return message.get("result")

    def evaluate(self, expression: str) -> Any:
        result = self.call(
            "Runtime.evaluate",
            {
                "expression": expression,
                "returnByValue": True,
                "awaitPromise": False,
            },
        )
        if not isinstance(result, dict):
            raise LayoutError("Runtime.evaluate returned an unexpected result")
        if result.get("exceptionDetails"):
            text = result["exceptionDetails"].get("text", "JavaScript exception")
            raise LayoutError(f"inspector evaluation failed: {text}")
        remote = result.get("result") or {}
        if remote.get("subtype") == "error":
            raise LayoutError(remote.get("description") or "JavaScript error")
        return remote.get("value")

    def close(self) -> None:
        self._ws.close()


def parse_layout(raw: Optional[str]) -> Optional[dict[str, Any]]:
    if raw is None or raw == "":
        return None
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise LayoutError("tvhome.layout is not valid JSON") from exc
    if not isinstance(data, dict):
        raise LayoutError("tvhome.layout is not a JSON object")
    return data


def validate_short_or_full(data: dict[str, Any], require_catalog: bool) -> None:
    if not isinstance(data.get("ids"), list) or not all(
        isinstance(item, str) and item for item in data["ids"]
    ):
        raise LayoutError("layout ids must be a list of non-empty strings")
    if "hidden" in data:
        if not isinstance(data["hidden"], list) or not all(
            isinstance(item, str) and item for item in data["hidden"]
        ):
            raise LayoutError("layout hidden must be a list of non-empty strings")
    if require_catalog:
        if data.get("version") != 1:
            raise LayoutError("stored layout version must be 1")
        if not isinstance(data.get("catalog"), list):
            raise LayoutError("stored layout is missing a catalog array")


def merge_layout(current: dict[str, Any], desired: dict[str, Any]) -> dict[str, Any]:
    validate_short_or_full(current, require_catalog=True)
    validate_short_or_full(desired, require_catalog=False)
    merged = {
        "version": 1,
        "ids": list(desired["ids"]),
        "hidden": list(desired.get("hidden", current.get("hidden", []))),
        "catalog": current["catalog"],
        "showAddApp": current.get("showAddApp", True),
    }
    if current.get("catalogConfirmed") is True:
        merged["catalogConfirmed"] = True
    if "catalog" in desired:
        # Keep the live catalog. A user-edited catalog is easy to get wrong
        # and Home uses it as inventory metadata, not as the visible order.
        pass
    return merged


def backup_layout(raw: Optional[str], backup_dir: Path) -> Path:
    backup_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    path = backup_dir / f"tvhome.layout.{stamp}.json"
    payload = {
        "savedAt": stamp,
        "key": LAYOUT_KEY,
        "value": raw,
    }
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return path


def load_backup(path: Path) -> Optional[str]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, dict) and "value" in data and data.get("key") == LAYOUT_KEY:
        value = data["value"]
        if value is None or isinstance(value, str):
            return value
        raise LayoutError("backup value must be a string or null")
    if isinstance(data, dict) and "ids" in data:
        return json.dumps(data, separators=(",", ":"))
    raise LayoutError("backup file is not a layout backup or a layout object")


def read_current(session: CdpSession) -> Optional[str]:
    value = session.evaluate(f"localStorage.getItem({json.dumps(LAYOUT_KEY)})")
    if value is None:
        return None
    if not isinstance(value, str):
        raise LayoutError("tvhome.layout is not a string")
    return value


def write_layout(session: CdpSession, raw: str) -> None:
    expression = (
        "localStorage.setItem("
        f"{json.dumps(LAYOUT_KEY)}, {json.dumps(raw)}"
        "); localStorage.getItem("
        f"{json.dumps(LAYOUT_KEY)})"
    )
    written = session.evaluate(expression)
    if written != raw:
        raise LayoutError("the TV did not keep the written layout")


def reload_home(session: CdpSession) -> None:
    try:
        session.call("Page.reload", {"ignoreCache": False})
    except (LayoutError, WebSocketError):
        session.evaluate("location.reload()")


def connect_home(host: str, port: int) -> CdpSession:
    targets = list_targets(host, port)
    target = pick_home_target(targets)
    ws_url = target.get("webSocketDebuggerUrl")
    if not ws_url:
        raise LayoutError("inspector target has no webSocketDebuggerUrl")
    # Some firmware advertises a loopback URL. Rewrite the host to the TV.
    parsed = urlparse(ws_url)
    advertised = parsed.hostname or ""
    if advertised in {"localhost"} or advertised.startswith("127."):
        port = parsed.port or INSPECTOR_PORT
        ws_url = urlunparse(parsed._replace(netloc=f"{host}:{port}"))
    return CdpSession(ws_url)


def cmd_dump(args: argparse.Namespace) -> int:
    session = connect_home(args.host, args.port)
    try:
        raw = read_current(session)
    finally:
        session.close()
    if raw is None:
        print("tvhome.layout is empty. Open Home once so it can create a layout.")
        return 1
    parsed = parse_layout(raw)
    print(json.dumps(parsed, indent=2))
    return 0


def cmd_apply(args: argparse.Namespace) -> int:
    desired = json.loads(Path(args.layout).read_text(encoding="utf-8"))
    if not isinstance(desired, dict):
        raise LayoutError("layout file must contain a JSON object")
    session = connect_home(args.host, args.port)
    try:
        raw = read_current(session)
        current = parse_layout(raw)
        if current is None:
            raise LayoutError(
                "tvhome.layout is empty. Open Home once, then retry so the "
                "script can keep the existing catalog."
            )
        backup_path = backup_layout(raw, Path(args.backup_dir))
        print(f"backed up current layout to {backup_path}")
        merged = merge_layout(current, desired)
        write_layout(session, json.dumps(merged, separators=(",", ":")))
        if not args.no_reload:
            reload_home(session)
            print("wrote layout and asked Home to reload")
        else:
            print("wrote layout; reload Home on the TV to see the change")
    finally:
        session.close()
    return 0


def cmd_restore(args: argparse.Namespace) -> int:
    restored = load_backup(Path(args.restore))
    session = connect_home(args.host, args.port)
    try:
        raw = read_current(session)
        backup_path = backup_layout(raw, Path(args.backup_dir))
        print(f"backed up current layout to {backup_path}")
        if restored is None:
            session.evaluate(f"localStorage.removeItem({json.dumps(LAYOUT_KEY)})")
        else:
            parsed = parse_layout(restored)
            if parsed is None:
                raise LayoutError("restore value is empty")
            if "catalog" not in parsed:
                current = parse_layout(raw)
                if current is None:
                    raise LayoutError(
                        "restore file has no catalog and the TV has no current layout"
                    )
                parsed = merge_layout(current, parsed)
                restored = json.dumps(parsed, separators=(",", ":"))
            write_layout(session, restored if isinstance(restored, str) else json.dumps(parsed))
        if not args.no_reload:
            reload_home(session)
            print("restored layout and asked Home to reload")
        else:
            print("restored layout; reload Home on the TV to see the change")
    finally:
        session.close()
    return 0


def self_test() -> int:
    current = {
        "version": 1,
        "ids": ["netflix", "youtube.leanback.v4"],
        "hidden": ["sky"],
        "catalog": [{"id": "netflix", "title": "Netflix", "icon": "x"}],
        "showAddApp": True,
        "catalogConfirmed": True,
    }
    desired = {
        "ids": [
            "netflix",
            "sky",
            "youtube.leanback.v4",
            "com.apple.appletv",
            "com.webos.app.hdmi1",
        ],
        "hidden": [],
    }
    merged = merge_layout(current, desired)
    assert merged["version"] == 1
    assert merged["ids"] == desired["ids"]
    assert merged["hidden"] == []
    assert merged["catalog"] == current["catalog"]
    assert merged["catalogConfirmed"] is True
    try:
        merge_layout({"ids": ["a"], "hidden": []}, desired)
    except LayoutError:
        pass
    else:
        raise AssertionError("merge should reject a current layout without catalog")
    print("self-test passed")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Back up, apply, or restore the Clean Your TV Home layout "
            "through the Developer Mode inspector."
        )
    )
    parser.add_argument("--host", help="TV address, for example <TV-IP>")
    parser.add_argument(
        "--port",
        type=int,
        default=INSPECTOR_PORT,
        help="Inspector port (default 9998)",
    )
    parser.add_argument(
        "--backup-dir",
        default=str(DEFAULT_BACKUP_DIR),
        help="Directory for layout backups (default: backups/)",
    )
    parser.add_argument("--dump", action="store_true", help="Print the current layout")
    parser.add_argument("--layout", help="JSON file with ids and hidden lists")
    parser.add_argument("--restore", help="Backup file written by this script")
    parser.add_argument(
        "--no-reload",
        action="store_true",
        help="Write localStorage without asking Home to reload",
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run local merge checks without contacting a TV",
    )
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.self_test:
        return self_test()
    if not args.host:
        parser.error("--host <TV-IP> is required unless --self-test is used")
    try:
        if args.dump:
            return cmd_dump(args)
        if args.restore:
            return cmd_restore(args)
        if args.layout:
            return cmd_apply(args)
        parser.error("choose one of --dump, --layout, or --restore")
    except (LayoutError, WebSocketError, OSError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
