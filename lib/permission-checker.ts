/**
 * PermissionChecker — Checks if an agent is allowed to perform an action
 * Writes permission linkage records for audit traceability
 */

import { ActionRecord, PermissionRecord, ActionPermissionLink, PermissionCheckResult } from './types';
import { DatabaseService } from './db';

export class PermissionChecker {
    private db: DatabaseService;

    constructor() {
        this.db = new DatabaseService();
    }

    /**
     * Check whether a permission is granted for this action
     * @param action The action to check permissions for
     * @returns PermissionCheckResult
     */
    async checkPermission(action: Partial<ActionRecord>): Promise<PermissionCheckResult> {
        if (!action.tool_name) {
            return { granted: false, reason: 'No tool_name specified' };
        }

        // Check if kill switch is active (handled by middleware too)
        // Check existing permissions for this tool/scope
        const permissions = await this.db.query(
            'SELECT * FROM permissions WHERE tool_or_scope = $1 AND user_id = $2 AND revoked_at IS NULL',
            [action.tool_name, 'hassan']
        );

        const now = new Date().toISOString();
        const activePermission = permissions.rows.find((p: any) => {
            if (!p.expires_at || new Date(p.expires_at) > new Date(now)) {
                return true;
            }
            return false;
        });

        if (!activePermission) {
            return {
                granted: false,
                reason: `No active permission for tool '${action.tool_name}'`,
                scope_check_result: 'none_required'
            };
        }

        // Check usage limit
        if (activePermission.usage_limit && activePermission.usage_count >= activePermission.usage_limit) {
            return {
                granted: false,
                reason: `Permission usage limit reached for '${action.tool_name}'`,
                permissionId: activePermission.id,
                scope_check_result: 'exceeded'
            };
        }

        return {
            granted: true,
            reason: 'Permission granted',
            permissionId: activePermission.id,
            scope_check_result: 'within_scope'
        };
    }

    /**
     * Grant a new permission
     * @param permission Permission data
     * @returns The created permission record
     */
    async grantPermission(permission: Partial<PermissionRecord>): Promise<PermissionRecord> {
        // Check if similar permission already exists
        const existing = await this.db.query(
            'SELECT * FROM permissions WHERE tool_or_scope = $1 AND user_id = $2 AND revoked_at IS NULL',
            [permission.tool_or_scope, 'hassan']
        );

        if (existing.rows.length > 0) {
            // Extend or update existing permission instead of creating duplicate
            const perm = existing.rows[0];
            const updated = await this.db.query(
                `UPDATE permissions SET usage_count = usage_count + 1, updated_at = NOW()
                 WHERE id = $3 RETURNING *`,
                [perm.id, perm.tool_or_scope, perm.id]
            );
            return updated.rows[0];
        }

        const id = this.generateULID();
        const result = await this.db.query(
            `INSERT INTO permissions (id, user_id, tool_or_scope, access_level, granted_via, expires_at, usage_limit, created_at, updated_at)
             VALUES ($1, $2, $3, $4, $5, $6, $7, NOW(), NOW())
             RETURNING *`,
            [
                id,
                'hassan',
                permission.tool_or_scope,
                permission.access_level,
                permission.granted_via || 'prompt',
                permission.expires_at || null,
                permission.usage_limit || null
            ]
        );

        // Log permission grant as an action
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
                'grant_permission',
                'write',
                `permissions/${id}`,
                `Permission granted: ${permission.tool_or_scope}`,
                { tool: permission.tool_or_scope, access_level: permission.access_level },
                { permission_id: id },
                'success',
                'low',
                new Date().toISOString(),
                new Date().toISOString(),
                0,
                'Permission granted by middleware',
                '0'.repeat(64),
                '0'.repeat(64),
                new Date().toISOString(),
                new Date().toISOString()
            ]
        );

        return result.rows[0];
    }

    /**
     * Revoke a permission
     * @param permissionId ULID of permission to revoke
     * @param reason Reason for revocation
     * @returns True if successful
     */
    async revokePermission(permissionId: string, reason: string): Promise<boolean> {
        const result = await this.db.query(
            `UPDATE permissions SET revoked_at = NOW(), revoked_reason = $2, updated_at = NOW()
             WHERE id = $1 AND revoked_at IS NULL
             RETURNING *`,
            [permissionId, reason]
        );
        return result.rows.length > 0;
    }

    /**
     * Get all permissions for the current user
     */
    async getPermissions(): Promise<PermissionRecord[]> {
        const result = await this.db.query(
            'SELECT * FROM permissions WHERE user_id = $1 ORDER BY created_at DESC',
            ['hassan']
        );
        return result.rows;
    }

    /**
     * Check usage limit and increment counter
     */
    async trackUsage(permissionId: string): Promise<void> {
        await this.db.query(
            `UPDATE permissions SET usage_count = usage_count + 1, updated_at = NOW() WHERE id = $1`,
            [permissionId]
        );
    }

    private generateULID(): string {
        // Simple ULID-like generation (timestamp + random)
        const timestamp = Date.now().toString(36).toUpperCase();
        const random = Array.from({ length: 16 }, () =>
            '0123456789ABCDEFGHJKMNPQRSTVWXYZ'[Math.floor(Math.random() * 32)]
        ).join('');
        return (timestamp + random).substring(0, 26);
    }
}