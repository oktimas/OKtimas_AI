#!/usr/bin/env node
/**
 * Applies db/migrations/*.sql in name order, once each.
 *
 * Usage (from frontend/): node --env-file=.env scripts/db-migrate.mjs
 * or: npm run db:migrate
 *
 * No DROP / TRUNCATE / reset: migrations only add or extend objects.
 */

import { readdir, readFile } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import pg from 'pg';

const { Pool } = pg;
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const migrationsDir = path.join(root, 'db', 'migrations');

const connectionString = process.env.DATABASE_URL;

if (!connectionString) {
  console.error('DATABASE_URL is not set. Add it to frontend/.env (see .env.example).');
  process.exit(1);
}

const files = (await readdir(migrationsDir))
  .filter((name) => name.endsWith('.sql'))
  .sort();

const pool = new Pool({ connectionString, max: 1 });
const client = await pool.connect();

try {
  await client.query(
    'CREATE TABLE IF NOT EXISTS schema_migrations (name TEXT PRIMARY KEY, applied_at TIMESTAMPTZ NOT NULL DEFAULT NOW())'
  );

  const { rows } = await client.query('SELECT name FROM schema_migrations');
  const applied = new Set(rows.map((row) => row.name));
  let appliedNow = 0;

  for (const file of files) {
    if (applied.has(file)) {
      console.log(`skip ${file} (already applied)`);
      continue;
    }

    const sql = await readFile(path.join(migrationsDir, file), 'utf8');

    await client.query('BEGIN');
    try {
      await client.query(sql);
      await client.query('INSERT INTO schema_migrations (name) VALUES ($1)', [file]);
      await client.query('COMMIT');
      appliedNow += 1;
      console.log(`applied ${file}`);
    } catch (error) {
      await client.query('ROLLBACK');
      throw new Error(`${file} failed: ${error instanceof Error ? error.message : String(error)}`);
    }
  }

  console.log(`${appliedNow} migration(s) applied, ${applied.size} already applied`);
} finally {
  client.release();
  await pool.end();
}