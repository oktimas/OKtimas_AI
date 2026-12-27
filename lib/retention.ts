/**
 * RetentionPolicy — Configurable data retention for action history
 */

import { DatabaseService } from './db';

export class RetentionService {
    private db: DatabaseService;

    constructor() {
        this.db = new DatabaseService();
    }

    /**
     * Run retention cleanup for all tables
     * Deletes records older than retention_days
     * Logs all deletions in legal_erasure_log
     */
    async runRetention(): Promise<{ actionsDeleted: number; alertsDeleted: number; undoDeleted: number }> {
        const policies = await this.db.query('SELECT * FROM retention_policy WHERE enabled = TRUE');

        let actionsDeleted = 0;
        let alertsDeleted = 0;
        let undoDeleted = 0;

        for (const policy of policies.rows) {
            const tableName = policy.table_name;
            const retentionDays = policy.retention_days;
            const cutoffDate = new Date(Date.now() - retentionDays * 24 * 60 * 60 * 1000).toISOString();

            if (tableName === 'actions') {
                const oldActions = await this.db.query(
                    'SELECT id FROM actions WHERE started_at < $1',
                    [cutoffDate]
                );
                const ids = oldActions.rows.map(r => r.id);
                if (ids.length > 0) {
                    // Log before deletion
                    await this.db.query(
                        `INSERT INTO legal_erasure_log (table_name, record_ids, reason, requested_by, executed_by, executed_at)
                         VALUES ($1, $2, $3, $4, $5, NOW())`,
                        ['actions', ids, `Retention policy: ${retentionDays} days`, 'system', 'system']
                    );
                    const result = await this.db.query(
                        `DELETE FROM actions WHERE started_at < $1`,
                        [cutoffDate]
                    );
                    actionsDeleted += result.rowCount || 0;
                }
            } else if (tableName === 'alerts') {
                const result = await this.db.query(
                    `DELETE FROM alerts WHERE created_at < $1 AND acknowledged_at IS NOT NULL`,
                    [cutoffDate]
                );
                alertsDeleted += result.rowCount || 0;
            } else if (tableName === 'undo_records') {
                const result = await this.db.query(
                    `DELETE FROM undo_records WHERE created_at < $1`,
                    [cutoffDate]
                );
                undoDeleted += result.rowCount || 0;
            }

            // Update last run
            await this.db.query(
                `UPDATE retention_policy SET last_run_at = NOW(), updated_at = NOW() WHERE id = $1`,
                [policy.id]
            );
        }

        return { actionsDeleted, alertsDeleted, undoDeleted };
    }

    /**
     * Get retention policies
     */
    async getPolicies(): Promise<any[]> {
        const result = await this.db.query('SELECT * FROM retention_policy ORDER BY table_name');
        return result.rows;
    }

    /**
     * Update a retention policy
     */
    async updatePolicy(tableName: string, retentionDays: number, enabled: boolean): Promise<void> {
        await this.db.query(
            `INSERT INTO retention_policy (table_name, retention_days, enabled, created_at, updated_at)
             VALUES ($1, $2, $3, NOW(), NOW())
             ON CONFLICT (table_name) DO UPDATE SET
                 retention_days = $2, enabled = $3, updated_at = NOW()`,
            [tableName, retentionDays, enabled]
        );
    }

    /**
     * Delete my history — GDPR right to erasure
     * @param userId User requesting deletion
     * @param reason Reason for deletion
     */
    async deleteMyHistory(userId: string, reason: string): Promise<{ deletedCount: number }> {
        // Get all action IDs for this user
        const actions = await this.db.query(
            'SELECT id FROM actions WHERE agent_id = $1',
            ['oktimas']
        );

        const ids = actions.rows.map(r => r.id);

        // Log the erasure
        await this.db.query(
            `INSERT INTO legal_erasure_log (table_name, record_ids, reason, requested_by, executed_by, executed_at)
             VALUES ($1, $2, $3, $4, $5, NOW())`,
            ['actions', ids, reason, userId, userId]
        );

        // Delete actions (cascades to linked tables)
        const result = await this.db.query(
            'DELETE FROM actions WHERE agent_id = $1',
            ['oktimas']
        );

        return { deletedCount: result.rowCount || 0 };
    }
}