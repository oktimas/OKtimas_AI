// Diagnose the 404 watermark box: what sets its height, and how it changes
// when the webfont swaps in.
import { spawn } from "node:child_process";
import fs from "node:fs";
import http from "node:http";
import os from "node:os";
import path from "node:path";

const CHROME = "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe";
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const root = "C:\\Users\\Ibm\\OneDrive\\Desktop\\Q";

const MIME = { ".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8",
  ".woff2": "font/woff2", ".js": "text/javascript", ".svg": "image/svg+xml" };

const server = http.createServer((req, res) => {
  const rel = decodeURIComponent(req.url.split("?")[0]);
  const file = path.join(root, rel === "/" ? "/index.html" : rel);
  if (!fs.existsSync(file)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { "content-type": MIME[path.extname(file)] || "application/octet-stream" });
  fs.createReadStream(file).pipe(res);
});
await new Promise((r) => server.listen(0, "127.0.0.1", r));
const port = server.address().port;

const dbg = 9900 + Math.floor(Math.random() * 90);
const profile = fs.mkdtempSync(path.join(os.tmpdir(), "qorvex-wm-"));
const proc = spawn(CHROME, ["--headless=new", "--disable-gpu", "--hide-scrollbars",
  `--remote-debugging-port=${dbg}`, `--user-data-dir=${profile}`, "about:blank"], { stdio: "ignore" });

const getJson = (p) => new Promise((res, rej) => {
  http.get({ host: "127.0.0.1", port: dbg, path: p }, (r) => {
    let b = ""; r.on("data", (c) => (b += c));
    r.on("end", () => { try { res(JSON.parse(b)); } catch (e) { rej(e); } });
  }).on("error", rej);
});

try {
  let targets = null;
  for (let i = 0; i < 100; i++) { try { targets = await getJson("/json/list"); if (targets?.length) break; } catch { /* poll */ } await sleep(200); }
  const page = targets.find((t) => t.type === "page");
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  let id = 0; const pending = new Map();
  ws.onmessage = (ev) => { const m = JSON.parse(ev.data); if (m.id && pending.has(m.id)) { pending.get(m.id)(m.result || m.error); pending.delete(m.id); } };
  const send = (method, params = {}) => new Promise((res) => { const i = ++id; pending.set(i, res); ws.send(JSON.stringify({ id: i, method, params })); });
  const ev = async (e) => { const r = await send("Runtime.evaluate", { expression: e, returnByValue: true }); return r?.result?.value; };

  await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
  await send("Page.enable"); await send("Runtime.enable");
  await send("Emulation.setDeviceMetricsOverride", { width: 1440, height: 900, deviceScaleFactor: 1, mobile: false });

  for (const p of ["404.html", "index.html"]) {
    await send("Page.navigate", { url: `http://127.0.0.1:${port}/${p}` });
    await sleep(300);
    // measure BEFORE fonts finish (fallback metrics)
    const early = await ev(`(() => {
      const w = document.querySelector('.hero-watermark');
      const cs = getComputedStyle(w); const r = w.getBoundingClientRect();
      return { h: Math.round(r.height), w: Math.round(r.width), top: Math.round(r.top),
               fs: cs.fontSize, lh: cs.lineHeight, ff: cs.fontFamily.split(',')[0],
               pos: cs.position, heroH: Math.round(document.querySelector('.hero').getBoundingClientRect().height),
               fontsReady: document.fonts.status };
    })()`);
    await sleep(2500);
    const late = await ev(`(() => {
      const w = document.querySelector('.hero-watermark');
      const cs = getComputedStyle(w); const r = w.getBoundingClientRect();
      return { h: Math.round(r.height), w: Math.round(r.width), top: Math.round(r.top),
               fs: cs.fontSize, lh: cs.lineHeight, ff: cs.fontFamily.split(',')[0],
               pos: cs.position, heroH: Math.round(document.querySelector('.hero').getBoundingClientRect().height),
               fontsReady: document.fonts.status };
    })()`);
    console.log(`--- ${p} ---`);
    console.log("  early:", JSON.stringify(early));
    console.log("  late :", JSON.stringify(late));
    console.log(`  delta: height ${late.h - early.h}, width ${late.w - early.w}, top ${late.top - early.top}, hero ${late.heroH - early.heroH}`);
  }
  ws.close();
} finally {
  try { proc.kill(); } catch { /* ignore */ }
  try { fs.rmSync(profile, { recursive: true, force: true }); } catch { /* ignore */ }
  server.close();
}