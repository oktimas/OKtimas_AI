"""Native Radicale CalDAV/CardDAV repo #128 integration.

Radicale 3.9.3 is GPL-3.0-or-later and is run as a separate localhost process;
no upstream source is copied into OKTIMAS. Services bind only to 127.0.0.1,
use no external authentication, and keep storage in a caller-selected local
directory. Calls never send calendar/contact data to a remote service.
"""
from __future__ import annotations

import atexit
import importlib.util
import os
from pathlib import Path
import secrets
import shutil
import socket
import subprocess
import sys
import threading
import time
from typing import Any
import urllib.error
import urllib.request

REPO = "https://github.com/Kozea/Radicale"
PACKAGE = "Radicale"
PACKAGE_VERSION = "3.9.3"
LICENSE = "GPL-3.0-or-later"
UPSTREAM_COMMIT = "43ac51d1e8f49f5cb7cfba9db20f43c1ee39f3dc"
ROOT = Path(__file__).resolve().parent.parent / "integrations" / "repo128-radicale"
_SERVICES: dict[str, "RadicaleService"] = {}
_LOCK = threading.RLock()


def info() -> dict[str, Any]:
    return {
        "number": 128,
        "name": "Radicale",
        "repo": REPO,
        "package": PACKAGE,
        "package_version": PACKAGE_VERSION,
        "license": LICENSE,
        "upstream_commit": UPSTREAM_COMMIT,
        "integration": "separate pinned localhost Radicale process + native lifecycle tools",
        "native_tools": ["repo128_radicale_start", "repo128_radicale_status", "repo128_radicale_stop", "repo128_radicale_info"],
        "protocols": ["CalDAV", "CardDAV", "HTTP"],
        "package_available": importlib.util.find_spec("radicale") is not None,
        "bind": "127.0.0.1 only",
        "auth": "none only for local trusted use; no remote network service", "rights": "loopback local anonymous rw via generated from_file profile",
        "license_boundary": "GPLv3 separate process; original license retained; not relicensed MIT; no upstream source copied",
    }


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


class RadicaleService:
    """One owned local Radicale child process; no hidden global scheduling."""

    def __init__(self, process: subprocess.Popen, service_id: str, base_url: str, storage_dir: Path, service_dir: Path, config_path: Path, log_path: Path, log_handle: Any):
        self.process = process
        self.service_id = service_id
        self.base_url = base_url
        self.storage_dir = storage_dir
        self.service_dir = service_dir
        self.config_path = config_path
        self.log_path = log_path
        self._log_handle = log_handle

    def status(self) -> dict[str, Any]:
        return {
            "ok": True,
            "service_id": self.service_id,
            "running": self.process.poll() is None,
            "pid": self.process.pid,
            "base_url": self.base_url,
            "storage_dir": str(self.storage_dir),
            "log_path": str(self.log_path),
            "local_only": True,
        }

    def stop(self) -> dict[str, Any]:
        if self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait(timeout=5)
        try:
            self._log_handle.close()
        except Exception:
            pass
        with _LOCK:
            _SERVICES.pop(self.service_id, None)
        return {"ok": True, "service_id": self.service_id, "running": False, "pid": self.process.pid}

    def __enter__(self) -> "RadicaleService":
        return self

    def __exit__(self, *args: Any) -> None:
        self.stop()


def start_radicale(storage_dir: str | os.PathLike[str], *, port: int | None = None, timeout_seconds: int = 20) -> RadicaleService:
    """Start owned local Radicale; no auth/remote bind; no data leaves device."""
    if importlib.util.find_spec("radicale") is None:
        raise RuntimeError("Radicale==3.9.3 is not installed")
    storage = Path(storage_dir).expanduser().resolve()
    storage.mkdir(parents=True, exist_ok=True)
    selected_port = _free_port() if port is None else int(port)
    if not 1 <= selected_port <= 65535:
        raise ValueError("port must be 1..65535")
    service_id = secrets.token_hex(8)
    service_dir = storage.parent / f".oktimas-radicale-{service_id}"
    service_dir.mkdir(parents=True, exist_ok=False)
    config_path = service_dir / "config.ini"
    rights_path = service_dir / "rights.ini"
    log_path = service_dir / "radicale.log"
    base_url = f"http://127.0.0.1:{selected_port}"
    rights_path.write_text("[.*]\nuser: .*\ncollection: .*\npermissions: RWrw\n", encoding="utf-8")
    config_path.write_text(
        "[server]\n"
        f"hosts = 127.0.0.1:{selected_port}\n"
        "[storage]\n"
        f"filesystem_folder = {storage.as_posix()}\n"
        "[auth]\n"
        "type = none\n"
        "[rights]\n"
        "type = from_file\n"
        f"file = {rights_path.as_posix()}\n"
        "[logging]\n"
        "level = warning\n",
        encoding="utf-8",
    )
    log_handle = log_path.open("a", encoding="utf-8")
    command = [sys.executable, "-m", "radicale", "--config", str(config_path)]
    process = subprocess.Popen(
        command,
        stdin=subprocess.DEVNULL,
        stdout=log_handle,
        stderr=subprocess.STDOUT,
        cwd=str(service_dir),
        shell=False,
        env={**os.environ, "PYTHONUNBUFFERED": "1"},
    )
    service = RadicaleService(process, service_id, base_url, storage, service_dir, config_path, log_path, log_handle)
    deadline = time.monotonic() + max(1, min(int(timeout_seconds), 120))
    try:
        while time.monotonic() < deadline:
            if process.poll() is not None:
                raise RuntimeError(f"Radicale exited ({process.returncode}); see {log_path}")
            try:
                with urllib.request.urlopen(base_url + "/", timeout=0.25):
                    break
            except urllib.error.HTTPError:
                break  # HTTP response proves local service readiness
            except (urllib.error.URLError, TimeoutError, ConnectionError, OSError):
                time.sleep(0.05)
        else:
            raise RuntimeError(f"Radicale did not become ready; see {log_path}")
        with _LOCK:
            _SERVICES[service_id] = service
        return service
    except Exception:
        service.stop()
        raise


