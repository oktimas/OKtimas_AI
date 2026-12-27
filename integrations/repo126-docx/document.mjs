import {
  AlignmentType,
  BorderStyle,
  Document,
  HeadingLevel,
  Packer,
  PageOrientation,
  Paragraph,
  ShadingType,
  Table,
  TableCell,
  TableRow,
  TextRun,
  WidthType,
} from 'docx';

const MAX_REQUEST = 16 * 1024 * 1024;
const SAFE_TEXT = (value, max = 100000) => String(value ?? '').slice(0, max);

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

function textRuns(children, inherited = {}) {
  if (children === null || children === undefined) return [];
  const list = Array.isArray(children) ? children : [children];
  return list.map((child, index) => {
    if (typeof child === 'string' || typeof child === 'number') return new TextRun({ ...inherited, text: SAFE_TEXT(child) });
    if (!child || typeof child !== 'object') throw new Error(`children[${index}]: invalid run`);
    if (child.type === 'run') return new TextRun({
      ...inherited,
      text: SAFE_TEXT(child.text),
      bold: child.bold ?? inherited.bold,
      italics: child.italic ?? inherited.italics,
      underline: child.underline ? {} : undefined,
      strike: child.strike ?? inherited.strike,
      color: typeof child.color === 'string' ? child.color.replace(/^#/, '').slice(0, 8) : inherited.color,
      size: Number.isFinite(child.size) ? Math.max(1, Math.min(Number(child.size), 400)) : inherited.size,
      font: typeof child.font === 'string' ? child.font.slice(0, 128) : inherited.font,
      break: child.break ? 1 : undefined,
    });
    if (child.type === 'paragraph') return textRuns(child.children, inherited);
    return [new TextRun({ ...inherited, text: SAFE_TEXT(child.text ?? child) })];
  }).flat();
}

function makeParagraph(node) {
  if (typeof node === 'string') return new Paragraph(SAFE_TEXT(node));
  const runs = textRuns(node.children ?? node.text ?? '', {});
  const heading = {
    title: HeadingLevel.TITLE,
    1: HeadingLevel.HEADING_1,
    2: HeadingLevel.HEADING_2,
    3: HeadingLevel.HEADING_3,
    4: HeadingLevel.HEADING_4,
    5: HeadingLevel.HEADING_5,
    6: HeadingLevel.HEADING_6,
  }[node.heading];
  return new Paragraph({
    children: runs,
    heading,
    alignment: { left: AlignmentType.LEFT, center: AlignmentType.CENTER, right: AlignmentType.RIGHT, justify: AlignmentType.JUSTIFIED }[node.alignment],
    bullet: node.bullet ? { level: Math.max(0, Math.min(Number(node.level ?? 0), 8)) } : undefined,
    pageBreakBefore: Boolean(node.pageBreakBefore),
    spacing: node.spacing && typeof node.spacing === 'object' ? { before: node.spacing.before, after: node.spacing.after, line: node.spacing.line } : undefined,
  });
}

function makeCell(cell) {
  const node = typeof cell === 'string' || typeof cell === 'number' ? { children: [{ type: 'run', text: cell }] } : cell;
  const children = Array.isArray(node?.children) ? node.children : node?.text !== undefined ? [node.text] : [];
  const paragraphs = children.map((child) => typeof child === 'string' || typeof child === 'number' ? makeParagraph({ type: 'paragraph', text: child }) : makeParagraph(child));
  if (!paragraphs.length) paragraphs.push(new Paragraph(''));
  return new TableCell({
    children: paragraphs,
    shading: node?.shading ? { type: ShadingType.CLEAR, fill: String(node.shading).replace(/^#/, '').slice(0, 8) } : undefined,
    columnSpan: Number.isInteger(node?.columnSpan) ? Math.max(1, Math.min(node.columnSpan, 63)) : undefined,
    rowSpan: Number.isInteger(node?.rowSpan) ? Math.max(1, Math.min(node.rowSpan, 10000)) : undefined,
  });
}

function makeTable(node) {
  const rows = Array.isArray(node.rows) ? node.rows : [];
  if (!rows.length || rows.length > 10000) throw new Error('table.rows must contain 1..10000 rows');
  return new Table({
    rows: rows.map((row) => new TableRow({
      children: (Array.isArray(row) ? row : row.cells ?? []).map(makeCell),
      tableHeader: Boolean(!Array.isArray(row) && row.header),
    })),
    width: { size: 100, type: WidthType.PERCENTAGE },
    borders: node.borders === false ? {
      top: { style: BorderStyle.NONE }, bottom: { style: BorderStyle.NONE }, left: { style: BorderStyle.NONE }, right: { style: BorderStyle.NONE }, insideHorizontal: { style: BorderStyle.NONE }, insideVertical: { style: BorderStyle.NONE },
    } : undefined,
  });
}

let raw = '';
for await (const chunk of process.stdin) raw += chunk;
if (Buffer.byteLength(raw) > MAX_REQUEST) throw new Error('request exceeds 16 MiB');
const request = JSON.parse(raw || '{}');
assertSafeJson(request);
const sections = Array.isArray(request.sections) && request.sections.length ? request.sections : [{ children: [] }];
if (sections.length > 100) throw new Error('at most 100 sections are supported');
const doc = new Document({
  creator: SAFE_TEXT(request.creator ?? 'OKTIMAS', 255),
  title: SAFE_TEXT(request.title ?? '', 255),
  description: SAFE_TEXT(request.description ?? '', 1000),
  subject: SAFE_TEXT(request.subject ?? '', 255),
  keywords: SAFE_TEXT(request.keywords ?? '', 1000),
  styles: { default: { document: { run: { font: 'Arial', size: 22 } } } },
  sections: sections.map((section) => {
    const nodes = Array.isArray(section.children) ? section.children : [];
    if (nodes.length > 100000) throw new Error('section has too many children');
    return {
      properties: {
        page: {
          size: { orientation: section.orientation === 'landscape' ? PageOrientation.LANDSCAPE : PageOrientation.PORTRAIT },
          margin: { top: section.marginTop ?? 720, right: section.marginRight ?? 720, bottom: section.marginBottom ?? 720, left: section.marginLeft ?? 720 },
        },
      },
      children: nodes.map((node) => typeof node === 'string' ? makeParagraph(node) : node.type === 'table' ? makeTable(node) : makeParagraph(node)),
    };
  }),
});
const buffer = await Packer.toBuffer(doc);
process.stdout.write(JSON.stringify({ base64: buffer.toString('base64') }));
