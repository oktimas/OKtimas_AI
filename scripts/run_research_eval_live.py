"""Run the 20-question research benchmark through the real UniversalLLM.

Live network calls are intentional here. Stdout is mirrored to a log file with
secret-shaped values masked before anything is written. The resulting JSON and
HTML reports are the authoritative research-eval artifacts.
"""
from __future__ import annotations

import json
import os
import re
import sys
from contextlib import redirect_stdout
from datetime import datetime, timezone
from pathlib import Path

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE)
if BASE not in sys.path:
    sys.path.insert(0, BASE)

DOCS = Path(BASE) / "docs"
LOG = Path(os.getenv("RESEARCH_EVAL_LOG",
                     r"D:\opencode_logs\research_eval_live_run.log"))

_SECRET = re.compile(
    r"(sk-[A-Za-z0-9_\-]{8,}|ghp_[A-Za-z0-9]{8,}|AKIA[A-Z0-9]{8,}"
    r"|Bearer\s+[A-Za-z0-9._\-]{8,}"
    r"|(?:api[_-]?key|token|secret)=[A-Za-z0-9._\-]{8,})",
    re.IGNORECASE,
)


def mask(text: str) -> str:
    """Mask credential-shaped substrings before logging."""
    return _SECRET.sub(lambda m: m.group(0)[:4] + "***MASKED***", text)


class MaskingTee:
    """Write masked text to console and to the audit log simultaneously."""

    def __init__(self, stream, handle):
        self.stream = stream
        self.handle = handle

    def write(self, text):
        safe = mask(str(text))
        self.stream.write(safe)
        self.handle.write(safe)
        return len(safe)

    def flush(self):
        self.stream.flush()
        self.handle.flush()

    def isatty(self):
        return getattr(self.stream, "isatty", lambda: False)()


def _write_json(path: Path, payload: dict) -> None:
    with path.open("w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2, ensure_ascii=False)
        fh.write("\n")


def main() -> dict:
    from roadmap.live_research_eval import run
    from roadmap.research_eval import render_report

    LOG.parent.mkdir(parents=True, exist_ok=True)
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    with LOG.open("w", encoding="utf-8") as log_handle:
        tee = MaskingTee(sys.stdout, log_handle)
        with redirect_stdout(tee):
            print("[research-eval] LIVE run via UniversalLLM.ask "
                  "(network calls expected; values masked in log)")
            result = run(run_id=run_id)

    result["log"] = str(LOG)
    _write_json(DOCS / "RESEARCH_EVAL_REPORT.json", result)
    (DOCS / "RESEARCH_EVAL_REPORT.html").write_text(
        render_report(result), encoding="utf-8")

    summary = {
        "mode": result.get("mode"),
        "run_id": result.get("run_id"),
        "responded": result.get("responded"),
        "question_count": result.get("question_count"),
        "accuracy": result.get("accuracy"),
        "citation_valid_rate": result.get("citation_valid_rate"),
        "hallucination_rate": result.get("hallucination_rate"),
        "eligible": result.get("eligible"),
        "log": result.get("log"),
    }
    print("[research-eval] " + json.dumps(summary, ensure_ascii=False))
    return summary


if __name__ == "__main__":
    main()
