import ExcelJS from 'exceljs';
import { readFile, stat } from 'node:fs/promises';
import path from 'node:path';

const MAX_JSON_BYTES = 16 * 1024 * 1024;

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

function cellSnapshot(cell) {
  const value = cell.value;
  return {
    address: cell.address,
    text: cell.text,
    value: jsonSafe(value),
    formula: cell.formula ?? (value && typeof value === 'object' ? value.formula ?? null : null),
    result: value && typeof value === 'object' ? jsonSafe(value.result ?? null) : null,
    numFmt: cell.numFmt ?? '',
    type: String(cell.type ?? ''),
    hyperlink: typeof cell.hyperlink === 'string' ? cell.hyperlink : null,
  };
}

function safeSheetName(name, index) {
  const text = String(name ?? `Sheet${index + 1}`).replace(/[\\/*?:\[\]]/g, ' ').trim().slice(0, 31);
  return text || `Sheet${index + 1}`;
}

let raw = '';
for await (const chunk of process.stdin) raw += chunk;
if (Buffer.byteLength(raw) > MAX_JSON_BYTES) throw new Error('request exceeds 16 MiB');
const request = JSON.parse(raw || '{}');

if (request.mode === 'create') {
  const workbook = new ExcelJS.Workbook();
  workbook.creator = String(request.creator ?? 'OKTIMAS').slice(0, 255);
  workbook.lastModifiedBy = 'OKTIMAS';
  workbook.created = new Date();
  workbook.modified = new Date();
  workbook.title = String(request.title ?? '').slice(0, 255);
  workbook.subject = String(request.subject ?? '').slice(0, 255);
  workbook.company = String(request.company ?? '').slice(0, 255);
  const sheets = Array.isArray(request.sheets) ? request.sheets : [];
  if (sheets.length < 1 || sheets.length > 100) throw new Error('sheets must contain 1..100 sheets');
  const usedNames = new Set();
  sheets.forEach((sheet, index) => {
    let name = safeSheetName(sheet?.name, index);
    let suffix = 1;
    while (usedNames.has(name.toLocaleLowerCase())) name = `${name.slice(0, 27)} ${suffix++}`.slice(0, 31);
    usedNames.add(name.toLocaleLowerCase());
    const worksheet = workbook.addWorksheet(name);
    const rows = Array.isArray(sheet?.rows) ? sheet.rows : [];
    if (rows.length > 100000) throw new Error(`${name}: too many rows`);
    rows.forEach((row, rowIndex) => {
      if (!Array.isArray(row)) throw new Error(`${name}: row ${rowIndex + 1} must be an array`);
      if (row.length > 16384) throw new Error(`${name}: too many columns`);
      worksheet.addRow(row);
    });
    const columns = Array.isArray(sheet?.columns) ? sheet.columns : [];
    columns.forEach((column, columnIndex) => {
      if (!column || typeof column !== 'object') return;
      const target = worksheet.getColumn(columnIndex + 1);
      if (typeof column.width === 'number' && Number.isFinite(column.width)) target.width = Math.max(0, Math.min(column.width, 255));
      if (typeof column.numFmt === 'string') target.numFmt = column.numFmt;
      if (typeof column.header === 'string') target.values = [column.header, ...target.values.slice(1)];
    });
    if (Array.isArray(sheet?.numberFormats)) {
      sheet.numberFormats.forEach((format) => {
        if (!format || typeof format.cell !== 'string' || typeof format.format !== 'string') return;
        worksheet.getCell(format.cell).numFmt = format.format;
      });
    }
    if (sheet?.freezeHeader) worksheet.views = [{ state: 'frozen', ySplit: 1 }];
    if (sheet?.autoFilter && rows.length && rows[0].length) worksheet.autoFilter = { from: { row: 1, column: 1 }, to: { row: rows.length, column: rows[0].length } };
    if (sheet?.headerStyle && rows.length) {
      worksheet.getRow(1).font = { bold: true };
      worksheet.getRow(1).fill = { type: 'pattern', pattern: 'solid', fgColor: { argb: 'FFEDE9FE' } };
    }
  });
  const buffer = await workbook.xlsx.writeBuffer();
  process.stdout.write(JSON.stringify({ base64: Buffer.from(buffer).toString('base64') }));
} else if (request.mode === 'read') {
  const source = path.resolve(String(request.source_path ?? ''));
  const extension = path.extname(source).toLowerCase();
  if (!['.xlsx', '.xlsm', '.csv'].includes(extension)) throw new Error('source must be .xlsx, .xlsm, or .csv; macros are not executed');
  const info = await stat(source);
  if (!info.isFile()) throw new Error('source is not a file');
  if (info.size > Number(request.max_file_mb ?? 100) * 1024 * 1024) throw new Error('source exceeds max_file_mb');
  const workbook = new ExcelJS.Workbook();
  if (extension === '.csv') await workbook.csv.readFile(source);
  else await workbook.xlsx.readFile(source);
  const maxSheets = Math.max(1, Math.min(Number(request.max_sheets ?? 50), 100));
  const maxRows = Math.max(1, Math.min(Number(request.max_rows ?? 1000), 100000));
  const maxCols = Math.max(1, Math.min(Number(request.max_cols ?? 100), 16384));
  const maxCells = Math.max(1, Math.min(Number(request.max_cells ?? 100000), 1000000));
  let emitted = 0;
  let truncated = workbook.worksheets.length > maxSheets;
  const sheets = workbook.worksheets.slice(0, maxSheets).map((worksheet) => {
    const rows = [];
    const limitRows = Math.min(worksheet.rowCount, maxRows);
    for (let rowNumber = 1; rowNumber <= limitRows && emitted < maxCells; rowNumber += 1) {
      const row = worksheet.getRow(rowNumber);
      const cells = [];
      const limitCols = Math.min(worksheet.columnCount, maxCols);
      for (let columnNumber = 1; columnNumber <= limitCols && emitted < maxCells; columnNumber += 1) {
        cells.push(cellSnapshot(worksheet.getCell(rowNumber, columnNumber)));
        emitted += 1;
      }
      rows.push({ row: rowNumber, cells });
    }
    const sheetTruncated = worksheet.rowCount > maxRows || worksheet.columnCount > maxCols || emitted >= maxCells;
    truncated = truncated || sheetTruncated;
    return {
      name: worksheet.name,
      rowCount: worksheet.rowCount,
      columnCount: worksheet.columnCount,
      rows,
      truncated: sheetTruncated,
    };
  });
  process.stdout.write(JSON.stringify({ sheets, truncated, cellsEmitted: emitted, macrosExecuted: false }));
} else {
  throw new Error('mode must be create or read');
}
