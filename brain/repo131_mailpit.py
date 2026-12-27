"""Native Mailpit 1.34.1 integration (repo #131), local-only safe service.

A pinned upstream MIT Windows binary is bundled; other platforms may use an
explicit external ``mailpit`` executable. No upstream source code is modified.
No relay, forwarding, webhook, remote bind, update check, external TLS relax,
or message sending outside the owned loopback instance is enabled.
"""
from __future__ import annotations

import atexit
import email.message
import json
import os
from pathlib import Path
import secrets
import shutil
import smtplib
import socket
import subprocess
import sys
import threading
import time
from typing import Any
import urllib.error
import urllib.request

REPO = "https://github.com/axllent/mailpit"
PACKAGE = "github.com/axllent/mailpit"
PACKAGE_VERSION = "1.34.1"
LICENSE = "MIT"
UPSTREAM_COMMIT = "2b3554cde297c844a44451be2401b85d2c8804a4"
UPSTREAM_TAG = "v1.34.1"
BINARY_SHA256 = "1651E3CE0FB6A4C3DEA7278DA48A07D56BF012F5EEFCB63D510C2E44A4B53CF5"
ROOT = Path(__file__).resolve().parent.parent / "integrations" / "repo131-mailpit"
BUNDLED_WINDOWS = ROOT / "bin" / "windows-amd64" / "mailpit.exe"
_SERVICES: dict[str, "MailpitService"] = {}
_LOCK = threading.RLock()
_METHODS = {"GET", "POST", "PUT", "PATCH", "DELETE"}


def info() -> dict[str, Any]:
    executable = _executable(None)
    return {
        "number": 131,
        "name": "Mailpit",
        "repo": REPO,
        "package": PACKAGE,
        "package_version": PACKAGE_VERSION,
        "license": LICENSE,
        "upstream_commit": UPSTREAM_COMMIT,
        "upstream_tag": UPSTREAM_TAG,
        "integration": "pinned upstream binary + native owned localhost lifecycle + safe REST + SMTP test injection",
        "native_tools": ["repo131_mailpit_start", "repo131_mailpit_status", "repo131_mailpit_request", "repo131_mailpit_send_test_message", "repo131_mailpit_stop", "repo131_mailpit_info"],
        "executable": str(executable) if executable else None,
        "executable_available": executable is not None,
        "bundled_windows_sha256": BINARY_SHA256,
        "bind": "127.0.0.1 only",
        "database": "temporary in-memory upstream database",
        "security": ["no external relay/forward/webhook", "no update check", "no send-api any-auth", "no remote CSS/fonts/internal HTTP", "no TLS verification relax", "loopback-only"],
        "features": ["SMTP capture", "web UI", "REST API", "MIME/attachments", "HTML/text", "search/tag upstream", "optional POP3 upstream not enabled"],
    }


def _executable(executable: str | os.PathLike[str] | None) -> Path | None:
    if executable is not None:
        path = Path(executable).expanduser().resolve()
        return path if path.is_file() else None
    if sys.platform == "win32" and BUNDLED_WINDOWS.is_file():
        return BUNDLED_WINDOWS
    found = shutil.which("mailpit")
    return Path(found).resolve() if found else None


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


class MailpitService:
    def __init__(self, process: subprocess.Popen, service_id: str, smtp_port: int, http_port: int, base_url: str, log_path: Path, log_handle: Any):
        self.process = process
        self.service_id = service_id
        self.smtp_host = "127.0.0.1"
        self.smtp_port = smtp_port
        self.http_port = http_port
        self.base_url = base_url
        self.log_path = log_path
        self._log_handle = log_handle

    def status(self) -> dict[str, Any]:
        return {"ok": True, "service_id": self.service_id, "running": self.process.poll() is None, "pid": self.process.pid, "smtp": {"host": self.smtp_host, "port": self.smtp_port}, "base_url": self.base_url, "log_path": str(self.log_path), "local_only": True}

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

    def __enter__(self) -> "MailpitService":
        return self

    def __exit__(self, *args: Any) -> None:
        self.stop()


def start_mailpit(*, executable: str | os.PathLike[str] | None = None, smtp_port: int | None = None, http_port: int | None = None, timeout_seconds: int = 20, max_messages: int = 500, max_message_size_mb: int = 50) -> MailpitService:
    exe = _executable(executable)
    if exe is None:
        raise RuntimeError("Mailpit executable not found; use bundled Windows binary or explicit external mailpit")
    smtp = _free_port() if smtp_port is None else int(smtp_port)
    http = _free_port() if http_port is None else int(http_port)
    if not 1 <= smtp <= 65535 or not 1 <= http <= 65535 or smtp == http:
        raise ValueError("distinct valid SMTP/HTTP ports required")
    if not 1 <= int(max_messages) <= 1_000_000 or not 1 <= int(max_message_size_mb) <= 1024:
        raise ValueError("invalid max_messages/max_message_size_mb")
    service_id = secrets.token_hex(8)
    log_path = exe.parent / f".oktimas-mailpit-{service_id}.log"
    # Keep logs beside code only for diagnostics; never write secrets; no email body logging is added.
    log_handle = log_path.open("a", encoding="utf-8")
    args = [
        str(exe), "--listen", f"127.0.0.1:{http}", "--smtp", f"127.0.0.1:{smtp}",
        "--database", "temp", "--disable-version-check=true", "--disable-auto-vacuum=true",
        "--block-remote-css-and-fonts=true", "--allow-internal-http-requests=false",
        "--allow-untrusted-tls=false", "--hide-delete-all-button=true", "--smtp-disable-rdns=true",
        "--max", str(max_messages), "--max-message-size", str(max_message_size_mb),
    ]
    process = subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=log_handle, stderr=subprocess.STDOUT, shell=False, env={**os.environ, "MP_SEND_API_AUTH_ACCEPT_ANY": "false"})
    base_url = f"http://127.0.0.1:{http}"
    service = MailpitService(process, service_id, smtp, http, base_url, log_path, log_handle)
    deadline = time.monotonic() + max(1, min(int(timeout_seconds), 120))
    try:
        while time.monotonic() < deadline:
            if process.poll() is not None:
                raise RuntimeError(f"Mailpit exited ({process.returncode}); see {log_path}")
            try:
                with urllib.request.urlopen(base_url + "/readyz", timeout=0.25):
                    break
            except urllib.error.HTTPError:
                break
            except (urllib.error.URLError, TimeoutError, ConnectionError, OSError):
                time.sleep(0.05)
        else:
            raise RuntimeError(f"Mailpit did not become ready; see {log_path}")
        with _LOCK:
            _SERVICES[service_id] = service
        return service
    except Exception:
        service.stop()
        raise


