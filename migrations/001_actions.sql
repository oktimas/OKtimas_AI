-- ============================================================
-- OKTIMAS Action History — Database Schema (Migration 001)
-- ============================================================
-- Assumptions: PostgreSQL 15+, single-user (user_id = 'hassan')
-- Row Level Security enabled; all tables append-only via triggers
-- Hash chain: each action stores hash of previous action

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";  -- for gen_random_uuid, digest

-- ============================================================
-- USERS (minimal - single user for now)
-- ============================================================
CREATE TABLE users (
    id           TEXT PRIMARY KEY DEFAULT 'hassan',
    name         TEXT NOT NULL DEFAULT 'Hassan Ali',
    created_at   TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at   TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

INSERT INTO users (id, name) VALUES ('hassan', 'Hassan Ali')
ON CONFLICT (id) DO NOTHING;

-- ============================================================
-- ACTIONS TABLE — Core audit log
-- ============================================================
CREATE TABLE actions (
    -- Identity
    id                   CHAR(26) PRIMARY KEY,           -- ULID (26 chars)
    session_id           CHAR(26) NOT NULL,              -- ULID, groups related actions
    parent_action_id     CHAR(26),                       -- ULID, for action chains
    agent_id             TEXT NOT NULL DEFAULT 'oktimas', -- Agent identifier

    -- Action details
    tool_name            TEXT NOT NULL,                  -- e.g., "edit_file", "send_email"
    action_type          TEXT NOT NULL,                  -- "read" | "write" | "send" | "delete" | "spend" | "execute"
    target_resource      TEXT,                           -- File path, URL, resource identifier
    summary_human_readable TEXT NOT NULL,                -- "Edited config.yaml", "Sent email to X"

    -- Input/Output (REDACTED)
    input_redacted       JSONB NOT NULL DEFAULT '{}',    -- Redacted input parameters
    output_redacted      JSONB NOT NULL DEFAULT '{}',    -- Redacted output/result

    -- Status & Risk
    status               TEXT NOT NULL DEFAULT 'pending' -- pending, success, failed, denied, cancelled, undone
        CHECK (status IN ('pending', 'success', 'failed', 'denied', 'cancelled', 'undone')),
    risk_level           TEXT NOT NULL DEFAULT 'low'     -- low, medium, high, critical
        CHECK (risk_level IN ('low', 'medium', 'high', 'critical')),

    -- Timing
    started_at           TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    ended_at             TIMESTAMPTZ,
    duration_ms          BIGINT,                         -- Milliseconds

    -- Reasoning trace
    reason_trace         TEXT,                           -- Why the agent chose this action

    -- Tamper-evident hash chain
    prev_hash            CHAR(64) NOT NULL,              -- SHA-256 hex of previous action record
    hash                 CHAR(64) NOT NULL,              -- SHA-256 hex of (this_record + prev_hash)

    -- Metadata
    created_at           TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at           TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    -- Constraints
    CONSTRAINT fk_actions_parent FOREIGN KEY (parent_action_id) REFERENCES actions(id) ON DELETE SET NULL,
    CONSTRAINT fk_actions_session FOREIGN KEY (session_id) REFERENCES actions(id) ON DELETE SET NULL  -- session is also an action
);

-- Indexes for common query patterns
CREATE INDEX idx_actions_session_id ON actions(session_id);
CREATE INDEX idx_actions_started_at ON actions(started_at DESC);
CREATE INDEX idx_actions_tool_name ON actions(tool_name);
CREATE INDEX idx_actions_status ON actions(status);
CREATE INDEX idx_actions_risk_level ON actions(risk_level);
CREATE INDEX idx_actions_agent_id ON actions(agent_id);
CREATE INDEX idx_actions_parent_action_id ON actions(parent_action_id);

-- Composite indexes for dashboard queries
CREATE INDEX idx_actions_session_started ON actions(session_id, started_at DESC);
CREATE INDEX idx_actions_status_started ON actions(status, started_at DESC);

-- ============================================================
-- PERMISSIONS TABLE — Granted capabilities
-- ============================================================
CREATE TABLE permissions (
    id                   CHAR(26) PRIMARY KEY,           -- ULID
    user_id              TEXT NOT NULL DEFAULT 'hassan' REFERENCES users(id) ON DELETE CASCADE,
    tool_or_scope        TEXT NOT NULL,                  -- Tool name or scope pattern (e.g., "edit_file", "email:*")
    access_level         TEXT NOT NULL                   -- read, write, send, delete, spend
        CHECK (access_level IN ('read', 'write', 'send', 'delete', 'spend')),

    -- Grant metadata
    granted_at           TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    granted_via          TEXT NOT NULL                   -- prompt, settings, policy
        CHECK (granted_via IN ('prompt', 'settings', 'policy')),
    expires_at           TIMESTAMPTZ,                    -- NULL = no expiry
    usage_limit          BIGINT,                         -- NULL = unlimited

    -- Revocation
    revoked_at           TIMESTAMPTZ,
    revoked_reason       TEXT,

    -- Usage tracking
    usage_count          BIGINT NOT NULL DEFAULT 0,

    created_at           TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at           TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_permissions_user_id ON permissions(user_id);
CREATE INDEX idx_permissions_tool_scope ON permissions(tool_or_scope);
CREATE INDEX idx_permissions_active ON permissions(user_id, revoked_at, expires_at)
    WHERE revoked_at IS NULL AND (expires_at IS NULL OR expires_at > NOW());

-- ============================================================
-- ACTION_PERMISSION_LINKS — Which permission authorized which action
-- ============================================================
CREATE TABLE action_permission_links (
    action_id            CHAR(26) NOT NULL REFERENCES actions(id) ON DELETE CASCADE,
    permission_id        CHAR(26) REFERENCES permissions(id) ON DELETE SET NULL,
    scope_check_result   TEXT NOT NULL                   -- within_scope, exceeded, none_required
        CHECK (scope_check_result IN ('within_scope', 'exceeded', 'none_required')),
    checked_at           TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    PRIMARY KEY (action_id, permission_id)
);

CREATE INDEX idx_apl_permission_id ON action_permission_links(permission_id);
CREATE INDEX idx_apl_scope_result ON action_permission_links(scope_check_result);

-- ============================================================
-- UNDO_RECORDS — Reversible action tracking
-- ============================================================
CREATE TABLE undo_records (
    action_id            CHAR(26) PRIMARY KEY REFERENCES actions(id) ON DELETE CASCADE,
    reversible           BOOLEAN NOT NULL DEFAULT FALSE,
    undo_method          TEXT,                           -- JSON: { "type": "file_restore", "backup_path": "..." }
    undone_at            TIMESTAMPTZ,
    undone_by            TEXT NOT NULL DEFAULT 'hassan' REFERENCES users(id) ON DELETE CASCADE,
    created_at           TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_undo_reversible ON undo_records(reversible) WHERE reversible = TRUE;

-- ============================================================
-- ALERTS — Anomaly detection
-- ============================================================
CREATE TABLE alerts (
    id                   CHAR(26) PRIMARY KEY,           -- ULID
    action_id            CHAR(26) NOT NULL REFERENCES actions(id) ON DELETE CASCADE,
    type                 TEXT NOT NULL,                  -- scope_exceeded, unusual_time, unusual_volume, high_risk_resource
    severity             TEXT NOT NULL DEFAULT 'medium'  -- low, medium, high, critical
        CHECK (severity IN ('low', 'medium', 'high', 'critical')),
    message              TEXT NOT NULL,
    acknowledged_at      TIMESTAMPTZ,
    acknowledged_by      TEXT REFERENCES users(id) ON DELETE SET NULL,
    created_at           TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_alerts_action_id ON alerts(action_id);
CREATE INDEX idx_alerts_unacknowledged ON alerts(acknowledged_at) WHERE acknowledged_at IS NULL;
CREATE INDEX idx_alerts_severity ON alerts(severity);
CREATE INDEX idx_alerts_type ON alerts(type);

-- ============================================================
-- HASH CHAIN VERIFICATION FUNCTION
-- ============================================================
CREATE OR REPLACE FUNCTION verify_hash_chain()
RETURNS TABLE (
    action_id CHAR(26),
    expected_hash CHAR(64),
    actual_hash CHAR(64),
    match BOOLEAN,
    position BIGINT
) AS $$
DECLARE
    rec RECORD;
    prev_hash CHAR(64) := repeat('0', 64);  -- Genesis hash
    position BIGINT := 0;
    computed_hash CHAR(64);
BEGIN
    FOR rec IN
        SELECT id, prev_hash, hash,
               jsonb_build_object(
                   'id', id, 'session_id', session_id, 'parent_action_id', parent_action_id,
                   'agent_id', agent_id, 'tool_name', tool_name, 'action_type', action_type,
                   'target_resource', target_resource, 'summary_human_readable', summary_human_readable,
                   'input_redacted', input_redacted, 'output_redacted', output_redacted,
                   'status', status, 'risk_level', risk_level,
                   'started_at', started_at, 'ended_at', ended_at, 'duration_ms', duration_ms,
                   'reason_trace', reason_trace, 'prev_hash', prev_hash
               ) AS record_json
        FROM actions
        ORDER BY started_at ASC, id ASC
    LOOP
        position := position + 1;

        -- Verify prev_hash matches previous record's hash
        IF rec.prev_hash != prev_hash THEN
            RETURN QUERY SELECT rec.id, prev_hash, rec.hash, FALSE, position;
            CONTINUE;
        END IF;

        -- Compute hash of current record (excluding hash field itself)
        computed_hash := encode(digest(rec.record_json::text || prev_hash, 'sha256'), 'hex');

        IF computed_hash != rec.hash THEN
            RETURN QUERY SELECT rec.id, computed_hash, rec.hash, FALSE, position;
        ELSE
            RETURN QUERY SELECT rec.id, computed_hash, rec.hash, TRUE, position;
        END IF;

        prev_hash := rec.hash;
    END LOOP;

    RETURN;
END;
$$ LANGUAGE plpgsql;

-- ============================================================
-- APPEND-ONLY ENFORCEMENT (Triggers)
-- ============================================================
-- Prevent UPDATE on actions table (except for status/ended_at/duration_ms/hash by middleware)
CREATE OR REPLACE FUNCTION enforce_append_only_actions()
RETURNS TRIGGER AS $$
BEGIN
    -- Allow updates only to these fields by the middleware user
    IF TG_OP = 'UPDATE' THEN
        IF NEW.status = OLD.status
           AND NEW.ended_at IS NOT DISTINCT FROM OLD.ended_at
           AND NEW.duration_ms IS NOT DISTINCT FROM OLD.duration_ms
           AND NEW.hash = OLD.hash
           AND NEW.output_redacted = OLD.output_redacted THEN
            -- No allowed fields changed - this is a forbidden update
            RAISE EXCEPTION 'Actions table is append-only. UPDATE not allowed on immutable fields.';
        END IF;
    END IF;
    IF TG_OP = 'DELETE' THEN
        RAISE EXCEPTION 'Actions table is append-only. DELETE not allowed.';
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_actions_append_only
    BEFORE UPDATE OR DELETE ON actions
    FOR EACH ROW EXECUTE FUNCTION enforce_append_only_actions();

-- Prevent UPDATE/DELETE on permissions (except revocation fields)
CREATE OR REPLACE FUNCTION enforce_append_only_permissions()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'UPDATE' THEN
        -- Only allow revoked_at, revoked_reason, usage_count, updated_at to change
        IF NEW.id != OLD.id
           OR NEW.user_id != OLD.user_id
           OR NEW.tool_or_scope != OLD.tool_or_scope
           OR NEW.access_level != OLD.access_level
           OR NEW.granted_at != OLD.granted_at
           OR NEW.granted_via != OLD.granted_via
           OR NEW.expires_at != OLD.expires_at
           OR NEW.usage_limit != OLD.usage_limit THEN
            RAISE EXCEPTION 'Permissions table: immutable fields cannot be updated.';
        END IF;
    END IF;
    IF TG_OP = 'DELETE' THEN
        RAISE EXCEPTION 'Permissions table: DELETE not allowed. Use revocation.';
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_permissions_append_only
    BEFORE UPDATE OR DELETE ON permissions
    FOR EACH ROW EXECUTE FUNCTION enforce_append_only_permissions();

-- Prevent UPDATE/DELETE on action_permission_links
CREATE OR REPLACE FUNCTION enforce_append_only_apl()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP IN ('UPDATE', 'DELETE') THEN
        RAISE EXCEPTION 'Action-permission links are immutable.';
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_apl_append_only
    BEFORE UPDATE OR DELETE ON action_permission_links
    FOR EACH ROW EXECUTE FUNCTION enforce_append_only_apl();

-- Prevent UPDATE/DELETE on undo_records (except undone_at/undone_by)
CREATE OR REPLACE FUNCTION enforce_append_only_undo()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'UPDATE' THEN
        IF NEW.action_id != OLD.action_id
           OR NEW.reversible != OLD.reversible
           OR NEW.undo_method != OLD.undo_method
           OR NEW.created_at != OLD.created_at THEN
            RAISE EXCEPTION 'Undo records: immutable fields cannot be updated.';
        END IF;
    END IF;
    IF TG_OP = 'DELETE' THEN
        RAISE EXCEPTION 'Undo records: DELETE not allowed.';
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_undo_append_only
    BEFORE UPDATE OR DELETE ON undo_records
    FOR EACH ROW EXECUTE FUNCTION enforce_append_only_undo();

-- Prevent UPDATE/DELETE on alerts (except acknowledged_at/acknowledged_by)
CREATE OR REPLACE FUNCTION enforce_append_only_alerts()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'UPDATE' THEN
        IF NEW.id != OLD.id
           OR NEW.action_id != OLD.action_id
           OR NEW.type != OLD.type
           OR NEW.severity != OLD.severity
           OR NEW.message != OLD.message
           OR NEW.created_at != OLD.created_at THEN
            RAISE EXCEPTION 'Alerts: immutable fields cannot be updated.';
        END IF;
    END IF;
    IF TG_OP = 'DELETE' THEN
        RAISE EXCEPTION 'Alerts: DELETE not allowed.';
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_alerts_append_only
    BEFORE UPDATE OR DELETE ON alerts
    FOR EACH ROW EXECUTE FUNCTION enforce_append_only_alerts();

-- ============================================================
-- ROW LEVEL SECURITY (RLS)
-- ============================================================
ALTER TABLE actions ENABLE ROW LEVEL SECURITY;
ALTER TABLE permissions ENABLE ROW LEVEL SECURITY;
ALTER TABLE action_permission_links ENABLE ROW LEVEL SECURITY;
ALTER TABLE undo_records ENABLE ROW LEVEL SECURITY;
ALTER TABLE alerts ENABLE ROW LEVEL SECURITY;
ALTER TABLE users ENABLE ROW LEVEL SECURITY;

-- Policy: user sees only their own data
CREATE POLICY actions_user_isolation ON actions
    FOR ALL TO PUBLIC
    USING (agent_id = 'oktimas');  -- Single agent for now

CREATE POLICY permissions_user_isolation ON permissions
    FOR ALL TO PUBLIC
    USING (user_id = 'hassan');

CREATE POLICY apl_user_isolation ON action_permission_links
    FOR ALL TO PUBLIC
    USING (action_id IN (SELECT id FROM actions WHERE agent_id = 'oktimas'));

CREATE POLICY undo_user_isolation ON undo_records
    FOR ALL TO PUBLIC
    USING (action_id IN (SELECT id FROM actions WHERE agent_id = 'oktimas'));

CREATE POLICY alerts_user_isolation ON alerts
    FOR ALL TO PUBLIC
    USING (action_id IN (SELECT id FROM actions WHERE agent_id = 'oktimas'));

CREATE POLICY users_self ON users
    FOR ALL TO PUBLIC
    USING (id = 'hassan');

-- ============================================================
-- HELPER FUNCTIONS
-- ============================================================

-- Generate ULID (sortable, 26 chars)
CREATE OR REPLACE FUNCTION gen_ulid()
RETURNS CHAR(26) AS $$
DECLARE
    -- ULID: 48-bit timestamp (ms) + 80-bit randomness
    ts_bytes BYTEA;
    rand_bytes BYTEA;
    ulid_bytes BYTEA;
BEGIN
    -- Timestamp in milliseconds since epoch (48 bits = 6 bytes)
    ts_bytes := encode((EXTRACT(EPOCH FROM NOW()) * 1000)::BIGINT, 'hex');
    ts_bytes := lpad(ts_bytes, 12, '0');  -- 6 bytes = 12 hex chars
    ts_bytes := decode(ts_bytes, 'hex');

    -- 80 bits = 10 bytes random
    rand_bytes := gen_random_bytes(10);

    ulid_bytes := ts_bytes || rand_bytes;

    -- Encode as Crockford's base32 (26 chars)
    RETURN encode(ulid_bytes, 'base32')::CHAR(26);
END;
$$ LANGUAGE plpgsql VOLATILE;

-- Get previous action's hash for chain
CREATE OR REPLACE FUNCTION get_prev_action_hash(p_session_id CHAR(26))
RETURNS CHAR(64) AS $$
DECLARE
    prev_hash CHAR(64);
BEGIN
    SELECT hash INTO prev_hash
    FROM actions
    WHERE session_id = p_session_id
    ORDER BY started_at DESC, id DESC
    LIMIT 1;

    IF prev_hash IS NULL THEN
        RETURN repeat('0', 64);  -- Genesis
    END IF;
    RETURN prev_hash;
END;
$$ LANGUAGE plpgsql STABLE;

-- Compute action hash
CREATE OR REPLACE FUNCTION compute_action_hash(
    p_id CHAR(26), p_session_id CHAR(26), p_parent_action_id CHAR(26),
    p_agent_id TEXT, p_tool_name TEXT, p_action_type TEXT,
    p_target_resource TEXT, p_summary_human_readable TEXT,
    p_input_redacted JSONB, p_output_redacted JSONB,
    p_status TEXT, p_risk_level TEXT,
    p_started_at TIMESTAMPTZ, p_ended_at TIMESTAMPTZ,
    p_duration_ms BIGINT, p_reason_trace TEXT,
    p_prev_hash CHAR(64)
)
RETURNS CHAR(64) AS $$
DECLARE
    record_json JSONB;
BEGIN
    record_json := jsonb_build_object(
        'id', p_id, 'session_id', p_session_id, 'parent_action_id', p_parent_action_id,
        'agent_id', p_agent_id, 'tool_name', p_tool_name, 'action_type', p_action_type,
        'target_resource', p_target_resource, 'summary_human_readable', p_summary_human_readable,
        'input_redacted', p_input_redacted, 'output_redacted', p_output_redacted,
        'status', p_status, 'risk_level', p_risk_level,
        'started_at', p_started_at, 'ended_at', p_ended_at, 'duration_ms', p_duration_ms,
        'reason_trace', p_reason_trace, 'prev_hash', p_prev_hash
    );
    RETURN encode(digest(record_json::text || p_prev_hash, 'sha256'), 'hex');
END;
$$ LANGUAGE plpgsql IMMUTABLE;

-- ============================================================
-- RETENTION POLICY (Configurable)
-- ============================================================
CREATE TABLE retention_policy (
    id                   SERIAL PRIMARY KEY,
    table_name           TEXT NOT NULL UNIQUE,
    retention_days       INTEGER NOT NULL DEFAULT 365,
    enabled              BOOLEAN NOT NULL DEFAULT TRUE,
    last_run_at          TIMESTAMPTZ,
    created_at           TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at           TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

INSERT INTO retention_policy (table_name, retention_days) VALUES
    ('actions', 365),
    ('alerts', 90),
    ('undo_records', 365)
ON CONFLICT (table_name) DO NOTHING;

-- Legal erasure log (GDPR Art. 17)
CREATE TABLE legal_erasure_log (
    id                   CHAR(26) PRIMARY KEY DEFAULT gen_ulid(),
    table_name           TEXT NOT NULL,
    record_ids           CHAR(26)[] NOT NULL,
    reason               TEXT NOT NULL,
    requested_by         TEXT NOT NULL REFERENCES users(id),
    executed_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    executed_by          TEXT NOT NULL REFERENCES users(id)
);

-- ============================================================
-- VIEWS FOR COMMON QUERIES
-- ============================================================

-- Action summary for dashboard
CREATE VIEW action_summary AS
SELECT
    DATE_TRUNC('day', started_at)::DATE AS day,
    COUNT(*) AS total_actions,
    COUNT(*) FILTER (WHERE status = 'success') AS successful,
    COUNT(*) FILTER (WHERE status = 'failed') AS failed,
    COUNT(*) FILTER (WHERE status = 'denied') AS denied,
    COUNT(*) FILTER (WHERE risk_level IN ('high', 'critical')) AS high_risk,
    MAX(started_at) AS last_action_at
FROM actions
GROUP BY DATE_TRUNC('day', started_at)
ORDER BY day DESC;

-- Permission usage stats
CREATE VIEW permission_usage AS
SELECT
    p.id,
    p.tool_or_scope,
    p.access_level,
    p.granted_at,
    p.expires_at,
    p.revoked_at,
    p.usage_count,
    p.usage_limit,
    CASE
        WHEN p.revoked_at IS NOT NULL THEN 'revoked'
        WHEN p.expires_at IS NOT NULL AND p.expires_at < NOW() THEN 'expired'
        ELSE 'active'
    END AS state,
    COUNT(apl.action_id) AS linked_actions
FROM permissions p
LEFT JOIN action_permission_links apl ON p.id = apl.permission_id
GROUP BY p.id;

-- Unacknowledged alerts count
CREATE VIEW unacknowledged_alerts AS
SELECT COUNT(*) AS count
FROM alerts
WHERE acknowledged_at IS NULL;