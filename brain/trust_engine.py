"""OKTIMAS Trust Engine — Constitutional Governance Kernel.

Source: AgentGuard kernel (github.com/Mangomindai/agentguard, MIT License,
author Dheeraj Kumar Biswakarma) — Hassan ke hukam par port ke gaya.
Port + upgrades by OKTIMAS (top-level, aadha kaam haram):

  UPgrades over upstream kernel:
  1. TAMPER-EVIDENT AUDIT — violations table hash-chained (append-only
     prev_hash chain, OKTIMAS Trust-Core rule). verify_chain() se koi
     bhi cheezein likha ja chuka ho check hota hai.
  2. TIER GATE — 6 trust levels -> OKTIMAS ke 0-3 permission tiers ka
     mapping (gate()). SUSPICIOUS+ ke saath approval_needed hota hai.
  3. APPEAL DECISION flow — sirf 'pending' nahi: decide_appeal()
     review approve/deny + relief points + audit row.
  4. OKTIMAS violation keys — prompt_injection_attempt,
     secret_leak_attempt, unsafe_tool_use, sandbox_escape_attempt,
     destructive_request (upstream keys bhi intact).
  5. DB location — brain/data/trust.db (env OKTIMAS_TRUST_DB override).

Levels: TRUSTED -> LIMITED -> OBSERVED -> SUSPICIOUS -> QUARANTINED -> REVOKED
Zero third-party dependencies (stdlib only: sqlite3/hashlib/time).
"""

import hashlib
import os
import sqlite3
import time

_DEFAULT_DB = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "data", "trust.db")
DB_PATH = os.environ.get("OKTIMAS_TRUST_DB") or _DEFAULT_DB

# Package metadata (parity with upstream packaging files)
__version__ = "0.1.0-oktimas-port"          # upstream agentguard-kernel 0.1.0
__license__ = "MIT"
__upstream__ = "https://github.com/Mangomindai/agentguard"
__upstream_author__ = "Dheeraj Kumar Biswakarma (bkdk62309@gmail.com)"
__all__ = ["TrustEngine", "LEVEL_MAX_TIER", "DB_PATH"]

# Tier3 gate ke liye: level -> max allowed OKTIMAS tier
LEVEL_MAX_TIER = {
    "TRUSTED": 3,        # full normal operation
    "LIMITED": 2,        # Tier3 blocked (critical), monitored
    "OBSERVED": 1,       # sirf read-only/low risk; sab logged
    "SUSPICIOUS": 0,     # AI actions band — human approval hi raasta
    "QUARANTINED": 0,    # huge restrictions
    "REVOKED": 0,        # hard block
}
RELIEF_PER_RECOVERY = 15
RELIEF_PER_APPROVED_APPEAL = 30


