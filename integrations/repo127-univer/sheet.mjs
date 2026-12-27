import { Univer, UniverInstanceType } from '@univerjs/core';
import { UniverSheetsPlugin } from '@univerjs/sheets';

const MAX_REQUEST = 16 * 1024 * 1024;

function assertSafeJson(value, path = '$', seen = new WeakSet()) {
  if (value === null || typeof value === 'string' || typeof value === 'boolean') return;
  if (typeof value === 'number') { if (!Number.isFinite(value)) throw new Error(`${path}: non-finite number`); return; }
  if (typeof value !== 'object') throw new Error(`${path}: ${typeof value} is not JSON`);
  if (seen.has(value)) throw new Error(`${path}: circular reference`);
  seen.add(value);
  for (const [key, item] of Object.entries(value)) {
    if (key === '__proto__' || key === 'prototype' || key === 'constructor') throw new Error(`${path}: unsafe key ${key}`);
    assertSafeJson(item, `${path}.${key}`, seen);
  }
}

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
  const output = {};
  for (const [key, item] of Object.entries(value)) {
    if (key === '__proto__' || key === 'prototype' || key === 'constructor') continue;
    output[key] = jsonSafe(item, seen);
  }
  return output;
}

let raw = '';
for await (const chunk of process.stdin) raw += chunk;
if (Buffer.byteLength(raw) > MAX_REQUEST) throw new Error('request exceeds 16 MiB');
const request = JSON.parse(raw || '{}');
assertSafeJson(request);
const sheets = Array.isArray(request.sheets) ? request.sheets : [];
if (sheets.length < 1 || sheets.length > 100) throw new Error('sheets must contain 1..100 sheets');
const sheetOrder = [];
const sheetMap = {};
for (let index = 0; index < sheets.length; index += 1) {
  const sheet = sheets[index] ?? {};
  const id = String(sheet.id ?? `sheet-${index + 1}`).replace(/[^A-Za-z0-9_-]/g, '-').slice(0, 100) || `sheet-${index + 1}`;
  if (sheetOrder.includes(id)) throw new Error(`duplicate sheet id ${id}`);
  const name = String(sheet.name ?? `Sheet${index + 1}`).slice(0, 100);
  const rows = Array.isArray(sheet.rows) ? sheet.rows : [];
  if (rows.length > 100000) throw new Error(`${name}: too many rows`);
  const cellData = {};
  rows.forEach((row, rowIndex) => {
    if (!Array.isArray(row)) throw new Error(`${name}: row ${rowIndex + 1} must be an array`);
    if (row.length > 16384) throw new Error(`${name}: too many columns`);
    row.forEach((value, columnIndex) => {
      if (value === null || value === undefined) return;
      cellData[rowIndex] ??= {};
      cellData[rowIndex][columnIndex] = typeof value === 'object' ? value : { v: value };
    });
  });
  const providedCellData = sheet.cellData && typeof sheet.cellData === 'object' ? sheet.cellData : {};
  for (const [row, columns] of Object.entries(providedCellData)) {
    cellData[row] ??= {};
    Object.assign(cellData[row], columns ?? {});
  }
  sheetOrder.push(id);
  sheetMap[id] = {
    id,
    name,
    cellData,
    rowCount: Number.isInteger(sheet.rowCount) ? Math.max(1, Math.min(sheet.rowCount, 1000000)) : Math.max(1, rows.length + 100),
    columnCount: Number.isInteger(sheet.columnCount) ? Math.max(1, Math.min(sheet.columnCount, 16384)) : Math.max(1, rows.reduce((n, row) => Math.max(n, row.length), 0) + 10, 10),
  };
}

const univer = new Univer();
univer.registerPlugin(UniverSheetsPlugin);
try {
  const unit = univer.createUnit(UniverInstanceType.UNIVER_SHEET, {
    id: String(request.id ?? 'oktimas-workbook').slice(0, 100),
    name: String(request.name ?? 'OKTIMAS').slice(0, 255),
    appVersion: '1.7.0-alpha.0',
    locale: 'enUS',
    styles: {},
    sheetOrder,
    sheets: sheetMap,
  });
  const snapshot = jsonSafe(unit.save());
  process.stdout.write(JSON.stringify({ snapshot, runtime: '@univerjs/core@1.7.0-alpha.0 + @univerjs/sheets@1.7.0-alpha.0', macrosExecuted: false }));
} finally {
  univer.dispose();
}
