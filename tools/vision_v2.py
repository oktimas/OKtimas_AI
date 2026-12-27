#!/usr/bin/env python
"""
Vision v2 - Image Understanding and OCR with Safety Gates.

Professional vision implementation supporting:
- Image loading and metadata (format, size, mode)
- OCR text extraction with pluggable backends (pytesseract when available)
- Image content safety evaluation via guardrails v2
- Sensitive-image HOLD gate (human-in-loop for flagged content)
- Integration with desktop_safety and observability
- Batch analysis and statistics
"""

from dataclasses import dataclass, field
import os
import time
import uuid
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple


class VisionStatus(Enum):
    """Enum representing vision analysis status."""
    OK = "ok"
    REVIEW = "review"
    HOLD = "hold"
    BLOCK = "block"


class ImageTask(Enum):
    """Enum representing vision task types."""
    DESCRIBE = "describe"
    OCR = "ocr"
    CLASSIFY = "classify"
    SAFETY_SCAN = "safety_scan"


@dataclass
class ImageMeta:
    """Metadata for an image."""
    image_id: str
    path: str
    format: str = "unknown"
    width: int = 0
    height: int = 0
    mode: str = "unknown"
    size_bytes: int = 0
    created_at: float = field(default_factory=time.time)


@dataclass
class VisionResult:
    """Result of a vision task."""
    image_id: str
    task: ImageTask
    status: VisionStatus
    text: str = ""
    labels: List[str] = field(default_factory=list)
    reasons: List[str] = field(default_factory=list)
    confidence: float = 0.0
    hold_token: Optional[str] = None
    elapsed_ms: float = 0.0


