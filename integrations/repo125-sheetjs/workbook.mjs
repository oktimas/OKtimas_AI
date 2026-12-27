import * as XLSX from 'xlsx';
import fs from 'node:fs';
import { stat } from 'node:fs/promises';
import path from 'node:path';

XLSX.set_fs(fs);

function jsonSafe(value, seen = new WeakSet()) {
  if (value === null || value === undefined) return value ?? null;
  if (value instanceof Date) return value.toISOString();
  if (typeof value === 'number') return Number.isFinite(value) ? value : String(value);
  if (typeof value === 'string' || typeof value === 'boolean') return value;
  if (typeof value === 'bigint') return value.toString();
  if (typeof value !== 'object') return String(value);
  if (seen.has(value)) return '[circular]';
  seen.add(value);
  if (Array.isArray(value)) return value.map((item) => jsonSafe(item, seen));
  const out = {};
  for (const [key, item] of Object.entries(value)) {
    if (key === '__proto__' || key === 'prototype' || key === 'constructor') continue;
    out[key] = jsonSafe(item, seen);
  }
  return out;
}

let raw = '';
for await (const chunk of process.stdin) raw += chunk;
if (Buffer.byteLength(raw) > 16 * 1024 * 1024) throw new Error('request exceeds 16 MiB');
const request = JSON.parse(raw || '{}');

if (request.mode === 'read') {
  const source = path.resolve(String(request.source_path ?? ''));
  const info = await stat(source);
  if (!info.isFile()) throw new Error('source is not a file');
  if (info.size > Number(request.max_file_mb ?? 100) * 1024 * 1024) throw new Error('source exceeds max_file_mb');
  const workbook = XLSX.readFile(source, {
    cellDates: true,
    cellFormula: true,
    cellText: true,
    cellStyles: false,
    sheetStubs: false,
    bookDeps: false,
    bookFiles: false,
    bookProps: false,
    bookVBA: false,
    raw: false,
  });
  const maxSheets = Math.max(1, Math.min(Number(request.max_sheets ?? 50), 100));
  const maxRows = Math.max(1, Math.min(Number(request.max_rows ?? 1000), 100000));
  const maxCols = Math.max(1, Math.min(Number(request.max_cols ?? 100), 16384));
  let truncated = workbook.SheetNames.length > maxSheets;
  const sheets = workbook.SheetNames.slice(0, maxSheets).map((name) => {
    const sheet = workbook.Sheets[name] || {};
    const fullRange = sheet['!ref'] ? XLSX.utils.decode_range(sheet['!ref']) : { s: { r: 0, c: 0 }, e: { r: 0, c: 0 } };
    const limitedEndRow = Math.min(fullRange.e.r, fullRange.s.r + maxRows - 1);
    const limitedEndCol = Math.min(fullRange.e.c, fullRange.s.c + maxCols - 1);
    const sheetTruncated = fullRange.e.r > limitedEndRow || fullRange.e.c > limitedEndCol;
    truncated = truncated || sheetTruncated;
    const limitedRange = { s: fullRange.s, e: { r: limitedEndRow, c: limitedEndCol } };
    sheet['!ref'] = XLSX.utils.encode_range(limitedRange);
    const rows = XLSX.utils.sheet_to_json(sheet, { header: 1, raw: true, defval: null, blankrows: false, range: limitedRange });
    return jsonSafe({
      name,
      range: XLSX.utils.encode_range(fullRange),
      emittedRange: XLSX.utils.encode_range(limitedRange),
      rows,
      truncated: sheetTruncated,
      merges: sheet['!merges'] ?? [],
      columns: sheet['!cols'] ?? [],
      rowMetadata: sheet['!rows'] ?? [],
      hidden: sheet['!hidden'] ?? null,
    });
  });
  process.stdout.write(JSON.stringify({ sheets, truncated, macrosExecuted: false, formulasCalculated: false, workbookProps: jsonSafe(workbook.Props ?? {}) }));
} else if (request.mode === 'create') {
  const workbook = XLSX.utils.book_new();
  const sheets = Array.isArray(request.sheets) ? request.sheets : [];
  if (sheets.length < 1 || sheets.length > 100) throw new Error('sheets must contain 1..100 sheets');
  const used = new Set();
  sheets.forEach((sheet, index) => {
    const rows = Array.isArray(sheet?.rows) ? sheet.rows : [];
    if (rows.length > 100000) throw new Error('too many rows');
    const worksheet = XLSX.utils.aoa_to_sheet(rows);
    let name = String(sheet?.name ?? `Sheet${index + 1}`).replace(/[\\/*?:\[\]]/g, ' ').trim().slice(0, 31) || `Sheet${index + 1}`;
    let suffix = 1;
    while (used.has(name.toLocaleLowerCase())) name = `${name.slice(0, 27)} ${suffix++}`.slice(0, 31);
    used.add(name.toLocaleLowerCase());
    XLSX.utils.book_append_sheet(workbook, worksheet, name);
  });
  const base64 = XLSX.write(workbook, { type: 'base64', bookType: 'xlsx', compression: true, bookSST: false });
  process.stdout.write(JSON.stringify({ base64 }));
} else {
  throw new Error('mode must be read or create');
}
