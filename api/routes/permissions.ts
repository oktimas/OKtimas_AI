/**
 * Permissions API routes
 */

import { Router } from 'express';
import { DatabaseService } from '../lib/db';
import { KillSwitch } from '../lib/kill-switch';
import { AlertService } from '../lib/alert-rules';
import { rateLimiter } from '../lib/rate-limit';

export const router = Router();
const db = DatabaseService.getInstance();
const killSwitch = new KillSwitch();
const alertService = new AlertService();

/**
 * GET /api/permissions
 * Get all permissions with filtering
 */
router.get('/', async (req, res) => {
    try {
        const { status, tool, limit = '100' } = req.query;

        let query = 'SELECT * FROM permissions WHERE 1=1';
        const params: any[] = [];
        let paramIndex = 1;

        if (status === 'active') {
            query += ` AND revoked_at IS NULL`;
        } else if (status === 'expired') {
            query += ` AND revoked_at IS NOT NULL`;
        } else if (status === 'revoked') {
            query += ` AND revoked_at IS NOT NULL`;
        }

        if (tool) {
            query += ` AND tool_name = $${paramIndex++}`;
            params.push(tool);
        }

        query += ` ORDER BY created_at DESC LIMIT $${paramIndex++}`;
        params.push(parseInt(limit, 10));

        const result = await db.query(query, params);

        res.json({
            success: true,
            data: result.rows
        });
    } catch (error) {
        res.status(500).json({ success: false, error: 'Failed to load permissions' });
    }
});

/**
 * GET /api/permissions/:id
 * Get a single permission by ID
 */
router.get('/:id', async (req, res) => {
    try {
        const result = await db.query(
            'SELECT * FROM permissions WHERE id = $1',
            [req.params.id]
        );

        if (result.rows.length === 0) {
            return res.status(404).json({ success: false, error: 'Permission not found' });
        }

        res.json({ success: true, data: result.rows[0] });
    } catch (error) {
        res.status(500).json({ success: false, error: 'Failed to load permission' });
    }
});

/**
 * POST /api/permissions
 * Create a new permission
 */
router.post('/', async (req, res) => {
    try {
        const { toolName, accessLevel, expiresAt, description } = req.body;

        const result = await db.query(
            `INSERT INTO permissions (id, user_id, tool_name, access_level, granted_via, expires_at, created_at, updated_at)
             VALUES ($1, $2, $3, $4, $5, $6, NOW(), NOW())
             RETURNING *`,
            [require('crypto').randomUUID(), 'hassan', toolName, accessLevel, 'user', expiresAt || null]
        );

        res.status(201).json({ success: true, data: result.rows[0] });
    } catch (error) {
        res.status(500).json({ success: false, error: 'Failed to create permission' });
    }
});

/**
 * DELETE /api/permissions/:id
 * Revoke a permission
 */
router.delete('/:id', async (req, res) => {
    try {
        const result = await db.query(
            `UPDATE permissions SET revoked_at = NOW(), revoked_reason = $2, updated_at = NOW()
             WHERE id = $1 AND revoked_at IS NULL
             RETURNING *`,
            [req.params.id, req.body.reason || 'User revoked']
        );

        if (result.rows.length === 0) {
            return res.status(404).json({ success: false, error: 'Permission not found or already revoked' });
        }

        res.json({ success: true, data: result.rows[0] });
    } catch (error) {
        res.status(500).json({ success: false, error: 'Failed to revoke permission' });
    }
});

/**
 * GET /api/permissions/stats/summary
 * Get permission summary stats
 */
router.get('/stats/summary', async (req, res) => {
    try {
        const [active, expired, revoked] = await Promise.all([
            db.query('SELECT COUNT(*) FROM permissions WHERE revoked_at IS NULL'),
            db.query('SELECT COUNT(*) FROM permissions WHERE expires_at IS NOT NULL AND expires_at < NOW()'),
            db.query('SELECT COUNT(*) FROM permissions WHERE revoked_at IS NOT NULL')
        ]);

        res.json({
            success: true,
            data: {
                active: parseInt(active.rows[0].count, 10),
                expired: parseInt(expired.rows[0].count, 10),
                revoked: parseInt(revoked.rows[0].count, 10)
            }
        });
    } catch (error) {
        res.status(500).json({ success: false, error: 'Failed to load permission summary' });
    }
});

/**
 * POST /api/permissions/kill-switch/activate
 * Activate the kill switch
 */
router.post('/kill-switch/activate', async (req, res) => {
    try {
        const { reason } = req.body;
        const success = await killSwitch.activate(reason || 'User activated');

        if (success) {
            await killSwitch.revokeAllPermissions();
            res.json({ success: true, message: 'Kill switch activated' });
        } else {
            res.status(400).json({ success: false, error: 'Kill switch already active' });
        }
    } catch (error) {
        res.status(500).json({ success: false, error: 'Failed to activate kill switch' });
    }
});

/**
 * POST /api/permissions/kill-switch/deactivate
 * Deactivate the kill switch
 */
router.post('/kill-switch/deactivate', async (req, res) => {
    try {
        const { reason } = req.body;
        const success = await killSwitch.deactivate(reason || 'User deactivated');

        if (success) {
            res.json({ success: true, message: 'Kill switch deactivated' });
        } else {
            res.status(400).json({ success: false, error: 'Kill switch not active' });
        }
    } catch (error) {
        res.status(500).json({ success: false, error: 'Failed to deactivate kill switch' });
    }
});

/**
 * GET /api/permissions/kill-switch/state
 * Get kill switch state
 */
router.get('/kill-switch/state', async (req, res) => {
    try {
        const state = await killSwitch.getState();
        res.json({ success: true, data: state });
    } catch (error) {
        res.status(500).json({ success: false, error: 'Failed to get kill switch state' });
    }
});

export default router;