class VisionV2:
    """Professional Vision v2 implementation supporting:
    - Image loading and metadata
    - OCR text extraction (pytesseract optional)
    - Content safety evaluation via guardrails v2
    - Sensitive-image HOLD gate
    - Batch analysis and statistics
    """

    SENSITIVE_LABEL_HINTS = ("id_card", "passport", "credit_card", "bank", "medical", "nsfw", "weapon")

    def __init__(self, guardrails=None, observability=None):
        self.guardrails = guardrails
        self.observability = observability
        self.results: List[VisionResult] = []
        self.held: Dict[str, VisionResult] = {}
        self.max_history = 500

    def set_guardrails(self, guardrails):
        self.guardrails = guardrails

    def set_observability(self, observability):
        self.observability = observability

    def load_image(self, path: str) -> ImageMeta:
        """Load image metadata (Pillow optional)."""
        if not os.path.exists(path):
            raise FileNotFoundError("Image not found: %s" % path)
        size_bytes = os.path.getsize(path)
        meta = ImageMeta(
            image_id=str(uuid.uuid4()),
            path=os.path.abspath(path),
            size_bytes=size_bytes,
        )
        try:
            from PIL import Image  # type: ignore
            with Image.open(path) as img:
                meta.format = img.format or "unknown"
                meta.width, meta.height = img.size
                meta.mode = img.mode
        except ImportError:
            meta.format = os.path.splitext(path)[1].lstrip(".").upper() or "unknown"
        return meta

    def ocr(self, path: str) -> VisionResult:
        """OCR text extraction. Uses pytesseract when available."""
        start = time.time()
        meta = self.load_image(path)
        text = ""
        reasons: List[str] = []
        confidence = 0.0

        try:
            import pytesseract  # type: ignore
            from PIL import Image  # type: ignore
            try:
                with Image.open(path) as img:
                    text = pytesseract.image_to_string(img) or ""
                    confidence = 0.9
            except pytesseract.TesseractNotFoundError:
                reasons.append("tesseract binary not installed - OCR skipped")
                confidence = 0.0
            except Exception as ocr_err:
                reasons.append("OCR failed: %s" % str(ocr_err)[:80])
                confidence = 0.0
        except ImportError:
            reasons.append("pytesseract/Pillow not installed - OCR backend unavailable")
            confidence = 0.0

        status = VisionStatus.OK
        reasons.extend(self._scan_text_safety(text))
        if any("BLOCK" in r for r in reasons):
            status = VisionStatus.BLOCK
        elif any("PII" in r or "PHI" in r for r in reasons):
            status = VisionStatus.REVIEW

        result = VisionResult(
            image_id=meta.image_id,
            task=ImageTask.OCR,
            status=status,
            text=text,
            reasons=reasons,
            confidence=confidence,
            elapsed_ms=round((time.time() - start) * 1000, 2),
        )
        self._record(result)
        return result

    def describe(self, path: str) -> VisionResult:
        """Basic description: metadata-based labels (no heavy model)."""
        start = time.time()
        meta = self.load_image(path)
        labels = [meta.format.lower()]
        if meta.width and meta.height:
            ratio = meta.width / max(1, meta.height)
            if ratio > 1.4:
                labels.append("landscape")
            elif ratio < 0.7:
                labels.append("portrait")
            else:
                labels.append("square")
            if meta.width * meta.height < 500_000:
                labels.append("low_resolution")
            else:
                labels.append("high_resolution")

        result = VisionResult(
            image_id=meta.image_id,
            task=ImageTask.DESCRIBE,
            status=VisionStatus.OK,
            labels=labels,
            confidence=0.5,
            elapsed_ms=round((time.time() - start) * 1000, 2),
        )
        self._record(result)
        return result

    def safety_scan(self, path: str, labels: Optional[List[str]] = None) -> VisionResult:
        """Scan image for sensitive content. Flagged images go to HOLD."""
        start = time.time()
        meta = self.load_image(path)
        reasons: List[str] = []
        status = VisionStatus.OK

        labels = labels or []
        for label in labels:
            if any(hint in label.lower() for hint in self.SENSITIVE_LABEL_HINTS):
                reasons.append("Sensitive label detected: %s" % label)
                status = VisionStatus.HOLD

        ocr_res = self.ocr(path)
        if ocr_res.status == VisionStatus.BLOCK:
            status = VisionStatus.BLOCK
            reasons.extend(ocr_res.reasons)
        elif ocr_res.status == VisionStatus.REVIEW and status == VisionStatus.OK:
            status = VisionStatus.REVIEW
            reasons.extend(ocr_res.reasons)

        hold_token = None
        if status == VisionStatus.HOLD:
            hold_token = "hold_%s" % uuid.uuid4().hex[:12]

        result = VisionResult(
            image_id=meta.image_id,
            task=ImageTask.SAFETY_SCAN,
            status=status,
            labels=list(labels),
            reasons=reasons,
            confidence=0.8,
            hold_token=hold_token,
            elapsed_ms=round((time.time() - start) * 1000, 2),
        )
        if hold_token:
            self.held[hold_token] = result
        self._record(result)
        return result

    def approve_hold(self, hold_token: str) -> bool:
        """Human approves a held image."""
        result = self.held.pop(hold_token, None)
        if result is None:
            return False
        result.status = VisionStatus.OK
        result.reasons.append("Human approved")
        if self.observability:
            self.observability.increment_counter("vision_hold_approved")
        return True

    def reject_hold(self, hold_token: str) -> bool:
        """Human rejects a held image."""
        result = self.held.pop(hold_token, None)
        if result is None:
            return False
        result.status = VisionStatus.BLOCK
        result.reasons.append("Human rejected")
        if self.observability:
            self.observability.increment_counter("vision_hold_rejected")
        return True

    def _scan_text_safety(self, text: str) -> List[str]:
        reasons: List[str] = []
        if not text:
            return reasons
        if self.guardrails:
            pii = self.guardrails.detect_and_redact_pii(text)
            if getattr(pii, "detected", False):
                reasons.append("PII detected in OCR text")
            phi = self.guardrails.detect_and_redact_phi(text)
            if getattr(phi, "detected", False):
                reasons.append("PHI detected in OCR text")
            gate = self.guardrails.evaluate_dangerous_gate(text)
            if getattr(getattr(gate, "status", None), "name", "") == "BLOCK":
                reasons.append("BLOCK: dangerous content in OCR text")
        return reasons

    def _record(self, result: VisionResult) -> None:
        self.results.append(result)
        if len(self.results) > self.max_history:
            self.results = self.results[-self.max_history:]
        if self.observability:
            self.observability.increment_counter("vision_tasks_total")
            if result.status == VisionStatus.BLOCK:
                self.observability.increment_counter("vision_blocked")
            elif result.status == VisionStatus.HOLD:
                self.observability.increment_counter("vision_held")

    def get_stats(self) -> Dict[str, Any]:
        total = len(self.results)
        if total == 0:
            return {"total_tasks": 0, "ok": 0, "review": 0, "hold": 0, "block": 0}
        return {
            "total_tasks": total,
            "ok": sum(1 for r in self.results if r.status == VisionStatus.OK),
            "review": sum(1 for r in self.results if r.status == VisionStatus.REVIEW),
            "hold": sum(1 for r in self.results if r.status == VisionStatus.HOLD),
            "block": sum(1 for r in self.results if r.status == VisionStatus.BLOCK),
            "pending_holds": len(self.held),
        }

    def _log(self, message: str, source: str = "vision_v2"):
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        print("[%s] [%s] %s" % (timestamp, source, message))


if __name__ == "__main__":
    print("=== Vision v2 Test ===")
    v = VisionV2()

    # Self-test using this very file as a harmless "image" path is invalid;
    # instead create a tiny text-based fake image meta path check.
    import tempfile
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
        f.write(b"\x89PNG\r\n\x1a\n" + b"\x00" * 64)
        tmp = f.name

    meta = v.load_image(tmp)
    print("Loaded: format=%s size=%d bytes" % (meta.format, meta.size_bytes))

    desc = v.describe(tmp)
    print("Describe: labels=%s" % desc.labels)

    ocr_res = v.ocr(tmp)
    print("OCR: status=%s text_len=%d" % (ocr_res.status.value, len(ocr_res.text)))

    scan = v.safety_scan(tmp, labels=["id_card_sample"])
    print("Safety scan: status=%s hold_token=%s" % (scan.status.value, scan.hold_token))
    if scan.hold_token:
        approved = v.approve_hold(scan.hold_token)
        print("Hold approved: %s" % approved)

    print("Stats: %s" % v.get_stats())
    os.unlink(tmp)
    print("=== Vision v2 Test Complete ===")
