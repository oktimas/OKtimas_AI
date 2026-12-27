import React from 'react';
import { renderToBuffer } from '@react-pdf/renderer';
import * as P from '@react-pdf/primitives';

const COMPONENTS = Object.freeze({
  Document: P.Document,
  Page: P.Page,
  View: P.View,
  Text: P.Text,
  Link: P.Link,
  Note: P.Note,
  Image: P.Image,
  ImageBackground: P.ImageBackground,
  Canvas: P.Canvas,
  Svg: P.Svg,
  Path: P.Path,
  Circle: P.Circle,
  Ellipse: P.Ellipse,
  Line: P.Line,
  Polygon: P.Polygon,
  Polyline: P.Polyline,
  Rect: P.Rect,
  G: P.G,
  Defs: P.Defs,
  ClipPath: P.ClipPath,
  LinearGradient: P.LinearGradient,
  RadialGradient: P.RadialGradient,
  Stop: P.Stop,
  Tspan: P.Tspan,
  Marker: P.Marker,
  FieldSet: P.FieldSet,
  TextInput: P.TextInput,
  Select: P.Select,
  Checkbox: P.Checkbox,
  List: P.List,
});

function assertJson(value, path = '$') {
  if (value === null || typeof value === 'string' || typeof value === 'boolean') return;
  if (typeof value === 'number') {
    if (!Number.isFinite(value)) throw new Error(`${path}: non-finite number is not allowed`);
    return;
  }
  if (Array.isArray(value)) {
    value.forEach((item, index) => assertJson(item, `${path}[${index}]`));
    return;
  }
  if (typeof value === 'object') {
    for (const [key, item] of Object.entries(value)) {
      if (key === '__proto__' || key === 'prototype' || key === 'constructor') {
        throw new Error(`${path}: unsafe key ${key}`);
      }
      if (typeof item === 'function') throw new Error(`${path}.${key}: functions are not allowed`);
      assertJson(item, `${path}.${key}`);
    }
    return;
  }
  throw new Error(`${path}: ${typeof value} is not JSON`);
}

function elementFromJson(node, path = '$') {
  assertJson(node, path);
  if (typeof node === 'string' || typeof node === 'number') return String(node);
  if (node === null || typeof node === 'boolean') return null;
  if (Array.isArray(node)) return node.map((item, index) => elementFromJson(item, `${path}[${index}]`));

  if (typeof node.type !== 'string' || !Object.hasOwn(COMPONENTS, node.type)) {
    throw new Error(`${path}.type: unsupported react-pdf component ${String(node.type)}`);
  }
  const props = { ...(node.props ?? {}) };
  delete props.children;
  delete props.render;
  delete props.layout;
  const children = Object.hasOwn(node, 'children') ? node.children : node.props?.children;
  const childArray = Array.isArray(children) ? children : children === undefined ? [] : [children];
  return React.createElement(
    COMPONENTS[node.type],
    props,
    ...childArray.map((child, index) => elementFromJson(child, `${path}.children[${index}]`)),
  );
}

let raw = '';
for await (const chunk of process.stdin) raw += chunk;
const request = JSON.parse(raw || '{}');
assertJson(request);
if (!request.document || request.document.type !== 'Document') {
  throw new Error('request.document must be a Document element');
}
const document = elementFromJson(request.document);
const pdfBytes = await renderToBuffer(document);
process.stdout.write(pdfBytes.toString('base64'));
