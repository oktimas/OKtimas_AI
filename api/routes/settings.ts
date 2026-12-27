/**
 * Settings API routes
 */

import { Router } from 'express';
import { DatabaseService } from '../lib/db';
import { RetentionService } from '../lib/retention';
import { LegalErasureService } from '../lib/legal-erasure';

export const router = Router();
const db = DatabaseService.getInstance();
const retentionService = new RetentionService();
const legalErasure = new LegalErasureService();

/**
 * GET /api/settings
 * Get all settings
 */
router.get('/', async (req, res) => {
    try {
        const [policies, erasureLogs] = await Promise.all([
            retentionService.getPolicies(),
            legalErasure.getErasureLogs()
        ]);

        res.json({
            success: true,
            data: {
                retention: policies,
                erasureLogs
            }
        });
    } catch (error) {
        res.status(500).json({ success: false, error: 'Failed to load settings' });
    }
});

/**
 * PUT /api/settings/retention/:table
 * Update a retention policy
 */
router.put('/retention/:table', async (req, res) => {
    try {
        const { retention_days, enabled } = req.body;
        await retentionService.updatePolicy(req.params.table, retention_days, enabled);

        res.json({ success: true, message: 'Retention policy updated' });
    } catch (error) {
        res.status(500).json({ success: false, error: 'Failed to update retention policy' });
    }
});

/**
 * POST /api/settings/retention/run
 * Run retention cleanup
 */
router.post('/retention/run', async (req, res) => {
    try {
        const result = await retentionService.runRetention();
        res.json({ success: true, data: result });
    } catch (error) {
        res.status(500).json({ success: false, error: 'Failed to run retention' });
    }
});

/**
 * POST /api/settings/delete-history
 * Delete my history (GDPR right to erasure)
 */
router.post('/delete-history', async (req, res) => {
    try {
        const { userId, reason } = req.body;
        const result = await retentionService.deleteMyHistory(userId || 'hassan', reason || 'User requested');

        res.json({ success: true, data: result });
    } catch (error) {
        res.status(500).json({ success: false, error: 'Failed to delete history' });
    }
});

export default router;