def _service(service_id: str) -> MailpitService:
    with _LOCK:
        service = _SERVICES.get(service_id)
    if service is None:
        raise RuntimeError(f"unknown service_id: {service_id}")
    return service


def request_mailpit(service_id: str, method: str, path: str, *, body: str | bytes | None = None, content_type: str = "application/json", timeout_seconds: int = 15, max_response_bytes: int = 1024 * 1024) -> dict[str, Any]:
    service = _service(service_id)
    method = method.upper()
    if method not in _METHODS:
        raise ValueError("method not allowed")
    if not isinstance(path, str) or not path.startswith("/") or path.startswith("//") or ".." in path or "\\" in path or "#" in path or len(path) > 2048:
        raise ValueError("invalid local Mailpit API path")
    payload = body.encode("utf-8") if isinstance(body, str) else body
    if payload is not None and not isinstance(payload, bytes):
        raise TypeError("body must be string, bytes, or null")
    if payload is not None and len(payload) > 16 * 1024 * 1024:
        raise ValueError("body exceeds 16 MiB")
    url = service.base_url + path
    request = urllib.request.Request(url, data=payload, headers={"Content-Type": content_type}, method=method)
    limit = max(1, min(int(max_response_bytes), 16 * 1024 * 1024))
    try:
        with urllib.request.urlopen(request, timeout=max(1, min(int(timeout_seconds), 120))) as response:
            status = response.status
            response_body = response.read(limit + 1)
    except urllib.error.HTTPError as exc:
        with exc:
            status = exc.code
            response_body = exc.read(limit + 1)
    truncated = len(response_body) > limit
    return {"ok": 200 <= status < 300, "status": status, "body": response_body[:limit].decode("utf-8", errors="replace"), "truncated": truncated, "url": url}


def send_test_message(service_id: str, *, from_addr: str, to_addrs: list[str], subject: str, text: str = "", html: str = "", message_id: str | None = None, timeout_seconds: int = 15) -> dict[str, Any]:
    """Send a synthetic message ONLY to owned loopback Mailpit SMTP, never relay."""
    service = _service(service_id)
    if not from_addr or not to_addrs or len(to_addrs) > 100 or any(not x or "\r" in x or "\n" in x for x in [from_addr, *to_addrs]):
        raise ValueError("valid bounded sender/recipients required; no header injection")
    if "\r" in subject or "\n" in subject or len(subject) > 998 or len(text) > 16 * 1024 * 1024 or len(html) > 16 * 1024 * 1024:
        raise ValueError("invalid subject/body size")
    message = email.message.EmailMessage()
    message["From"] = from_addr
    message["To"] = ", ".join(to_addrs)
    message["Subject"] = subject
    if message_id:
        if "\r" in message_id or "\n" in message_id or len(message_id) > 998:
            raise ValueError("invalid message_id")
        message["Message-ID"] = message_id
    message.set_content(text)
    if html:
        message.add_alternative(html, subtype="html")
    with smtplib.SMTP(service.smtp_host, service.smtp_port, timeout=max(1, min(int(timeout_seconds), 120))) as smtp:
        refused = smtp.send_message(message, from_addr=from_addr, to_addrs=to_addrs)
    return {"ok": not refused, "refused": {key: value for key, value in refused.items()}, "recipients": len(to_addrs), "local_only": True}


def service_status(service_id: str) -> dict[str, Any]:
    try:
        return _service(service_id).status()
    except Exception as exc:
        return {"ok": False, "error": str(exc), "running": False}


def stop_mailpit(service_id: str) -> dict[str, Any]:
    try:
        return _service(service_id).stop()
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def tool_start(**kwargs: Any) -> dict[str, Any]:
    try:
        return start_mailpit(**kwargs).status()
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def tool_request(**kwargs: Any) -> dict[str, Any]:
    try:
        return request_mailpit(**kwargs)
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def tool_send_test_message(**kwargs: Any) -> dict[str, Any]:
    try:
        return send_test_message(**kwargs)
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def tool_stop(service_id: str) -> dict[str, Any]:
    return stop_mailpit(service_id)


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

__all__ = ["REPO", "PACKAGE", "PACKAGE_VERSION", "LICENSE", "MailpitService", "info", "start_mailpit", "request_mailpit", "send_test_message", "service_status", "stop_mailpit", "tool_start", "tool_request", "tool_send_test_message", "tool_stop", "tool_status", "tool_info"]
