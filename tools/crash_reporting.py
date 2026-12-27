#!/usr/bin/env python
"""
Crash Reporting v1.0 - Local-First Crash Capture and Reports.

Professional crash reporting implementation supporting:
- sys.excepthook and threading.excepthook installation
- Crash record capture with stack trace and context
- PII/PHI redaction before persistence (guardrails v2)
- Local-only JSON report files (no network egress by default)
- Report listing, detail, and retention pruning
- Observability counters
"""

from dataclasses import dataclass, field
import json
import os
import platform
import sys
import threading
import time
import traceback
import uuid
from typing import Any, Dict, List, Optional


DEFAULT_REPORT_DIR = os.path.join("brain", "crash_reports")


@dataclass
class CrashRecord:
    """Represents a captured crash."""
    crash_id: str
    timestamp: float
    exc_type: str
    exc_message: str
    traceback_text: str
    context: Dict[str, Any] = field(default_factory=dict)
    thread_name: str = "main"
    redacted: bool = False
    environment: Dict[str, str] = field(default_factory=dict)


class CrashReporter:
    """Professional Crash Reporting implementation supporting:
    - Exception hooks (main thread + threading)
    - Local-only JSON reports with PII redaction
    - Listing/pruning and statistics
    """

    def __init__(self, report_dir: str = DEFAULT_REPORT_DIR, guardrails=None,
                 observability=None, max_reports: int = 200):
        self.report_dir = report_dir
        self.guardrails = guardrails
        self.observability = observability
        self.max_reports = max_reports
        self.records: List[CrashRecord] = []
        self._installed = False
        self._original_excepthook = None
        self._original_thread_hook = None
        os.makedirs(self.report_dir, exist_ok=True)

    def set_guardrails(self, guardrails):
        self.guardrails = guardrails

    def set_observability(self, observability):
        self.observability = observability

    def capture_exception(self, exc: BaseException, context: Optional[Dict[str, Any]] = None,
                          thread_name: str = "main") -> CrashRecord:
        """Capture an exception into a CrashRecord and persist it locally."""
        tb_text = "".join(traceback.format_exception(type(exc), exc, exc.__traceback__))
        record = CrashRecord(
            crash_id=str(uuid.uuid4()),
            timestamp=time.time(),
            exc_type=type(exc).__name__,
            exc_message=str(exc),
            traceback_text=tb_text,
            context=context or {},
            thread_name=thread_name,
            environment={
                "python": sys.version.split()[0],
                "platform": platform.platform(),
                "cwd": os.getcwd(),
            },
        )

        # PII redaction before persistence
        if self.guardrails:
            combined = record.exc_message + "\n" + record.traceback_text
            pii = self.guardrails.detect_and_redact_pii(combined)
            phi = self.guardrails.detect_and_redact_phi(combined)
            if getattr(pii, "detected", False) or getattr(phi, "detected", False):
                record.exc_message = self._redact(record.exc_message)
                record.traceback_text = self._redact(record.traceback_text)
                record.redacted = True

        self.records.append(record)
        self._persist(record)
        self._prune()

        if self.observability:
            self.observability.increment_counter("crash_total")
            if record.redacted:
                self.observability.increment_counter("crash_redacted")

        return record

    def _redact(self, text: str) -> str:
        """Best-effort redaction using guardrails if available, else placeholder."""
        if self.guardrails:
            try:
                res = self.guardrails.detect_and_redact_pii(text)
                redacted = getattr(res, "redacted_text", None)
                if redacted:
                    return redacted
            except Exception:
                pass
        return "[REDACTED]"

    def _persist(self, record: CrashRecord) -> None:
        path = os.path.join(self.report_dir, "crash_%s.json" % record.crash_id)
        payload = {
            "crash_id": record.crash_id,
            "timestamp": record.timestamp,
            "time_str": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(record.timestamp)),
            "exc_type": record.exc_type,
            "exc_message": record.exc_message,
            "traceback": record.traceback_text,
            "context": record.context,
            "thread_name": record.thread_name,
            "redacted": record.redacted,
            "environment": record.environment,
        }
        with open(path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)

    def _prune(self) -> None:
        """Delete oldest reports above max_reports."""
        try:
            files = sorted(
                (os.path.join(self.report_dir, n) for n in os.listdir(self.report_dir) if n.startswith("crash_")),
                key=os.path.getmtime,
            )
            while len(files) > self.max_reports:
                oldest = files.pop(0)
                try:
                    os.remove(oldest)
                except OSError:
                    pass
        except OSError:
            pass

    def install_hooks(self) -> bool:
        """Install sys.excepthook and threading.excepthook. Returns True if installed now."""
        if self._installed:
            return False
        self._original_excepthook = sys.excepthook
        self._original_thread_hook = getattr(threading, "excepthook", None)

        def _main_hook(exc_type, exc_value, exc_tb):
            try:
                self.capture_exception(exc_value)
            finally:
                if self._original_excepthook:
                    self._original_excepthook(exc_type, exc_value, exc_tb)

        def _thread_hook(args):
            try:
                self.capture_exception(
                    args.exc_value,
                    context={"thread": getattr(args.thread, "name", "unknown")},
                    thread_name=getattr(args.thread, "name", "unknown"),
                )
            finally:
                if self._original_thread_hook:
                    self._original_thread_hook(args)

        sys.excepthook = _main_hook
        if hasattr(threading, "excepthook"):
            threading.excepthook = _thread_hook
        self._installed = True
        return True

    def uninstall_hooks(self) -> bool:
        if not self._installed:
            return False
        if self._original_excepthook:
            sys.excepthook = self._original_excepthook
        if self._original_thread_hook and hasattr(threading, "excepthook"):
            threading.excepthook = self._original_thread_hook
        self._installed = False
        return True

    def list_reports(self, limit: int = 20) -> List[str]:
        """List crash report file paths, newest first."""
        try:
            files = [
                os.path.join(self.report_dir, n)
                for n in os.listdir(self.report_dir)
                if n.startswith("crash_") and n.endswith(".json")
            ]
            files.sort(key=os.path.getmtime, reverse=True)
            return files[:limit]
        except OSError:
            return []

    def read_report(self, path: str) -> Optional[Dict[str, Any]]:
        """Read a crash report JSON."""
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (OSError, json.JSONDecodeError):
            return None

    def get_stats(self) -> Dict[str, Any]:
        return {
            "captured_total": len(self.records),
            "stored_reports": len(self.list_reports(limit=self.max_reports)),
            "hooks_installed": self._installed,
            "report_dir": self.report_dir,
            "redacted_total": sum(1 for r in self.records if r.redacted),
            "by_type": self._by_type(),
        }

    def _by_type(self) -> Dict[str, int]:
        out: Dict[str, int] = {}
        for r in self.records:
            out[r.exc_type] = out.get(r.exc_type, 0) + 1
        return out


if __name__ == "__main__":
    print("=== Crash Reporting Test ===")
    reporter = CrashReporter(report_dir=os.path.join("brain", "crash_reports_test"))

    # Manual capture
    try:
        raise ValueError("test crash with email john@example.com")
    except ValueError as e:
        rec = reporter.capture_exception(e, context={"module": "self_test"})
        print("Captured: %s (%s)" % (rec.exc_type, rec.exc_message[:40]))

    # Hooks
    installed = reporter.install_hooks()
    print("Hooks installed: %s" % installed)
    reporter.uninstall_hooks()

    print("Reports: %d" % len(reporter.list_reports()))
    print("Stats: %s" % reporter.get_stats())
    print("=== Crash Reporting Test Complete ===")
