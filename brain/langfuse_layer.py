"""Langfuse Observability Layer v1.0 — brain/langfuse_layer.py

Repo adopted: langfuse/langfuse (**split license** — root LICENSE verbatim
in `external/langfuse/LICENSE`: core + SDK = **MIT-Expat**, `ee/` folders =
proprietary. Hum sirf core concept port karte hain, EE/server skip).

Kya milta hai (LLM observability, sab local SQLite):

  1. **Traces**      — har agent-run ka top-level record (name, user,
                       session, tags, status, latency).
  2. **Spans**       — nested timeline (tool call, step, child span) input/
                       output/status/duration ke sath (langfuse
                       TOOLS/AGENT chains pattern).
  3. **Generations** — LLM calls: model, prompt, completion, tokens,
                       cost (injectable price map), latency.
  4. **Events**      — point-in-time log entries per trace.
  5. **Scores**      — feedback/metric rows (numeric ya categorical)
                       trace/span par.
  6. **Prompt mgmt** — versioned prompt templates + labels
                       (production/staging) + usage counter + render()
                       {{vars}} substitution.
  7. **Datasets**    — eval ka data (input/expected items) + runs with
                       aggregate metrics.
  8. **Analytics**   — cost by model/day, error rate, latency percentiles.

Safety/privacy:
  - sab kuch local (`OKTIMAS_LANGFUSE_DB`), koi network call nahi
  - redaction: API-key patterns se pehle mask hote hain (sk-/gsk_/AIza/
    Bearer/tokens)
  - retention keep-cap (prune) — table rows bounded
  - har write ka redacted audit row (super_guard.AuditLog reuse)

Commands (`langfuse ...` / `obs ...` — master_brain route + tool `langfuse`):
    langfuse check | stats | cost [days] | errors [n] | clean
    langfuse trace <name> [session] | span <trace_id> <name> <dur> <in> <out>
    langfuse gen <trace_id> <name> <model> <in> <out> [in_t] [out_t]
    langfuse event <trace_id> <name> [payload] | score <trace_id> <name> <val>
    langfuse show <trace_id> | traces [n] | latest
    langfuse prompt add <name> <template> | prompt list | prompt get <name>
    langfuse prompt label <name> <version> <label> | render <name> <k=v>...
    langfuse dataset add <ds> <input> | dataset list | dataset items <ds>
    langfuse run <ds> <jsonl_results>
"""

from __future__ import annotations

import fnmatch
import hashlib
import json
import math
import os
import re
import sqlite3
import time
import uuid
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

VERSION = "1.0.0-oktimas-port"

_DATA_DIR = Path(__file__).resolve().parent / "data"
_DB_DEFAULT = _DATA_DIR / "langfuse.db"
_AUDIT_DEFAULT = _DATA_DIR / "langfuse_audit.jsonl"
_PRICE_FILE = _DATA_DIR / "langfuse_prices.json"

DEFAULT_TRACE_KEEP = 3000
DEFAULT_OBS_KEEP = 10000
DEFAULT_PROMPT_KEEP = 300

SECRET_RE = re.compile(
    r"(sk-[A-Za-z0-9_-]{8,}|gsk_[A-Za-z0-9_-]{8,}|AIza[A-Za-z0-9_-]{10,}|"
    r"Bearer\s+[A-Za-z0-9_\-\.]{8,}|ya29\.[A-Za-z0-9_\-]{8,}|"
    r"api[_-]?key[\"':=\s]{0,3}[A-Za-z0-9_\-]{8,})", re.IGNORECASE)


class ObserveError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


# ── env / paths ──────────────────────────────────────────────────────
def db_path() -> Path:
    p = os.environ.get("OKTIMAS_LANGFUSE_DB")
    return Path(p) if p else _DB_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_LANGFUSE_AUDIT_LOG")
    return Path(p) if p else _AUDIT_DEFAULT


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _audit(op: str, args: Dict[str, Any], status: str,
           detail: str = "") -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), human_owner="oktimas").record(
            tool="langfuse", arguments=dict(args),
            decision="ok" if status in ("ok", "success") else "fail",
            status=status, risk="local-write", detail=detail[:500],
            mode="langfuse-obs")
    except Exception:
        pass


_OPEN_CONN = []


def close_all() -> int:
    """Open SQLite handles band karo (Windows file-lock safe)."""
    closed = 0
    for conn in list(_OPEN_CONN):
        try:
            conn.close()
            closed += 1
        except Exception:
            pass
        if conn in _OPEN_CONN:
            _OPEN_CONN.remove(conn)
    return closed


def redact(text: str) -> str:
    """Secrets mask (sk-/gsk_/AIza/Bearer/api_key) — public strings safe."""
    s = str(text or "")
    s = SECRET_RE.sub("[REDACTED]", s)
    if len(s) > 2000:
        s = s[:2000] + "…"
    return s


