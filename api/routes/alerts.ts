/**
 * Alerts API routes
 */

import { Router } from 'express';
import { AlertService } from '../lib/alert-rules';
import { DatabaseService } from '../lib/db';

export const router = Router();
const alertService = new AlertService();
const db = DatabaseService.getInstance();

/**
 * GET /api/alerts
 * Get all alerts with filtering
 */
router.get('/', async (req, res) => {
    try {
        const { severity, acknowledged, limit = '100' } = req.query;

        let query = 'SELECT * FROM alerts WHERE 1=1';
        const params: any[] = [];
        let paramIndex = 1;

        if (severity) {
            query += ` AND severity = $${paramIndex++}`;
            params.push(severity);
        }

        if (acknowledged === 'true') {
            query += ` AND acknowledged_at IS NOT NULL`;
        } else if (acknowledged === 'false') {
            query += ` AND acknowledged_at IS NULL`;
        }

        query += ` ORDER BY created_at DESC LIMIT $${paramIndex++}`;
        params.push(parseInt(limit, 10));

        const result = await db.query(query, params);

        res.json({
            success: true,
            data: result.rows
        });
    } catch (error) {
        res.status(500).json({ success: false, error: 'Failed to load alerts' });
    }
});

/**
 * GET /api/alerts/:id
 * Get a single alert by ID
 */
router.get('/:id', async (req, res) => {
    try {
        const result = await db.query(
            'SELECT * FROM alerts WHERE id = $1',
            [req.params.id]
        );

        if (result.rows.length === 0) {
            return res.status(404).json({ success: false, error: 'Alert not found' });
        }

        res.json({ success: true, data: result.rows[0] });
    } catch (error) {
        res.status(500).json({ success: false, error: 'Failed to load alert' });
    }
});

/**
 * POST /api/alerts/:id/acknowledge
 * Acknowledge an alert
 */
router.post('/:id/acknowledge', async (req, res) => {
    try {
        const { userId } = req.body;
        const success = await alertService.acknowledgeAlert(req.params.id, userId || 'hassan');

        if (success) {
            res.json({ success: true, message: 'Alert acknowledged' });
        } else {
            res.status(400).json({ success: false, error: 'Alert already acknowledged' });
        }
    } catch (error) {
        res.status(500).json({ success: false, error: 'Failed to acknowledge alert' });
    }
});

/**
 * GET /api/alerts/unacknowledged
 * Get unacknowledged alerts
 */
router.get('/unacknowledged', async (req, res) => {
    try {
        const alerts = await alertService.getUnacknowledgedAlerts();
        res.json({ success: true, data: alerts });
    } catch (error) {
        res.status(500).json({ success: false, error: 'Failed to load unacknowledged alerts' });
    }
});

export default router;