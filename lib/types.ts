/**
 * OKTIMAS Action History — Shared Types
 * All types used across the audit system
 */

export type ActionStatus = 'pending' | 'success' | 'failed' | 'denied' | 'cancelled' | 'undone';
export type RiskLevel = 'low' | 'medium' | 'high' | 'critical';
export type AccessLevel = 'read' | 'write' | 'send' | 'delete' | 'spend';
export type ScopeCheckResult = 'within_scope' | 'exceeded' | 'none_required';
export type PermissionVia = 'prompt' | 'settings' | 'policy';

export interface ActionRecord {
    id: string;                    // ULID
    session_id: string;            // ULID
    parent_action_id?: string;     // ULID
    agent_id: string;              // "oktimas"
    tool_name: string;
    action_type: string;           // "read" | "write" | "send" | "delete" | "spend" | "execute"
    target_resource?: string;
    summary_human_readable: string;
    input_redacted: Record<string, any>;
    output_redacted?: Record<string, any>;
    status: ActionStatus;
    risk_level: RiskLevel;
    started_at: string;            // ISO timestamp
    ended_at?: string;
    duration_ms?: number;
    reason_trace?: string;
    prev_hash: string;
    hash: string;
    created_at: string;
    updated_at: string;
}

export interface PermissionRecord {
    id: string;                    // ULID
    user_id: string;
    tool_or_scope: string;
    access_level: AccessLevel;
    granted_at: string;
    granted_via: PermissionVia;
    expires_at?: string;
    usage_limit?: number;
    revoked_at?: string;
    revoked_reason?: string;
    usage_count: number;
    created_at: string;
    updated_at: string;
}

export interface ActionPermissionLink {
    action_id: string;
    permission_id?: string;
    scope_check_result: ScopeCheckResult;
    checked_at: string;
}

export interface UndoRecord {
    action_id: string;
    reversible: boolean;
    undo_method?: Record<string, any>;
    undone_at?: string;
    undone_by: string;
    created_at: string;
}

export interface AlertRecord {
    id: string;                    // ULID
    action_id: string;
    type: string;                  // scope_exceeded, unusual_time, unusual_volume, high_risk_resource
    severity: 'low' | 'medium' | 'high' | 'critical';
    message: string;
    acknowledged_at?: string;
    acknowledged_by?: string;
    created_at: string;
}

export interface PermissionCheckResult {
    granted: boolean;
    reason?: string;
    permissionId?: string;
    scope_check_result?: ScopeCheckResult;
}

export interface ToolResult {
    success: boolean;
    output?: any;
    error?: string;
}

export interface UndoResult {
    success: boolean;
    error?: string;
}

export interface KillSwitchState {
    active: boolean;
    revoked_at?: string;
    revoked_by?: string;
    reason?: string;
}

export interface RedactionRule {
    name: string;
    pattern: RegExp;
    replacement: string;
}