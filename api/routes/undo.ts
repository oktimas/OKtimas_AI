/**
 * Undo API routes
 */

import { Router } from 'express';
import { UndoEngine } from '../lib/undo-engine';
import { Logger } from '../lib/logger';
import { DatabaseService } from '../lib/db';

export const router = Router();
const undoEngine = new UndoEngine();
const logger = new Logger();
const db = DatabaseService.getInstance();

/**
 * GET /api/undo
 * Get all undo records
 */
router.get('/', async (req, res) => {
    try {
        const records = await undoEngine.getUndoRecords();
        res.json({ success: true, data: records });
    } catch (error) {
        res.status(500).json({ success: false, error: 'Failed to load undo records' });
    }
});

/**
 * GET /api/undo/:actionId
 * Check if an action can be undone
 */
router.get('/:actionId', async (req, res) => {
    try {
        const result = await db.query(
            'SELECT * FROM actions WHERE id = $1',
            [req.params.actionId]
        );

        if (result.rows.length === 0) {
            return res.status(404).json({ success: false, error: 'Action not found' });
        }

        const action = result.rows[0];
        const reversible = undoEngine.isReversible(action.tool_name);

        res.json({
            success: true,
            data: {
                action,
                reversible,
                canUndo: reversible && action.status !== 'undone'
            }
        });
    } catch (error) {
        res.status(500).json({ success: false, error: 'Failed to check undo status' });
    }
});

/**
 * POST /api/undo/:actionId
 * Undo an action
 */
router.post('/:actionId', async (req, res) => {
    try {
        const result = await db.query(
            'SELECT * FROM actions WHERE id = $1',
            [req.params.actionId]
        );

        if (result.rows.length === 0) {
            return res.status(404).json({ success: false, error: 'Action not found' });
        }

        const action = result.rows[0];

        if (!undoEngine.isReversible(action.tool_name)) {
            return res.status(400).json({ success: false, error: 'Action type is not reversible' });
        }

        if (action.status === 'undone') {
            return res.status(400).json({ success: false, error: 'Action already undone' });
        }

        const undoResult = await undoEngine.undo(action);

        if (undoResult.success) {
            // Update action status
            await db.query(
                `UPDATE actions SET status = 'undone', updated_at = NOW() WHERE id = $1`,
                [action.id]
            );

            // Log the undo
            await logger.logUndo({
                action_id: action.id,
                reversible: true,
                undone_at: new Date().toISOString(),
                undone_by: 'hassan'
            });

            res.json({ success: true, message: 'Action undone successfully' });
        } else {
            res.status(400).json({ success: false, error: undoResult.error });
        }
    } catch (error) {
        res.status(500).json({ success: false, error: 'Failed to undo action' });
    }
});

export default router;