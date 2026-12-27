/**
 * Timeline API routes
 */

import { Router } from 'express';
import { Logger } from '../lib/logger';
import { ExportService } from '../lib/export';
import { I18n } from '../lib/i18n';

export const router = Router();
const logger = new Logger();
const exportService = new ExportService();

/**
 * GET /api/timeline
 * Get action timeline with filtering
 */
router.get('/', async (req, res) => {
    try {
        const {
            startDate,
            endDate,
            status,
            risk,
            tool,
            permission,
            keyword,
            limit = '100',
            offset = '0'
        } = req.query;

        let query = 'SELECT * FROM actions WHERE 1=1';
        const params: any[] = [];
        let paramIndex = 1;

        if (startDate) {
            query += ` AND started_at >= $${paramIndex++}`;
            params.push(startDate);
        }
        if (endDate) {
            query += ` AND started_at <= $${paramIndex++}`;
            params.push(endDate);
        }
        if (status) {
            query += ` AND status = $${paramIndex++}`;
            params.push(status);
        }
        if (risk) {
            query += ` AND risk_level = $${paramIndex++}`;
            params.push(risk);
        }
        if (tool) {
            query += ` AND tool_name = $${paramIndex++}`;
            params.push(tool);
        }
        if (permission) {
            query += ` AND id IN (SELECT action_id FROM action_permission_links WHERE permission_id = $${paramIndex++})`;
            params.push(permission);
        }
        if (keyword) {
            query += ` AND (tool_name ILIKE $${paramIndex++} OR target_resource ILIKE $${paramIndex++} OR reason ILIKE $${paramIndex++})`;
            params.push(`%${keyword}%`, `%${keyword}%`, `%${keyword}%`);
        }

        query += ` ORDER BY started_at DESC LIMIT $${paramIndex++} OFFSET $${paramIndex++}`;
        params.push(parseInt(limit, 10), parseInt(offset, 10));

        const result = await logger['db'].query(query, params);

        res.json({
            success: true,
            data: result.rows,
            count: result.rows.length,
            total: result.rows.length
        });
    } catch (error) {
        res.status(500).json({ success: false, error: 'Failed to load timeline' });
    }
});

/**
 * GET /api/timeline/:id
 * Get a single action by ID
 */
router.get('/:id', async (req, res) => {
    try {
        const result = await logger['db'].query(
            'SELECT * FROM actions WHERE id = $1',
            [req.params.id]
        );

        if (result.rows.length === 0) {
            return res.status(404).json({ success: false, error: 'Action not found' });
        }

        res.json({ success: true, data: result.rows[0] });
    } catch (error) {
        res.status(500).json({ success: false, error: 'Failed to load action' });
    }
});

/**
 * GET /api/timeline/stats/summary
 * Get summary statistics
 */
router.get('/stats/summary', async (req, res) => {
    try {
        const [today, denied, highRisk, permissions] = await Promise.all([
            logger.getTodayCount(),
            logger.getDeniedCount(),
            logger.getHighRiskCount(),
            logger['db'].query('SELECT COUNT(*) FROM permissions WHERE revoked_at IS NULL')
        ]);

        res.json({
            success: true,
            data: {
                actionsToday: today,
                deniedAttempts: denied,
                highRiskActions: highRisk,
                activePermissions: parseInt(permissions.rows[0].count, 10)
            }
        });
    } catch (error) {
        res.status(500).json({ success: false, error: 'Failed to load summary' });
    }
});

/**
 * GET /api/timeline/verify
 * Verify hash chain integrity
 */
router.get('/verify', async (req, res) => {
    try {
        const results = await logger['db'].query('SELECT * FROM verify_hash_chain()');
        const isValid = results.rows.every((r: any) => r.match);

        res.json({
            success: true,
            data: {
                valid: isValid,
                checks: results.rows,
                totalActions: results.rows.length
            }
        });
    } catch (error) {
        res.status(500).json({ success: false, error: 'Failed to verify hash chain' });
    }
});

/**
 * GET /api/timeline/export
 * Export timeline data
 */
router.get('/export', async (req, res) => {
    try {
        const { format = 'json', startDate, endDate } = req.query;

        if (format === 'csv') {
            const csv = await exportService.exportToCSV(startDate as string, endDate as string);
            res.setHeader('Content-Type', 'text/csv');
            res.setHeader('Content-Disposition', `attachment; filename="timeline-${Date.now()}.csv"`);
            return res.send(csv);
        }

        if (format === 'json') {
            const json = await exportService.exportToJSON(startDate as string, endDate as string);
            res.setHeader('Content-Type', 'application/json');
            res.setHeader('Content-Disposition', `attachment; filename="timeline-${Date.now()}.json"`);
            return res.send(json);
        }

        if (format === 'pdf') {
            const pdf = await exportService.exportToPDF(startDate as string, endDate as string);
            res.setHeader('Content-Type', 'application/pdf');
            res.setHeader('Content-Disposition', `attachment; filename="timeline-${Date.now()}.pdf"`);
            return res.send(pdf);
        }

        res.status(400).json({ success: false, error: 'Invalid format' });
    } catch (error) {
        res.status(500).json({ success: false, error: 'Failed to export timeline' });
    }
});

export default router;