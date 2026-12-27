/**
 * LegalErasure — Handles GDPR Art. 17 right to erasure requests
 * All erasure is itself logged (append-only)
 */

import { DatabaseService } from './db';

export class LegalErasureService {
    private db: DatabaseService;

    constructor() {
        this.db = new DatabaseService();
    }

    /**
     * Process a legal erasure request
     * @param tableName Table to erase from
     * @param recordIds IDs to erase
     * @param reason Legal reason
     * @param requestedBy User requesting
     * @param executedBy User executing
     */
    async processErasure(
        tableName: string,
        recordIds: string[],
        reason: string,
        requestedBy: string,
        executedBy: string
    ): Promise<void> {
        // Log the erasure first (append-only)
        await this.db.query(
            `INSERT INTO legal_erasure_log (table_name, record_ids, reason, requested_by, executed_by, executed_at)
             VALUES ($1, $2, $3, $4, $5, NOW())`,
            [tableName, recordIds, reason, requestedBy, executedBy]
        );

        // Perform deletion based on table
        if (tableName === 'actions') {
            await this.db.query(
                `DELETE FROM actions WHERE id = ANY($1)`,
                [recordIds]
            );
        } else if (tableName === 'permissions') {
            await this.db.query(
                `DELETE FROM permissions WHERE id = ANY($1)`,
                [recordIds]
            );
        } else if (tableName === 'alerts') {
            await this.db.query(
                `DELETE FROM alerts WHERE id = ANY($1)`,
                [recordIds]
            );
        } else if (tableName === 'undo_records') {
            await this.db.query(
                `DELETE FROM undo_records WHERE id = ANY($1)`,
                [recordIds]
            );
        }
    }

    /**
     * Get all erasure logs
     */
    async getErasureLogs(): Promise<any[]> {
        const result = await this.db.query(
            'SELECT * FROM legal_erasure_log ORDER BY executed_at DESC'
        );
        return result.rows;
    }
}