/**
 * KillSwitch — Pause OKTIMAS and revoke all active permissions instantly
 * The kill switch activation itself is logged as an action
 */

import { DatabaseService } from './db';
import { PermissionChecker } from './permission-checker';

export class KillSwitch {
    private db: DatabaseService;
    private permissionChecker: PermissionChecker;

    constructor() {
        this.db = new DatabaseService();
        this.permissionChecker = new PermissionChecker();
    }

    /**
     * Activate the kill switch
     * @param reason Reason for activation
     * @param activatedBy User who activated
     * @returns True if successful
     */
    async activate(reason: string, activatedBy: string = 'hassan'): Promise<boolean> {
        try {
            // Check if already active
            const state = await this.getState();
            if (state.active) {
                return false; // Already active
            }

            // Log kill switch activation as an action
            const id = this.generateULID();
            await this.db.query(
                `INSERT INTO actions (id, session_id, parent_action_id, agent_id, tool_name, action_type,
                     target_resource, summary_human_readable, input_redacted, output_redacted,
                     status, risk_level, started_at, ended_at, duration_ms, reason_trace,
                     prev_hash, hash, created_at, updated_at)
                 VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14, $15, $16, $17, $18, $19, $20)`,
                [
                    id,
                    id,
                    null,
                    'oktimas',
                    'kill_switch',
                    'execute',
                    'system/kill_switch',
                    'Kill switch activated: OKTIMAS paused',
                    { reason, activated_by: activatedBy },
                    { activated: true, timestamp: new Date().toISOString() },
                    'success',
                    'critical',
                    new Date().toISOString(),
                    new Date().toISOString(),
                    0,
                    reason,
                    '0'.repeat(64),
                    '0'.repeat(64),
                    new Date().toISOString(),
                    new Date().toISOString()
                ]
            );

            // Store kill switch state in a special table or use permissions revocation
            await this.db.query(
                `INSERT INTO permissions (id, user_id, tool_or_scope, access_level, granted_via, expires_at, usage_limit, created_at, updated_at)
                 VALUES ($1, $2, $3, $4, $5, $6, $7, NOW(), NOW())
                 ON CONFLICT (id) DO NOTHING`,
                ['kill_switch_state', 'hassan', 'system:*', 'spend', 'policy', null, null]
            );

            return true;
        } catch (error) {
            console.error('Kill switch activation failed:', error);
            return false;
        }
    }

    /**
     * Deactivate the kill switch
     * @param reason Reason for deactivation
     * @param deactivatedBy User who deactivated
     * @returns True if successful
     */
    async deactivate(reason: string, deactivatedBy: string = 'hassan'): Promise<boolean> {
        try {
            // Revoke the kill switch permission
            await this.db.query(
                `UPDATE permissions SET revoked_at = NOW(), revoked_reason = $2, updated_at = NOW()
                 WHERE id = $1 AND tool_or_scope = $3`,
                ['kill_switch_state', reason, 'system:*']
            );

            // Log deactivation
            const id = this.generateULID();
            await this.db.query(
                `INSERT INTO actions (id, session_id, parent_action_id, agent_id, tool_name, action_type,
                     target_resource, summary_human_readable, input_redacted, output_redacted,
                     status, risk_level, started_at, ended_at, duration_ms, reason_trace,
                     prev_hash, hash, created_at, updated_at)
                 VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14, $15, $16, $17, $18, $19, $20)`,
                [
                    id,
                    id,
                    null,
                    'oktimas',
                    'kill_switch',
                    'execute',
                    'system/kill_switch',
                    'Kill switch deactivated: OKTIMAS resumed',
                    { reason, deactivated_by: deactivatedBy },
                    { deactivated: true, timestamp: new Date().toISOString() },
                    'success',
                    'critical',
                    new Date().toISOString(),
                    new Date().toISOString(),
                    0,
                    reason,
                    '0'.repeat(64),
                    '0'.repeat(64),
                    new Date().toISOString(),
                    new Date().toISOString()
                ]
            );

            return true;
        } catch (error) {
            console.error('Kill switch deactivation failed:', error);
            return false;
        }
    }

    /**
     * Check if kill switch is active
     */
    async isActive(): Promise<boolean> {
        const result = await this.db.query(
            `SELECT id FROM permissions WHERE id = 'kill_switch_state' AND revoked_at IS NULL`
        );
        return result.rows.length > 0;
    }

    /**
     * Get current kill switch state
     */
    async getState(): Promise<{ active: boolean; reason?: string; activated_at?: string }> {
        const result = await this.db.query(
            `SELECT revoked_at, revoked_reason, granted_at FROM permissions WHERE id = 'kill_switch_state'`
        );
        if (result.rows.length === 0) {
            return { active: false };
        }
        const row = result.rows[0];
        return {
            active: !row.revoked_at,
            reason: row.revoked_reason,
            activated_at: row.granted_at
        };
    }

    /**
     * Revoke all active permissions (called by kill switch)
     */
    async revokeAllPermissions(): Promise<number> {
        const result = await this.db.query(
            `UPDATE permissions SET revoked_at = NOW(), revoked_reason = $1, updated_at = NOW()
             WHERE revoked_at IS NULL AND id != 'kill_switch_state'
             RETURNING id`,
            ['Kill switch activated - all permissions revoked']
        );
        return result.rows.length;
    }

    private generateULID(): string {
        const timestamp = Date.now().toString(36).toUpperCase();
        const random = Array.from({ length: 16 }, () =>
            '0123456789ABCDEFGHJKMNPQRSTVWXYZ'[Math.floor(Math.random() * 32)]
        ).join('');
        return (timestamp + random).substring(0, 26);
    }
}