def request_radicale(
    service_id: str,
    method: str,
    path: str = "/",
    *,
    body: str | bytes | None = None,
    content_type: str = "application/xml; charset=utf-8",
    depth: str | None = None,
    if_none_match: str | None = None,
    if_match: str | None = None,
    timeout_seconds: int = 15,
    max_response_bytes: int = 1024 * 1024,
) -> dict[str, Any]:
    """Issue a bounded request to this service's loopback URL only."""
    with _LOCK:
        service = _SERVICES.get(service_id)
    if service is None:
        raise RuntimeError(f"unknown service_id: {service_id}")
    method = method.upper()
    allowed = {"GET", "PROPFIND", "REPORT", "PUT", "DELETE", "MKCALENDAR", "MKCOL", "PROPPATCH"}
    if method not in allowed:
        raise ValueError(f"method not allowed: {method}")
    if not isinstance(path, str) or not path.startswith("/") or ".." in path or "\\" in path or "?" in path or "#" in path or path.startswith("//"):
        raise ValueError("path must be a local absolute collection/item path without .., ?, #, backslash, or host")
    if len(path) > 2048:
        raise ValueError("path too long")
    if isinstance(body, str):
        payload = body.encode("utf-8")
    elif body is None or isinstance(body, bytes):
        payload = body
    else:
        raise TypeError("body must be string, bytes, or null")
    if payload is not None and len(payload) > 16 * 1024 * 1024:
        raise ValueError("body exceeds 16 MiB")
    headers = {"Content-Type": content_type}
    if depth is not None:
        if depth not in {"0", "1", "infinity"}:
            raise ValueError("depth must be 0, 1, or infinity")
        headers["Depth"] = depth
    if if_none_match is not None:
        headers["If-None-Match"] = if_none_match
    if if_match is not None:
        headers["If-Match"] = if_match
    from urllib.parse import quote
    url = service.base_url + quote(path, safe="/")
    request = urllib.request.Request(url, data=payload, headers=headers, method=method)
    limit = max(1, min(int(max_response_bytes), 16 * 1024 * 1024))
    try:
        with urllib.request.urlopen(request, timeout=max(1, min(int(timeout_seconds), 120))) as response:
            status = response.status
            response_headers = response.headers
            response_body = response.read(limit + 1)
    except urllib.error.HTTPError as exc:
        with exc:
            status = exc.code
            response_headers = exc.headers
            response_body = exc.read(limit + 1)
    truncated = len(response_body) > limit
    response_body = response_body[:limit]
    return {
        "ok": 200 <= status < 300,
        "status": status,
        "method": method,
        "url": url,
        "body": response_body.decode("utf-8", errors="replace"),
        "content_type": response_headers.get("Content-Type", ""),
        "etag": response_headers.get("ETag", ""),
        "truncated": truncated,
    }


def tool_request(**kwargs: Any) -> dict[str, Any]:
    try:
        return request_radicale(**kwargs)
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def stop_radicale(service_id: str) -> dict[str, Any]:
    with _LOCK:
        service = _SERVICES.get(service_id)
    if service is None:
        return {"ok": False, "error": f"unknown service_id: {service_id}"}
    return service.stop()


def service_status(service_id: str) -> dict[str, Any]:
    with _LOCK:
        service = _SERVICES.get(service_id)
    return service.status() if service else {"ok": False, "error": f"unknown service_id: {service_id}", "running": False}


def tool_start(**kwargs: Any) -> dict[str, Any]:
    try:
        service = start_radicale(**kwargs)
        return service.status()
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def tool_stop(service_id: str) -> dict[str, Any]:
    return stop_radicale(service_id)


def tool_status(service_id: str) -> dict[str, Any]:
    return service_status(service_id)


def tool_info() -> dict[str, Any]:
    return info()


def _stop_all() -> None:
    with _LOCK:
        services = list(_SERVICES.values())
    for service in services:
        try:
            service.stop()
        except Exception:
            pass


atexit.register(_stop_all)

__all__ = ["REPO", "PACKAGE", "PACKAGE_VERSION", "LICENSE", "RadicaleService", "info", "start_radicale", "stop_radicale", "service_status", "tool_start", "tool_stop", "tool_status", "tool_request", "tool_info", "request_radicale"]
