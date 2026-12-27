-- ============================================================
-- OKTIMAS Action History â€” actions table (migration 001)
-- ============================================================
-- Applied in name order by scripts/db-migrate.mjs (`npm run db:migrate`).
-- Column set follows migrations/001_actions.sql at the repo root; the hash
-- chain, permissions and alerts tables stay in that documented schema.

CREATE TABLE IF NOT EXISTS actions (
    id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    agent_id                TEXT NOT NULL DEFAULT 'oktimas',

    tool_name               TEXT NOT NULL,
    action_type             TEXT NOT NULL
        CHECK (action_type IN ('read', 'write', 'send', 'delete', 'spend', 'execute')),
    target_resource         TEXT,
    summary_human_readable  TEXT NOT NULL,

    input_redacted          JSONB NOT NULL DEFAULT '{}'::jsonb,
    output_redacted         JSONB NOT NULL DEFAULT '{}'::jsonb,

    status                  TEXT NOT NULL DEFAULT 'pending'
        CHECK (status IN ('pending', 'success', 'failed', 'denied', 'cancelled', 'undone')),
    risk_level              TEXT NOT NULL DEFAULT 'low'
        CHECK (risk_level IN ('low', 'medium', 'high', 'critical')),

    reason_trace            TEXT,

    started_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    ended_at                TIMESTAMPTZ,
    duration_ms             BIGINT,

    created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_actions_started_at ON actions (started_at DESC);
CREATE INDEX IF NOT EXISTS idx_actions_status ON actions (status);
CREATE INDEX IF NOT EXISTS idx_actions_risk_level ON actions (risk_level);
CREATE INDEX IF NOT EXISTS idx_actions_tool_name ON actions (tool_name);