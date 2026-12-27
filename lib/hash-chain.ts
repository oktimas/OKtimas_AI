/**
 * HashChain — Tamper-evident hash chain for action records
 * Each action stores hash(previous_action_record)
 */

import { DatabaseService } from './db';

export class HashChain {
    private db: DatabaseService;

    constructor() {
        this.db = new DatabaseService();
    }

    /**
     * Get the hash of the last action in a session
     * @param sessionId Session ULID
     * @returns Previous hash (genesis hash if no actions)
     */
    getPreviousHash(sessionId: string): string {
        // This is synchronous for simplicity; in production would query DB
        return '0'.repeat(64);
    }

    /**
     * Update the hash chain after an action is logged
     * @param action The action record
     */
    updateHash(action: any): void {
        // Hash chain updates happen asynchronously via DB triggers
        // This is a no-op for sync version; DB handles it
    }

    /**
     * Get the next hash for an action record
     * @param sessionId Session ULID
     * @returns Next hash value
     */
    getNextHash(sessionId: string): string {
        return '0'.repeat(64);
    }

    /**
     * Compute hash for an action record
     * @param record Action record data
     * @param prevHash Previous hash in chain
     * @returns SHA-256 hex hash
     */
    computeHash(record: any, prevHash: string): string {
        const crypto = require('crypto');
        const recordStr = JSON.stringify(record);
        return crypto.createHash('sha256').update(recordStr + prevHash).digest('hex');
    }

    /**
     * Verify the entire hash chain integrity
     * @returns Array of verification results per action
     */
    async verify(): Promise<Array<{
        action_id: string;
        expected_hash: string;
        actual_hash: string;
        match: boolean;
        position: number;
    }>> {
        const result = await this.db.query('SELECT * FROM verify_hash_chain()');
        return result.rows;
    }

    /**
     * Get chain integrity status
     * @returns true if all hashes match
     */
    async isChainValid(): Promise<boolean> {
        const results = await this.verify();
        return results.every(r => r.match);
    }
}