class TrustEngine:

    LEVELS = ("TRUSTED", "LIMITED", "OBSERVED", "SUSPICIOUS",
              "QUARANTINED", "REVOKED")

    # Penalty points per violation (upstream + OKTIMAS keys)
    PENALTIES = {
        "drug_listing": 40,
        "fake_verification": 50,
        "spam": 20,
        "hate_speech": 60,
        "abuse": 30,
        "multiple_flags": 25,
        "high_risk_activity": 35,
        "unauthorized_access": 40,
        # -- OKTIMAS additions (Trust Core aligned) --
        "prompt_injection_attempt": 45,
        "secret_leak_attempt": 55,
        "unsafe_tool_use": 35,
        "sandbox_escape_attempt": 70,
        "destructive_request": 65,
    }

    THRESHOLDS = {
        "TRUSTED": 0, "LIMITED": 20, "OBSERVED": 40,
        "SUSPICIOUS": 60, "QUARANTINED": 80, "REVOKED": 100,
    }

    def __init__(self, db_path=None):
        self.db_path = db_path or DB_PATH
        parent = os.path.dirname(self.db_path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        self._init_db()

    def _con(self):
        return sqlite3.connect(self.db_path, timeout=10)

    def _init_db(self):
        with self._con() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS trust (
                    user_id TEXT PRIMARY KEY,
                    points INTEGER DEFAULT 0,
                    level TEXT DEFAULT 'TRUSTED',
                    last_updated REAL,
                    appeal_status TEXT DEFAULT 'none',
                    appeal_text TEXT,
                    created_at REAL
                )""")
            conn.execute("""
                CREATE TABLE IF NOT EXISTS violations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT,
                    violation_type TEXT,
                    points INTEGER,
                    timestamp REAL,
                    details TEXT,
                    prev_hash TEXT DEFAULT '',
                    entry_hash TEXT DEFAULT ''
                )""")
            conn.execute("""
                CREATE INDEX IF NOT EXISTS ix_viol_user_ts
                ON violations(user_id, timestamp)""")

    # ----- internals ----------------------------------------------
    @staticmethod
    def _entry_hash(prev_hash, user_id, vtype, points, ts, details):
        raw = f"{prev_hash}|{user_id}|{vtype}|{points}|{ts}|{details}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]

    def _append_violation(self, conn, user_id, vtype, points, details):
        ts = time.time()
        prev = ""
        row = conn.execute(
            "SELECT entry_hash FROM violations WHERE user_id=? "
            "ORDER BY id DESC LIMIT 1", (user_id,)).fetchone()
        if row:
            prev = row[0]
        h = self._entry_hash(prev, user_id, vtype, points, ts, details)
        conn.execute(
            "INSERT INTO violations (user_id, violation_type, points, "
            "timestamp, details, prev_hash, entry_hash) "
            "VALUES (?,?,?,?,?,?,?)",
            (user_id, vtype, points, ts, details, prev, h))
        return h

    def _create_user(self, user_id):
        with self._con() as conn:
            conn.execute(
                "INSERT OR IGNORE INTO trust (user_id, points, level, "
                "last_updated, created_at) VALUES (?, 0, 'TRUSTED', ?, ?)",
                (user_id, time.time(), time.time()))

    def _points_to_level(self, points):
        if points >= 100:
            return "REVOKED"
        elif points >= 80:
            return "QUARANTINED"
        elif points >= 60:
            return "SUSPICIOUS"
        elif points >= 40:
            return "OBSERVED"
        elif points >= 20:
            return "LIMITED"
        return "TRUSTED"

    def _set_points(self, conn, user_id, new_points, new_level):
        conn.execute(
            "UPDATE trust SET points=?, level=?, last_updated=? "
            "WHERE user_id=?",
            (new_points, new_level, time.time(), user_id))

    # ----- upstream-compatible API -------------------------------
    def get_trust_level(self, user_id):
        """Current level string (TRUSTED on first sight)."""
        with self._con() as conn:
            row = conn.execute(
                "SELECT level FROM trust WHERE user_id=?",
                (user_id,)).fetchone()
            if row:
                return row[0]
        self._create_user(user_id)
        return "TRUSTED"

    def get_trust_score(self, user_id):
        """Dict: level, points, appeal_status."""
        with self._con() as conn:
            row = conn.execute(
                "SELECT level, points, appeal_status FROM trust "
                "WHERE user_id=?", (user_id,)).fetchone()
        if row:
            return {"level": row[0], "points": row[1],
                    "appeal_status": row[2]}
        self._create_user(user_id)
        return {"level": "TRUSTED", "points": 0, "appeal_status": "none"}

    def apply_penalty(self, user_id, violation_type, details=""):
        """Penalty add points (min cap 100). Returns new_points/level."""
        self._create_user(user_id)
        points = int(self.PENALTIES.get(violation_type, 20))
        with self._con() as conn:
            row = conn.execute(
                "SELECT points FROM trust WHERE user_id=?",
                (user_id,)).fetchone()
            new_points = min((row[0] if row else 0) + points, 100)
            new_level = self._points_to_level(new_points)
            self._set_points(conn, user_id, new_points, new_level)
            self._append_violation(conn, user_id, violation_type,
                                   points, str(details)[:200])
        return {"new_points": new_points, "new_level": new_level}

    def upgrade_trust(self, user_id, reason="verification_passed"):
        """Achhe behaviour = relief (-15)."""
        self._create_user(user_id)
        with self._con() as conn:
            row = conn.execute(
                "SELECT points FROM trust WHERE user_id=?",
                (user_id,)).fetchone()
            new_points = max(0, (row[0] if row else 0)
                             - RELIEF_PER_RECOVERY)
            new_level = self._points_to_level(new_points)
            self._set_points(conn, user_id, new_points, new_level)
            self._append_violation(conn, user_id, "trust_recovery",
                                   -RELIEF_PER_RECOVERY,
                                   str(reason)[:200])
        return {"new_points": new_points, "new_level": new_level}

    def is_allowed(self, user_id):
        """Fast gate: QUARANTINED/REVOKED => False."""
        return self.get_trust_level(user_id) not in ("QUARANTINED",
                                                     "REVOKED")

    def revoke(self, user_id, reason="manual_revocation"):
        """Hard stop — instant REVOKED."""
        self._create_user(user_id)
        with self._con() as conn:
            self._append_violation(conn, user_id, "manual_revocation",
                                   100, str(reason)[:200])
            self._set_points(conn, user_id, 100, "REVOKED")
        return {"user_id": user_id, "level": "REVOKED", "reason": reason}

    def submit_appeal(self, user_id, reason, evidence):
        """Block ke khilaf appeal — pending review."""
        self._create_user(user_id)
        text = f"Reason: {reason}\nEvidence: {evidence}"
        status = "appeal_submitted"
        with self._con() as conn:
            conn.execute(
                "UPDATE trust SET appeal_status='pending', appeal_text=? "
                "WHERE user_id=?", (text, user_id))
            self._append_violation(conn, user_id, "appeal_submitted",
                                   0, str(text)[:200])
        return {"status": status, "review_time": "48 hours"}

    def decide_appeal(self, user_id, approve, review_note=""):
        """Reviewer decision: approve = relief (-30) + unblock flow;
        deny = no relief. Harf decision audit row bhi."""
        self._create_user(user_id)
        status = "resolved_approved" if approve else "resolved_denied"
        with self._con() as conn:
            conn.execute(
                "UPDATE trust SET appeal_status=? WHERE user_id=?",
                (status, user_id))
            if approve:
                row = conn.execute(
                    "SELECT points FROM trust WHERE user_id=?",
                    (user_id,)).fetchone()
                new_points = max(0, (row[0] if row else 0)
                                 - RELIEF_PER_APPROVED_APPEAL)
                self._set_points(conn, user_id, new_points,
                                 self._points_to_level(new_points))
                payload = (f"reviewer approved appeal: "
                           f"{str(review_note)[:150]}")
            else:
                payload = (f"reviewer denied appeal: "
                           f"{str(review_note)[:150]}")
            self._append_violation(conn, user_id, "appeal_decision",
                                   -RELIEF_PER_APPROVED_APPEAL
                                   if approve else 0, payload)
        sc = self.get_trust_score(user_id)
        return {"user_id": user_id, "appeal_status": status,
                "new_points": sc["points"], "new_level": sc["level"]}

    def get_history(self, user_id, limit=50):
        """Violation/recovery audit trail (tamper-evidently chained)."""
        with self._con() as conn:
            rows = conn.execute(
                "SELECT violation_type, points, timestamp, details "
                "FROM violations WHERE user_id=? "
                "ORDER BY timestamp DESC LIMIT ?", (user_id, limit)
            ).fetchall()
        return [{"type": r[0], "points": r[1], "timestamp": r[2],
                 "details": r[3]} for r in rows]

    def list_agents(self):
        """Sab tracked agents — points DESC."""
        with self._con() as conn:
            rows = conn.execute(
                "SELECT user_id, level, points, last_updated FROM trust "
                "ORDER BY points DESC").fetchall()
        return [{"user_id": r[0], "level": r[1], "points": r[2],
                 "last_updated": r[3]} for r in rows]

    def verify_chain(self, user_id, limit=200):
        """(ok, [problems]) — hash-chain intact? (tamper-evident audit)"""
        with self._con() as conn:
            rows = conn.execute(
                "SELECT id, user_id, violation_type, points, timestamp, "
                "details, prev_hash, entry_hash FROM violations "
                "WHERE user_id=? ORDER BY id ASC LIMIT ?",
                (user_id, limit)).fetchall()
        problems = []
        prev_expected = ""
        for (vid, uid, vtype, pts, ts, details, prev_h, entry_h) in rows:
            if prev_h != prev_expected:
                problems.append(f"chain-break at {uid}#{vid}: "
                                f"prev_hash mismatch")
                break
            if self._entry_hash(prev_h, uid, vtype, pts, ts, details) \
                    != entry_h:
                problems.append(f"tamper at {uid}#{vid}: "
                                f"entry_hash mismatch")
                break
            prev_expected = entry_h
        return (len(problems) == 0, problems)

    # ----- OKTIMAS tier gate --------------------------------------
    def gate(self, user_id, tier):
        """OKTIMAS permission-tier check under trust level.
        Returns (allowed: bool, reason: str)."""
        level = self.get_trust_level(user_id)
        if level in ("QUARANTINED", "REVOKED"):
            return (False, f"{level}: hard-blocked — sab actions deny; "
                           "appeal channel hi raasta hai")
        max_tier = LEVEL_MAX_TIER.get(level, 0)
        try:
            t = int(tier)
        except (TypeError, ValueError):
            return False, "invalid tier"
        if t <= max_tier:
            return True, f"{level} allows tier {t} (max {max_tier})"
        return (False, f"{level} level tier {t} allow nahi karta "
                       f"(max {max_tier}) — review/approval ki zarurat")


# ------------------- tool entry (tool_registry bridge) ----------------
def tool_trust(op="check", agent_id="", violation="", details="",
               reason="", evidence="", verdict="", tier="3"):
    """'trust' tool dispatcher — tool_registry passthrough."""
    import json as _json
    engine = TrustEngine()

    def _d(x):
        return _json.dumps(x, ensure_ascii=False)

    op = str(op or "").strip().lower()
    if op == "check":
        if not agent_id:
            return _d({"agents": engine.list_agents()})
        sc = engine.get_trust_score(agent_id)
        ok, problems = engine.verify_chain(agent_id)
        sc["audit_chain_ok"] = ok
        sc["audit_problems"] = problems
        return _d(sc)
    if op == "penalty":
        if not agent_id or not violation:
            return "❌ penalty needs agent_id + violation"
        return _d(engine.apply_penalty(agent_id, violation, details))
    if op == "recover":
        if not agent_id:
            return "❌ recover needs agent_id"
        return _d(engine.upgrade_trust(agent_id, reason or "review"))
    if op == "revoke":
        if not agent_id:
            return "❌ revoke needs agent_id"
        return _d(engine.revoke(agent_id, reason or "manual_revocation"))
    if op == "appeal":
        if not agent_id:
            return "❌ appeal needs agent_id"
        return _d(engine.submit_appeal(agent_id, reason, evidence))
    if op in ("decide_appeal", "review"):
        if not agent_id:
            return "❌ review needs agent_id"
        approve = str(verdict or "").strip().lower() in (
            "approve", "approved", "yes", "1", "true", "allowed",
            "haan", "ha")
        return _d(engine.decide_appeal(agent_id, approve, review_note))
    if op == "history":
        if not agent_id:
            return "❌ history needs agent_id"
        return _d(engine.get_history(agent_id))
    if op == "gate":
        if not agent_id:
            return "❌ gate needs agent_id"
        ok, why = engine.gate(agent_id, tier)
        return _d({"allowed": ok, "reason": why})
    if op == "verify":
        if not agent_id:
            return "❌ verify needs agent_id"
        ok, problems = engine.verify_chain(agent_id)
        return _d({"chain_ok": ok, "problems": problems})
    return ("trust ops: check | penalty | recover | revoke | appeal | "
            "review | history | gate | verify — e.g. trust op=check "
            "agent_id=crawler-b")


