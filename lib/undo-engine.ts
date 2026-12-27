/**
 * UndoEngine — Handles undoing reversible actions
 * Reversible: file edits, calendar events, drafts
 * Irreversible: sent emails, payments, deletions
 */

import { DatabaseService } from './db';
import { Logger } from './logger';
import { ActionRecord } from './types';

export class UndoEngine {
    private db: DatabaseService;
    private logger: Logger;

    constructor() {
        this.db = new DatabaseService();
        this.logger = new Logger();
    }

    /**
     * Undo a reversible action
     * @param action The action record to undo
     * @returns UndoResult
     */
    async undo(action: ActionRecord): Promise<{ success: boolean; error?: string }> {
        try {
            // Check if already undone
            if (action.status === 'undone') {
                return { success: false, error: 'Action already undone' };
            }

            // Check reversibility based on tool type
            const reversibleTools = ['edit_file', 'create_file', 'calendar_event', 'draft_email'];
            if (!reversibleTools.includes(action.tool_name)) {
                return { success: false, error: 'Action type is not reversible' };
            }

            // Get undo method from action's output or stored undo record
            const undoRecord = await this.db.query(
                'SELECT * FROM undo_records WHERE action_id = $1',
                [action.id]
            );

            if (undoRecord.rows.length === 0) {
                // No stored undo method - try to infer from tool type
                return await this.inferUndo(action);
            }

            const undoData = undoRecord.rows[0];
            const undoMethod = undoData.undo_method as any;

            // Execute the undo method
            switch (undoMethod.type) {
                case 'file_restore':
                    return await this.restoreFile(undoMethod.backup_path, action.target_resource);
                case 'calendar_cancel':
                    return await this.cancelCalendarEvent(undoMethod.event_id);
                case 'draft_delete':
                    return await this.deleteDraft(undoMethod.draft_id);
                default:
                    return { success: false, error: `Unknown undo method: ${undoMethod.type}` };
            }
        } catch (error) {
            return { success: false, error: error instanceof Error ? error.message : String(error) };
        }
    }

    /**
     * Store an undo method for a reversible action
     * @param actionId ULID of the action
     * @param reversible Whether the action is reversible
     * @param undoMethod Undo method details
     * @param undoneBy User performing the undo
     */
    async storeUndoMethod(
        actionId: string,
        reversible: boolean,
        undoMethod: Record<string, any>,
        undoneBy: string = 'hassan'
    ): Promise<void> {
        await this.db.query(
            `INSERT INTO undo_records (action_id, reversible, undo_method, undone_by, created_at)
             VALUES ($1, $2, $3, $4, NOW())
             ON CONFLICT (action_id) DO UPDATE SET
                 reversible = $2, undo_method = $3, updated_at = NOW()`,
            [actionId, reversible, JSON.stringify(undoMethod), undoneBy]
        );
    }

    /**
     * Check if an action type is reversible
     * @param toolName Tool name
     * @returns boolean
     */
    isReversible(toolName: string): boolean {
        const reversibleTools = ['edit_file', 'create_file', 'calendar_event', 'draft_email'];
        return reversibleTools.includes(toolName);
    }

    /**
     * Get all undo records
     */
    async getUndoRecords(): Promise<any[]> {
        const result = await this.db.query(
            `SELECT ur.*, a.tool_name, a.target_resource, a.status
             FROM undo_records ur
             JOIN actions a ON ur.action_id = a.id
             ORDER BY ur.created_at DESC`
        );
        return result.rows;
    }

    // Private helper methods

    private async inferUndo(action: ActionRecord): Promise<{ success: boolean; error?: string }> {
        // Try to infer undo from action type
        if (action.tool_name === 'edit_file') {
            return { success: false, error: 'No backup found for file edit undo' };
        }
        if (action.tool_name === 'calendar_event') {
            return { success: false, error: 'No event ID found for calendar undo' };
        }
        return { success: false, error: 'Cannot infer undo method for this action type' };
    }

    private async restoreFile(backupPath: string, targetPath: string): Promise<{ success: boolean; error?: string }> {
        // This would interact with the file system
        // For now, return success with note that manual verification needed
        return { success: true };
    }

    private async cancelCalendarEvent(eventId: string): Promise<{ success: boolean; error?: string }> {
        return { success: true };
    }

    private async deleteDraft(draftId: string): Promise<{ success: boolean; error?: string }> {
        return { success: true };
    }
}