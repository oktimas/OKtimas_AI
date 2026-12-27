/**
 * Logger — Persists action records to the database
 * Handles pending, success, failed, denied statuses
 */

import { ActionRecord, UndoRecord } from './types';
import { DatabaseService } from './db';

export class Logger {
    private db: DatabaseService;

    constructor() {
        this.db = new DatabaseService();
    }

    /**
     * Log an action to the database
     * @param action Action data (must include all required fields)
     * @returns The inserted action record
     */
    async logAction(action: Partial<ActionRecord>): Promise<ActionRecord> {
        if (!action.id) {
            throw new Error('Action must have an id (ULID)');
        }
        if (!action.session_id) {
            throw new Error('Action must have a session_id');
        }

        const result = await this.db.query(
            `INSERT INTO actions (
                id, session_id, parent_action_id, agent_id, tool_name, action_type,
                target_resource, summary_human_readable, input_redacted, output_redacted,
                status, risk_level, started_at, ended_at, duration_ms, reason_trace,
                prev_hash, hash, created_at, updated_at
            ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14, $15, $16, $17, $18, $19, $20)
            RETURNING *`,
            [
                action.id,
                action.session_id,
                action.parent_action_id || null,
                action.agent_id || 'oktimas',
                action.tool_name || 'unknown',
                action.action_type || 'execute',
                action.target_resource || null,
                action.summary_human_readable || 'No summary',
                JSON.stringify(action.input_redacted || {}),
                JSON.stringify(action.output_redacted || {}),
                action.status || 'pending',
                action.risk_level || 'low',
                action.started_at || new Date().toISOString(),
                action.ended_at || null,
                action.duration_ms || null,
                action.reason_trace || null,
                action.prev_hash || '0'.repeat(64),
                action.hash || '0'.repeat(64),
                new Date().toISOString(),
                new Date().toISOString()
            ]
        );

        return result.rows[0];
    }

    /**
     * Update an existing action (only for mutable fields: status, output, duration, hash)
     * @param actionId ULID of the action
     * @param updates Fields to update
     * @returns The updated action record
     */
    async updateAction(actionId: string, updates: Partial<Pick<ActionRecord,
        'status' | 'output_redacted' | 'ended_at' | 'duration_ms' | 'hash' | 'reason_trace' | 'risk_level'
    >>): Promise<ActionRecord> {
        const setClauses: string[] = [];
        const values: any[] = [];
        let paramIdx = 1;

        const allowedFields = ['status', 'output_redacted', 'ended_at', 'duration_ms', 'hash', 'reason_trace', 'risk_level'];
        for (const [key, value] of Object.entries(updates)) {
            if (allowedFields.includes(key)) {
                setClauses.push(`${key} = $${paramIdx++}`);
                values.push(key === 'output_redacted' ? JSON.stringify(value) : value);
            }
        }

        if (setClauses.length === 0) {
            throw new Error('No valid fields to update');
        }

        setClauses.push(`updated_at = $${paramIdx++}`);
        values.push(new Date().toISOString());
        values.push(actionId);

        const result = await this.db.query(
            `UPDATE actions SET ${setClauses.join(', ')} WHERE id = $${paramIdx} RETURNING *`,
            values
        );

        if (result.rows.length === 0) {
            throw new Error(`Action not found: ${actionId}`);
        }

        return result.rows[0];
    }

    /**
     * Get an action by ID
     */
    async getAction(actionId: string): Promise<ActionRecord | null> {
        const result = await this.db.query(
            'SELECT * FROM actions WHERE id = $1',
            [actionId]
        );
        return result.rows.length > 0 ? result.rows[0] : null;
    }

    /**
     * Get actions for a session, ordered by time
     */
    async getActions(sessionId?: string, limit: number = 100, offset: number = 0): Promise<ActionRecord[]> {
        const query = sessionId
            ? 'SELECT * FROM actions WHERE session_id = $1 ORDER BY started_at DESC LIMIT $2 OFFSET $3'
            : 'SELECT * FROM actions ORDER BY started_at DESC LIMIT $2 OFFSET $3';
        const params = sessionId ? [sessionId, limit, offset] : [limit, offset];

        const result = await this.db.query(query, params);
        return result.rows;
    }

    /**
     * Get actions by status
     */
    async getActionsByStatus(status: string, limit: number = 100): Promise<ActionRecord[]> {
        const result = await this.db.query(
            'SELECT * FROM actions WHERE status = $1 ORDER BY started_at DESC LIMIT $2',
            [status, limit]
        );
        return result.rows;
    }

    /**
     * Get actions by date range
     */
    async getActionsByDateRange(startDate: string, endDate: string): Promise<ActionRecord[]> {
        const result = await this.db.query(
            `SELECT * FROM actions WHERE started_at >= $1 AND started_at <= $2 ORDER BY started_at ASC`,
            [startDate, endDate]
        );
        return result.rows;
    }

    /**
     * Get action count for today
     */
    async getTodayCount(): Promise<number> {
        const result = await this.db.query(
            `SELECT COUNT(*) FROM actions WHERE DATE(started_at) = CURRENT_DATE`
        );
        return parseInt(result.rows[0].count, 10);
    }

    /**
     * Get denied actions count
     */
    async getDeniedCount(): Promise<number> {
        const result = await this.db.query(
            `SELECT COUNT(*) FROM actions WHERE status = 'denied'`
        );
        return parseInt(result.rows[0].count, 10);
    }

    /**
     * Get high risk actions count
     */
    async getHighRiskCount(): Promise<number> {
        const result = await this.db.query(
            `SELECT COUNT(*) FROM actions WHERE risk_level IN ('high', 'critical')`
        );
        return parseInt(result.rows[0].count, 10);
    }

    /**
     * Log an undo record
     * @param undoRecord Undo data
     * @returns The inserted undo record
     */
    async logUndo(undoRecord: Partial<UndoRecord>): Promise<UndoRecord> {
        const result = await this.db.query(
            `INSERT INTO undo_records (action_id, reversible, undo_method, undone_at, undone_by, created_at)
             VALUES ($1, $2, $3, $4, $5, NOW())
             RETURNING *`,
            [
                undoRecord.action_id,
                undoRecord.reversible ?? false,
                JSON.stringify(undoRecord.undo_method || {}),
                undoRecord.undone_at || null,
                undoRecord.undone_by || 'hassan'
            ]
        );
        return result.rows[0];
    }
}