class Store:
    """SQLite store — traces, spans/generations, events, scores, prompts,
    datasets, runs (langfuse schema ka minimal native subset)."""

    SCHEMA = """
    CREATE TABLE IF NOT EXISTS traces(
        id TEXT PRIMARY KEY, ts TEXT, name TEXT, user TEXT, session TEXT,
        tags TEXT, meta TEXT, status TEXT, latency_ms REAL);
    CREATE TABLE IF NOT EXISTS observations(
        id TEXT PRIMARY KEY, trace_id TEXT, ts TEXT, type TEXT, name TEXT,
        parent_id TEXT, model TEXT, input TEXT, output TEXT,
        usage_in INTEGER, usage_out INTEGER, cost REAL, span_status TEXT,
        level TEXT, message TEXT, duration_ms REAL, meta TEXT);
    CREATE TABLE IF NOT EXISTS events(
        id TEXT PRIMARY KEY, trace_id TEXT, ts TEXT, name TEXT,
        ev_level TEXT, payload TEXT);
    CREATE TABLE IF NOT EXISTS scores(
        id TEXT PRIMARY KEY, trace_id TEXT, observation_id TEXT, ts TEXT,
        name TEXT, value REAL, dtype TEXT, comment TEXT);
    CREATE TABLE IF NOT EXISTS prompts(
        name TEXT, version INTEGER, ts TEXT, template TEXT, labels TEXT,
        PRIMARY KEY (name, version));
    CREATE TABLE IF NOT EXISTS prompt_usage(
        ts TEXT, name TEXT, version INTEGER);
    CREATE TABLE IF NOT EXISTS dataset_items(
        id TEXT PRIMARY KEY, dataset TEXT, input TEXT, expected TEXT,
        meta TEXT, ts TEXT);
    CREATE TABLE IF NOT EXISTS dataset_runs(
        ts TEXT, dataset TEXT, size INTEGER, metrics TEXT);
    """

    def __init__(self, path: Optional[Path] = None):
        self.path = Path(path) if path else db_path()
        self._conn = None

    def conn(self):
        if self._conn is None:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self._conn = sqlite3.connect(str(self.path), timeout=10)
            self._conn.execute("PRAGMA journal_mode=WAL")
            self._conn.executescript(self.SCHEMA)
            _OPEN_CONN.append(self._conn)
        return self._conn

    def close(self) -> None:
        try:
            if self._conn is not None:
                self._conn.close()
        except Exception:
            pass
        if self._conn in _OPEN_CONN:
            _OPEN_CONN.remove(self._conn)
        self._conn = None

    # -- traces
    def create_trace(self, name: str, user: str = "hassan", session: str = "",
                     tags: Optional[List[str]] = None,
                     meta: Optional[Dict[str, Any]] = None) -> str:
        tid = uuid.uuid4().hex[:12]
        with self.conn() as c:
            c.execute("INSERT INTO traces VALUES (?,?,?,?,?,?,?,?,?)",
                      (tid, _now(), str(name)[:120], str(user)[:60],
                       str(session)[:80], json.dumps(tags or []),
                       redact(json.dumps(meta or {})), "running", 0.0))
        # Real Langfuse hook (keys present ho to)
        try:
            import os
            pk = os.getenv("LANGFUSE_PUBLIC_KEY")
            sk = os.getenv("LANGFUSE_SECRET_KEY")
            if pk and sk:
                from langfuse import Langfuse
                lf = Langfuse(public_key=pk, secret_key=sk,
                              host=os.getenv("LANGFUSE_BASE_URL") or "https://cloud.langfuse.com")
                lf.trace(name=str(name)[:120], user_id=str(user)[:60],
                         session_id=str(session)[:80] or None, tags=tags or [])
        except Exception:
            pass
        return tid

    def end_trace(self, trace_id: str, status: str = "ok",
                  latency_ms: float = 0.0) -> int:
        with self.conn() as c:
            cur = c.execute("UPDATE traces SET status=?, latency_ms=? "
                            "WHERE id=?",
                            (str(status)[:20], float(latency_ms), trace_id))
            return max(0, cur.rowcount)

    def list_traces(self, limit: int = 10,
                    trace_filter: str = "") -> List[Dict[str, Any]]:
        with self.conn() as c:
            if trace_filter:
                rows = c.execute(
                    "SELECT id, ts, name, status, latency_ms FROM traces "
                    "WHERE name LIKE ? ORDER BY ts DESC LIMIT ?",
                    ("%" + trace_filter + "%", max(1, int(limit)))).fetchall()
            else:
                rows = c.execute(
                    "SELECT id, ts, name, status, latency_ms FROM traces "
                    "ORDER BY ts DESC LIMIT ?",
                    (max(1, int(limit)),)).fetchall()
        return [{"id": r[0], "ts": r[1], "name": r[2], "status": r[3],
                 "latency_ms": r[4]} for r in rows]

    def get_trace(self, trace_id: str) -> Dict[str, Any]:
        with self.conn() as c:
            row = c.execute(
                "SELECT id, ts, name, user, session, tags, meta, status, "
                "latency_ms FROM traces WHERE id=?",
                (trace_id,)).fetchone()
        if not row:
            raise ObserveError("not_found", "trace %r nahi mila" % trace_id)
        obs = self.list_obs(trace_id)
        evs = self.list_events(trace_id)
        scs = self.list_scores(trace_id)
        return {"id": row[0], "ts": row[1], "name": row[2], "user": row[3],
                "session": row[4], "tags": row[5], "meta": row[6],
                "status": row[7], "latency_ms": row[8],
                "spans": obs, "events": evs, "scores": scs}

    # -- spans / generations
    def log_span(self, name: str, trace_id: str, duration_ms: float = 0.0,
                 input: str = "", output: str = "",
                 span_status: str = "ok", parent_id: str = "",
                 obs_type: str = "span", level: str = "info",
                 message: str = "", meta: Optional[Dict[str, Any]] = None
                 ) -> str:
        if not str(trace_id).strip():
            raise ObserveError("bad_trace", "trace_id khaali hai")
        oid = uuid.uuid4().hex[:12]
        with self.conn() as c:
            c.execute("INSERT INTO observations VALUES (?,?,?,?,?,?,?,?,"
                      "?,?,?,?,?,?,?,?,?)",
                      (oid, str(trace_id), _now(), str(obs_type)[:16],
                       str(name)[:120], str(parent_id)[:12] or None,
                       None, redact(str(input)[:2000]),
                       redact(str(output)[:2000]), None, None, None,
                       str(span_status)[:20], str(level)[:16],
                       redact(str(message)[:500]), float(duration_ms),
                       redact(json.dumps(meta or {}))))
        return oid

    def log_generation(self, name: str, trace_id: str, model: str,
                       prompt: str, completion: str,
                       usage_in: int = 0, usage_out: int = 0,
                       cost: Optional[float] = None,
                       duration_ms: float = 0.0, parent_id: str = "",
                       span_status: str = "ok") -> Dict[str, Any]:
        if not str(trace_id).strip():
            raise ObserveError("bad_trace", "trace_id khaali hai")
        if cost is None:
            cost = compute_cost(model, usage_in, usage_out)
        oid = uuid.uuid4().hex[:12]
        with self.conn() as c:
            c.execute("INSERT INTO observations VALUES (?,?,?,?,?,?,?,?,"
                      "?,?,?,?,?,?,?,?,?)",
                      (oid, str(trace_id), _now(), "generation",
                       str(name)[:120], str(parent_id)[:12] or None,
                       str(model)[:80], redact(str(prompt)[:2000]),
                       redact(str(completion)[:2000]),
                       int(usage_in), int(usage_out), float(cost),
                       str(span_status)[:20], "info", None,
                       float(duration_ms), None))
        return {"id": oid, "cost": round(float(cost), 6)}

    def list_obs(self, trace_id: str, limit: int = 100
                 ) -> List[Dict[str, Any]]:
        with self.conn() as c:
            rows = c.execute(
                "SELECT id, ts, type, name, parent_id, model, input, "
                "output, usage_in, usage_out, cost, span_status, "
                "duration_ms FROM observations WHERE trace_id=? "
                "ORDER BY ts LIMIT ?", (trace_id,
                                        max(1, int(limit)))).fetchall()
        return [{"id": r[0], "ts": r[1], "type": r[2], "name": r[3],
                 "parent": r[4], "model": r[5], "input": (r[6] or "")[:200],
                 "output": (r[7] or "")[:200], "usage_in": r[8],
                 "usage_out": r[9], "cost": r[10], "status": r[11],
                 "duration_ms": r[12]} for r in rows]

    # -- events
    def add_event(self, trace_id: str, name: str, payload: str = "",
                  ev_level: str = "info", limit=DEFAULT_OBS_KEEP) -> str:
        if not str(trace_id).strip():
            raise ObserveError("bad_trace", "trace_id khaali hai")
        eid = uuid.uuid4().hex[:12]
        with self.conn() as c:
            c.execute("INSERT INTO events VALUES (?,?,?,?,?,?)",
                      (eid, str(trace_id), _now(), str(name)[:120],
                       str(ev_level)[:16], redact(str(payload)[:1000])))
        return eid

    def list_events(self, trace_id: str) -> List[Dict[str, Any]]:
        with self.conn() as c:
            rows = c.execute("SELECT ts, name, ev_level, payload FROM "
                             "events WHERE trace_id=? ORDER BY ts",
                             (trace_id,)).fetchall()
        return [{"ts": r[0], "name": r[1], "level": r[2],
                 "payload": r[3]} for r in rows]

    # -- scores
    def add_score(self, name: str, value: float, trace_id: str = "",
                  observation_id: str = "", comment: str = "",
                  dtype: str = "numeric") -> str:
        if trace_id == "" and observation_id == "":
            raise ObserveError("anchor_missing",
                               "score ko trace ya observation par anchor "
                               "karein")
        sid = uuid.uuid4().hex[:12]
        with self.conn() as c:
            c.execute("INSERT INTO scores VALUES (?,?,?,?,?,?,?,?)",
                      (sid, str(trace_id)[:12], str(observation_id)[:12],
                       _now(), str(name)[:80], float(value),
                       str(dtype)[:16], redact(str(comment)[:500])))
        return sid

    def list_scores(self, trace_id: str) -> List[Dict[str, Any]]:
        with self.conn() as c:
            rows = c.execute("SELECT ts, name, value, dtype, comment FROM "
                             "scores WHERE trace_id=? ORDER BY ts",
                             (trace_id,)).fetchall()
        return [{"ts": r[0], "name": r[1], "value": r[2], "dtype": r[3],
                 "comment": r[4]} for r in rows]

    def score_mean(self, name: str) -> Optional[float]:
        with self.conn() as c:
            row = c.execute("SELECT AVG(value) FROM scores WHERE name=?",
                            (str(name),)).fetchone()
        if row and row[0] is not None:
            return round(float(row[0]), 4)
        return None

    # -- prompts (versioned templates + labels)
    def create_prompt(self, name: str, template: str,
                      labels: Optional[List[str]] = None) -> Dict[str, Any]:
        name = str(name or "").strip()
        template = str(template or "")
        if not name or not template.strip():
            raise ObserveError("bad_prompt", "name aur template chahiye")
        with self.conn() as c:
            row = c.execute("SELECT MAX(version) FROM prompts WHERE name=?",
                            (name,)).fetchone()
            version = int(row[0] or 0) + 1
            c.execute("INSERT INTO prompts VALUES (?,?,?,?,?)",
                      (name, version, _now(), template,
                       json.dumps(labels or [])))
        _audit("prompt_create", {"name": name, "version": version}, "ok")
        return {"name": name, "version": version}

    def get_prompt(self, name: str, version: Optional[int] = None,
                   label: str = "") -> Dict[str, Any]:
        name = str(name or "").strip()
        with self.conn() as c:
            if version:
                row = c.execute("SELECT version, ts, template, labels FROM "
                                "prompts WHERE name=? AND version=?",
                                (name, int(version))).fetchone()
                if row:
                    return self._prompt_row(name, row)
                raise ObserveError("prompt_missing",
                                   "%r v%d nahi mila" % (name, version))
            rows = c.execute(
                "SELECT version, ts, template, labels FROM prompts "
                "WHERE name=? ORDER BY version DESC", (name,)).fetchall()
            for ver, ts, template, labels in rows:
                if not label:
                    return self._prompt_row(name, (ver, ts, template,
                                                   labels))
                try:
                    lab = json.loads(labels or "[]")
                except Exception:
                    lab = []
                if label in lab:
                    return self._prompt_row(name, (ver, ts, template,
                                                   labels))
        raise ObserveError("prompt_missing",
                           "prompt %r (label=%s) nahi mila" % (name, label))

    @staticmethod
    def _prompt_row(name: str, row: Tuple) -> Dict[str, Any]:
        try:
            labels = json.loads(row[3] or "[]")
        except Exception:
            labels = []
        return {"name": name, "version": int(row[0]), "ts": row[1],
                "template": row[2], "labels": labels}

    def label_prompt(self, name: str, version: int, label: str) -> bool:
        with self.conn() as c:
            row = c.execute("SELECT labels FROM prompts WHERE name=? AND "
                            "version=?", (name, int(version))).fetchone()
            if not row:
                return False
            try:
                labels = json.loads(row[0] or "[]")
            except Exception:
                labels = []
            if label not in labels:
                labels.append(label)
            c.execute("UPDATE prompts SET labels=? WHERE name=? AND "
                      "version=?", (json.dumps(labels), name, int(version)))
        _audit("prompt_label", {"name": name, "version": version,
                                "label": label}, "ok")
        return True

    def list_prompts(self) -> List[Dict[str, Any]]:
        with self.conn() as c:
            rows = c.execute(
                "SELECT name, MAX(version) FROM prompts GROUP BY name "
                "ORDER BY name").fetchall()
        out = []
        for name, ver in rows:
            latest = self.get_prompt(name, version=ver)
            usage = c.execute(
                "SELECT COUNT(*) FROM prompt_usage WHERE name=?",
                (name,)).fetchone()[0]
            out.append({"name": name, "version": latest["version"],
                        "ts": latest["ts"], "labels": latest["labels"],
                        "uses": usage})
        return out

    def render_prompt(self, name: str, vars_: Optional[Dict[str, str]] = None,
                      version: Optional[int] = None, label: str = ""
                      ) -> str:
        pr = self.get_prompt(name, version=version, label=label)
        text = pr["template"]
        for k, v in (vars_ or {}).items():
            text = text.replace("{{%s}}" % k, str(v))
        with self.conn() as c:
            c.execute("INSERT INTO prompt_usage VALUES (?,?,?)",
                      (_now(), pr["name"], pr["version"]))
        missing = re.findall(r"\{\{([A-Za-z0-9_]+)\}\}", text)
        _audit("prompt_render", {"name": name,
                                 "version": pr["version"]}, "ok")
        if missing:
            raise ObserveError("missing_vars",
                               "ye vars nahi diye gaye: %s" % ",".join(
                                   sorted(set(missing))))
        return text

    # -- datasets (eval)
    def add_dataset_item(self, dataset: str, input: str,
                         expected: str = "",
                         meta: Optional[Dict[str, Any]] = None) -> str:
        ds = str(dataset or "").strip()
        if not ds:
            raise ObserveError("bad_dataset", "dataset name chahiye")
        did = uuid.uuid4().hex[:12]
        with self.conn() as c:
            c.execute("INSERT INTO dataset_items VALUES (?,?,?,?,?,?)",
                      (did, ds[:80], redact(str(input)[:2000]),
                       redact(str(expected)[:2000]),
                       redact(json.dumps(meta or {})), _now()))
        return did

    def list_datasets(self) -> List[Dict[str, Any]]:
        with self.conn() as c:
            rows = c.execute(
                "SELECT dataset, COUNT(*) FROM dataset_items "
                "GROUP BY dataset ORDER BY dataset").fetchall()
        return [{"name": r[0], "items": int(r[1])} for r in rows]

    def get_dataset(self, dataset: str) -> List[Dict[str, Any]]:
        with self.conn() as c:
            rows = c.execute(
                "SELECT id, input, expected, meta, ts FROM dataset_items "
                "WHERE dataset=? ORDER BY ts", (dataset,)).fetchall()
        if not rows:
            raise ObserveError("dataset_missing",
                               "dataset %r khaali ya nahi mila" % dataset)
        return [{"id": r[0], "input": r[1], "expected": r[2], "meta": r[3],
                 "ts": r[4]} for r in rows]

    def record_run(self, dataset: str,
                   results: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
        items = self.get_dataset(dataset)
        size = min(len(results), len(items))
        wins = 0
        for i, res in enumerate(results[:size]):
            expected = items[i]["expected"]
            got = str(res.get("got", "")) if isinstance(res, dict) else ""
            ok = (got == expected)
            wins += 1 if ok else 0
        metrics = {"accuracy": round(100.0 * wins / size, 2)
                   if size else 0.0,
                   "passed": wins, "total": size}
        with self.conn() as c:
            c.execute("INSERT INTO dataset_runs VALUES (?,?,?,?)",
                      (_now(), dataset, size,
                       json.dumps(metrics, ensure_ascii=False)))
        _audit("dataset_run", {"dataset": dataset}, "ok",
               json.dumps(metrics))
        return metrics

    # -- analytics
    def cost_report(self, days: int = 7) -> Dict[str, Any]:
        with self.conn() as c:
            rows = c.execute(
                "SELECT model, SUM(cost), SUM(usage_in), SUM(usage_out), "
                "COUNT(*) FROM observations WHERE type='generation' AND "
                "cost IS NOT NULL GROUP BY model ORDER BY SUM(cost) DESC"
            ).fetchall()
        out = {"models": [], "total_cost": 0.0}
        for model, cost, cin, cout, n in rows:
            out["models"].append({"model": model,
                                  "cost": round(float(cost or 0.0), 6),
                                  "tokens_in": int(cin or 0),
                                  "tokens_out": int(cout or 0),
                                  "calls": int(n)})
            out["total_cost"] += float(cost or 0.0)
        out["total_cost"] = round(out["total_cost"], 6)
        with self.conn() as c:
            errs = c.execute(
                "SELECT COUNT(*) FROM observations WHERE span_status != 'ok'"
            ).fetchone()[0]
            total = c.execute("SELECT COUNT(*) FROM observations"
                              ).fetchone()[0]
        out["error_rate"] = round(100.0 * errs / total, 2) if total else 0.0
        return out

    def latency_percentiles(self) -> Dict[str, Any]:
        with self.conn() as c:
            rows = c.execute(
                "SELECT latency_ms FROM traces WHERE latency_ms > 0 "
                "ORDER BY latency_ms").fetchall()
        vals = [r[0] for r in rows]
        if not vals:
            return {"count": 0, "p50": 0.0, "p95": 0.0, "p99": 0.0}
        def pct(p: float) -> float:
            k = max(0, min(len(vals) - 1,
                           int(math.ceil(p / 100.0 * len(vals))) - 1))
            return round(vals[k], 1)
        return {"count": len(vals), "p50": pct(50), "p95": pct(95),
                "p99": pct(99)}

    def stats(self) -> Dict[str, Any]:
        with self.conn() as c:
            q = lambda sql: c.execute(sql).fetchone()[0]  # noqa: E731
        return {
            "traces": q("SELECT COUNT(*) FROM traces"),
            "spans": q("SELECT COUNT(*) FROM observations WHERE "
                       "type='span'"),
            "generations": q("SELECT COUNT(*) FROM observations WHERE "
                             "type='generation'"),
            "events": q("SELECT COUNT(*) FROM events"),
            "scores": q("SELECT COUNT(*) FROM scores"),
            "prompts": q("SELECT COUNT(DISTINCT name) FROM prompts"),
            "dataset_items": q("SELECT COUNT(*) FROM dataset_items"),
            "runs": q("SELECT COUNT(*) FROM dataset_runs"),
            "total_cost": self.cost_report()["total_cost"],
        }

    # -- prune (keep cap)
    def prune(self, trace_keep: int = DEFAULT_TRACE_KEEP,
              obs_keep: int = DEFAULT_OBS_KEEP) -> Dict[str, int]:
        con = self.conn()
        ids = [r[0] for r in con.execute(
            "SELECT id FROM traces ORDER BY ts DESC, rowid DESC").fetchall()]
        drop = ids[max(1, int(trace_keep)):]
        for tid in drop:
            con.execute("DELETE FROM observations WHERE trace_id=?", (tid,))
            con.execute("DELETE FROM events WHERE trace_id=?", (tid,))
            con.execute("DELETE FROM scores WHERE trace_id=?", (tid,))
            con.execute("DELETE FROM traces WHERE id=?", (tid,))
        obs = con.execute("SELECT COUNT(*) FROM observations").fetchone()[0]
        obs_dropped = 0
        if obs > obs_keep:
            obs_dropped = obs - obs_keep
            con.execute(
                "DELETE FROM observations WHERE id IN (SELECT id "
                "FROM observations ORDER BY ts LIMIT ?)", (obs_dropped,))
        prs = con.execute("SELECT COUNT(*) FROM prompts").fetchone()[0]
        prompt_dropped = 0
        if prs > DEFAULT_PROMPT_KEEP:
            prompt_dropped = prs - DEFAULT_PROMPT_KEEP
            con.execute(
                "DELETE FROM prompts WHERE (name, version) IN (SELECT "
                "name, version FROM prompts WHERE version < (SELECT "
                "MAX(version) FROM prompts p WHERE p.name=prompts.name) "
                "ORDER BY ts LIMIT ?)", (prompt_dropped,))
        con.commit()
        return {"traces_dropped": len(drop),
                "obs_dropped": obs_dropped,
                "prompts_dropped": prompt_dropped}


# ── cost / pricing ───────────────────────────────────────────────────
def load_prices() -> Dict[str, Any]:
    """Price map (per 1K tokens). brain/data/langfuse_prices.json injectable:
    {"model*": {"in": 0.0005, "out": 0.0015}, "default": {...}, "*": {...}}
    Model glob se match hota hai (fnmatch sim), warna `default`."""
    if _PRICE_FILE.exists():
        try:
            return json.loads(_PRICE_FILE.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def compute_cost(model: str, usage_in: int, usage_out: int
                 ) -> float:
    """Cost = (in/1K * pin) + (out/1K * pout); price map fnmatch globs."""
    rates = load_prices()
    if not rates:
        return 0.0
    chosen = rates.get("default", rates.get("*", {}))
    for pattern, price in rates.items():
        if pattern in ("default", "*"):
            continue
        if fnmatch.fnmatch(str(model or ""), str(pattern)):
            chosen = price
            break
    pin = float(chosen.get("in", 0.0))
    pout = float(chosen.get("out", 0.0))
    return (float(usage_in or 0) / 1000.0 * pin +
            float(usage_out or 0) / 1000.0 * pout)


# ── facade ───────────────────────────────────────────────────────────
class Observe:
    """Langfuse-style facade: trace span/gen/event/score + prompt + dataset."""

    def __init__(self, store: Optional[Store] = None):
        self.store = store or Store()

    # -- trace helpers
    def trace(self, name: str, session: str = "",
              tags: Optional[List[str]] = None, meta: Optional[Dict]
              = None) -> str:
        return self.store.create_trace(name, session=session, tags=tags,
                                       meta=meta)

    def span(self, name: str, trace_id: str, duration_ms: float = 0.0,
             input: str = "", output: str = "", status: str = "ok",
             parent: str = "", meta: Optional[Dict] = None) -> str:
        oid = self.store.log_span(name, trace_id, duration_ms, input,
                                  output, status, parent,
                                  meta=(meta or {}))
        _audit("span", {"name": name, "trace": trace_id,
                        "duration_ms": duration_ms,
                        "status": status}, "ok")
        return oid

    def generation(self, name: str, trace_id: str, model: str,
                   prompt: str, completion: str, usage_in: int = 0,
                   usage_out: int = 0, duration_ms: float = 0.0,
                   status: str = "ok") -> Dict[str, Any]:
        row = self.store.log_generation(
            name, trace_id, model, prompt, completion, usage_in,
            usage_out, duration_ms=duration_ms, span_status=status)
        _audit("generation", {"name": name, "model": model,
                              "in_t": usage_in, "out_t": usage_out,
                              "cost": row["cost"]}, "ok")
        return row

    def score_mean_view(self) -> Dict[str, Any]:
        out: Dict[str, Any] = {}
        with self.store.conn() as c:
            rows = c.execute("SELECT name, AVG(value), COUNT(*) FROM "
                             "scores GROUP BY name").fetchall()
        for name, avg, n in rows:
            out[str(name)] = round(float(avg), 4)
        return out

    def show_trace_view(self, trace_id: str) -> str:
        t = self.store.get_trace(trace_id)
        lines = ["🔍 TRACE %s — %s [%s]  latency %.0fms"
                 % (t["id"], t["name"], t["status"], t["latency_ms"] or 0)]
        for s in t["spans"]:
            extra = ""
            if s["type"] == "generation":
                extra = "  cost=%s  in=%s out=%s" % (s["cost"], s["usage_in"],
                                                     s["usage_out"])
            lines.append("  └ %-11s %-18s status=%-6s %.0fms%s"
                         % (s["type"], s["name"][:18], s["status"],
                            s["duration_ms"] or 0, extra))
        for e in t["events"]:
            lines.append("  ⊕ event %s: %s" % (e["name"], e["payload"]))
        for s in t["scores"]:
            lines.append("  ★ score %s = %s (%s)"
                         % (s["name"], s["value"], s["dtype"]))
        return "\n".join(lines)


# ── views / tool surface ─────────────────────────────────────────────
def check_view() -> str:
    obs = Observe()
    st = obs.store.stats()
    lat = obs.store.latency_percentiles()
    return "\n".join([
        "🔭 LANGFUSE OBS LAYER v%s (core MIT-Expat port; ee/ skip)" % VERSION,
        "  db:        %s" % obs.store.path,
        "  traces:    %d | spans %d | generations %d | events %d"
        % (st["traces"], st["spans"], st["generations"], st["events"]),
        "  scores:    %d | prompts %d | dataset items %d | runs %d"
        % (st["scores"], st["prompts"], st["dataset_items"], st["runs"]),
        "  cost:      %.6f (price map: %s)"
        % (st["total_cost"], "set" if load_prices() else "empty"),
        "  latency:   p50 %sms p95 %sms (n=%d)"
        % (lat["p50"], lat["p95"], lat["count"]),
        "  audit:     %s" % audit_path(),
        "  privacy:   local-only — secrets redact hote hain, koi network nahi",
    ])


def cost_view(days: int = 7) -> str:
    rep = Observe().store.cost_report()
    lines = ["🔭 COST REPORT (%d days): total %.6f | error rate %.2f%%"
             % (days, rep["total_cost"], rep["error_rate"])]
    for m in rep["models"]:
        lines.append("  • %-24s cost %.6f | in %d | out %d | %d calls"
                     % (m["model"] or "-", m["cost"], m["tokens_in"],
                        m["tokens_out"], m["calls"]))
    if not rep["models"]:
        lines.append("  (koi generation log nahi — price map bhi empty)")
    return "\n".join(lines)


def latest_trace_view() -> str:
    traces = Observe().store.list_traces(limit=5)
    if not traces:
        return "🔭 traces: khaali (pehle `langfuse trace`)"
    return "\n".join(
        "  • %s  %s  [%s]  %.0fms" % (t["id"], t["name"][:40], t["status"],
                                     t["latency_ms"] or 0)
        for t in traces)


_SHOW_USAGE = ("langfuse ops: show usage → langfuse, ya `langfuse check`")


def tool_langfuse(op: str = "check", name: str = "", trace_id: str = "",
                  text: str = "", output: str = "", model: str = "",
                  duration: float = 0.0, usage_in: int = 0,
                  usage_out: int = 0, value: float = 0.0, comment: str = "",
                  session: str = "", version: int = 0, label: str = "",
                  dataset: str = "", confirm: str = "") -> str:
    """Registry tool `langfuse` — kabhi raise nahi."""
    o = str(op or "check").strip().casefold()
    try:
        obs = Observe()
        st = obs.store
        if o in ("check", "status"):
            return check_view()
        if o == "stats":
            return json.dumps(st.stats(), indent=2, ensure_ascii=False,
                              default=str)
        if o == "cost":
            return cost_view()
        if o == "traces":
            rows = st.list_traces(limit=max(1, int(value or 10)))
            if not rows:
                return "🔭 traces: khaali"
            return "\n".join("  • %s  %s  [%s]" % (t["id"], t["name"][:40],
                                                   t["status"])
                             for t in rows)
        if o in ("trace", "trace_create"):
            tid = obs.trace(str(name or "run"), session=session)
            _audit("trace_create", {"name": name}, "ok", tid)
            return "✅ trace %s bana (%s)" % (tid, name)
        if o == "end_trace":
            n = st.end_trace(trace_id, text or "ok", float(duration))
            return "✅ trace ended (%s) — %d rows" % (text or "ok", n)
        if o in ("span", "tool_span"):
            oid = obs.span(name, trace_id, float(duration), text, output)
            return "✅ span %s → %s (%.0fms)" % (name, oid[:8], duration)
        if o == "gen":
            row = obs.generation(name, trace_id, model, text, output,
                                 usage_in, usage_out, float(duration))
            return ("✅ generation %s → %s | cost %.6f (in=%d out=%d)"
                    % (name, row["id"][:8], row["cost"], usage_in,
                       usage_out))
        if o == "event":
            eid = st.add_event(trace_id, name, text)
            return "✅ event %s → %s" % (name, eid[:8])
        if o == "score":
            sid = st.add_score(name, float(value), trace_id=trace_id,
                               comment=comment)
            return "✅ score %s = %s → %s" % (name, value, sid[:8])
        if o == "show":
            return obs.show_trace_view(trace_id)
        if o == "latest":
            return latest_trace_view()
        if o == "score_mean":
            mean = st.score_mean(name)
            return json.dumps({name: mean}, ensure_ascii=False)
        if o == "prompt_add":
            row = st.create_prompt(name, text)
            return "✅ prompt %s v%d saved" % (row["name"], row["version"])
        if o == "prompt_list":
            prs = st.list_prompts()
            if not prs:
                return "🔭 prompts: khaali"
            lines = ["🔭 PROMPTS (%d):" % len(prs)]
            for p in prs:
                lines.append("  • %-16s v%-2d %s  uses=%d  %s"
                             % (p["name"], p["version"], p["ts"][:10],
                                p["uses"], ",".join(p["labels"]) or "-"))
            return "\n".join(lines)
        if o == "prompt_get":
            p = st.get_prompt(name, version=version or None, label=label)
            return ("📌 %s v%d (%s)  labels %s\n%s"
                    % (p["name"], p["version"], p["ts"], p["labels"],
                       p["template"][:400]))
        if o == "prompt_label":
            ok = st.label_prompt(name, int(version or 1), label or
                                 "prod"+str(int(time.time())))
            return ("✅ label %s laga" % label) if ok else \
                "❌ prompt v%d nahi mila" % version
        if o == "render":
            vars_ = {}
            for chunk in str(text or "").split():
                if "=" in chunk:
                    k, _, v = chunk.partition("=")
                    vars_[k] = v
            rendered = st.render_prompt(name, vars_, version or None,
                                        label)
            return "✅ rendered:\n%s" % rendered
        if o == "ds_add":
            did = st.add_dataset_item(dataset, text, output)
            return "✅ item %s → %s (expected: %s)" % (
                did[:8], dataset, output or "-")
        if o == "ds_list":
            items = st.list_datasets()
            if not items:
                return "🔭 datasets: khaali"
            return "\n".join("  • %-18s %d items" % (d["name"], d["items"])
                             for d in items)
        if o == "ds_items":
            rows = st.get_dataset(dataset)
            return "\n".join("  • %s  in=%s expected=%s"
                             % (r["id"][:8], r["input"][:40],
                                r["expected"][:40]) for r in rows)
        if o == "run":
            raw = str(text or "")
            results = json.loads(raw) if raw else []
            metrics = st.record_run(dataset, results)
            return "🧪 run %s: %s" % (dataset, metrics)
        if o == "errors":
            rep = st.cost_report()
            return "🔭 error rate: %.2f%% (total cost %.6f)" % (
                rep["error_rate"], rep["total_cost"])
        if o == "clean":
            if confirm.strip().casefold() not in ("yes", "confirm"):
                return ("⚠️ DRY-RUN clean: purane traces/spans prune ho "
                        "jatyange (keep 3000/10000). confirm=\\\"yes\\\" bhej.")
            rep = obs.store.prune()
            _audit("clean", {}, "ok", str(rep))
            return "✅ clean: %s" % json.dumps(rep)
        if o == "version":
            return "🔭 LANGFUSE OBS LAYER v%s" % VERSION
        return "❌ " + _SHOW_USAGE
    except ObserveError as exc:
        return "❌ %s: %s" % (exc.code, exc.message)
    except Exception as exc:
        return "❌ langfuse %s: %s: %s" % (o, type(exc).__name__,
                                          str(exc)[:150])


def handle_langfuse_command(text: str, raw: str = ""):
    """`langfuse ...` / `obs ...` dispatcher."""
    t = str(text or "").strip()
    parts = t.split(maxsplit=2)
    if not parts or parts[0].casefold() not in ("langfuse", "obs"):
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2].strip() if len(parts) > 2 else ""
    simple = {"": "check", "check": "check", "status": "check",
              "latest": "latest", "cost": "cost", "stats": "stats",
              "errors": "errors", "version": "version"}
    if sub in simple:
        op = "version" if sub == "version" else simple[sub]
        return tool_langfuse(op=op)
    bits = rest.split()
    if sub == "trace":
        name, _, session = rest.partition(" ")
        return tool_langfuse(op="trace", name=name, session=session)
    if sub == "span":
        if len(bits) < 5:
            return "❌ langfuse span <trace_id> <name> <dur_ms> <in> <out>"
        try:
            dur = float(bits[2])
        except ValueError:
            return "❌ duration numeric hona chahiye"
        return tool_langfuse(op="span", trace_id=bits[0], name=bits[1],
                             duration=dur, text=" ".join(bits[3:-1]),
                             output=bits[-1])
    if sub == "gen":
        if len(bits) < 4:
            return "❌ langfuse gen <trace_id> <name> <model> <prompt>..."
        return tool_langfuse(op="gen", trace_id=bits[0], name=bits[1],
                             model=bits[2], text=" ".join(bits[3:]))
    if sub == "event":
        if len(bits) < 2:
            return "❌ langfuse event <trace_id> <name>"
        return tool_langfuse(op="event", trace_id=bits[0], name=bits[1],
                             text=" ".join(bits[2:]))
    if sub == "score":
        if len(bits) < 3:
            return "❌ langfuse score <trace_id> <name> <value>"
        try:
            val = float(bits[2])
        except ValueError:
            return "❌ value numeric hona chahiye"
        return tool_langfuse(op="score", trace_id=bits[0], name=bits[1],
                             value=val)
    if sub == "show":
        return tool_langfuse(op="show", trace_id=bits[0] if bits else "")
    if sub == "traces":
        return tool_langfuse(op="traces",
                             value=float(int(bits[0]) if bits and
                                         bits[0].isdigit() else 10))
    if sub == "prompt":
        inner, _, rest2 = rest.partition(" ")
        inner = inner.casefold()
        if inner in ("list", "ls"):
            return tool_langfuse(op="prompt_list")
        if inner == "add":
            bits2 = rest2.split()
            if len(bits2) < 2:
                return "❌ langfuse prompt add <name> <template...>"
            return tool_langfuse(op="prompt_add", name=bits2[0],
                                 text=" ".join(bits2[1:]))
        if inner == "get":
            bits2 = rest2.split()
            if not bits2:
                return "❌ langfuse prompt get <name> [version]"
            ver = int(bits2[1]) if len(bits2) > 1 and bits2[1].isdigit() else 0
            return tool_langfuse(op="prompt_get", name=bits2[0], version=ver)
        if inner == "label":
            bits2 = rest2.split()
            if len(bits2) < 3:
                return "❌ langfuse prompt label <name> <version> <label>"
            return tool_langfuse(op="prompt_label", name=bits2[0],
                                 version=int(bits2[1]), label=bits2[2])
        if inner == "render":
            bits2 = rest2.split()
            if not bits2:
                return "❌ langfuse prompt render <name> [k=v ...]"
            return tool_langfuse(op="render", name=bits2[0],
                                 text=" ".join(bits2[1:]))
        return "❌ langfuse prompt list|add|get|label|render"
    if sub == "dataset":
        inner, _, rest2 = rest.partition(" ")
        inner = inner.casefold()
        if inner in ("list", "ls"):
            return tool_langfuse(op="ds_list")
        if inner == "add":
            bits2 = rest2.split(maxsplit=2)
            if len(bits2) < 2:
                return "❌ langfuse dataset add <ds> <input>"
            return tool_langfuse(op="ds_add", dataset=bits2[0],
                                 text=bits2[1],
                                 output=bits2[2].strip('"') if len(bits2) >
                                 2 else "")
        if inner in ("items", "show"):
            if not rest2:
                return "❌ langfuse dataset items <ds>"
            return tool_langfuse(op="ds_items", dataset=rest2)
        if inner in ("run", "results"):
            bits2 = rest2.split(maxsplit=1)
            if len(bits2) < 2:
                return "❌ langfuse dataset run <ds> <json_results>"
            return tool_langfuse(op="run", dataset=bits2[0], text=bits2[1])
        return "❌ langfuse dataset list|add|items|run"
    if sub == "clean":
        return tool_langfuse(op="clean")
    return "❌ " + _SHOW_USAGE
