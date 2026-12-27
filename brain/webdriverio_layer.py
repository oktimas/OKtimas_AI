"""WebdriverIO adapter layer v1.0
Source repo: https://github.com/webdriverio/webdriverio (MIT).
No upstream source code copied; OKTIMAS adapter/helper.
Extends existing webdriverio_integration bridge if present.
Commands: wdio check|info|template <url>|plan <url>|audit [n]
"""
from __future__ import annotations
import json, os, shutil
from pathlib import Path
VERSION="1.0.0-oktimas-adapter"; SOURCE="https://github.com/webdriverio/webdriverio"; LICENSE="MIT"
_DATA=Path(__file__).resolve().parent/"data"; _AUDIT=_DATA/"webdriverio_audit.jsonl"
_USAGE="wdio: check | info | template <url> | plan <url> | audit [n]"
def audit_path(): return Path(os.environ.get("OKTIMAS_WDIO_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("wdio",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass
def info(): return {"ok":True,"name":"WebdriverIO","source":SOURCE,"license":LICENSE,"summary":"Next-gen browser/mobile automation test framework for Node.js.","install":"npm init wdio@latest"}
def template(url="https://example.com"):
    url=(url or "https://example.com").strip()
    spec=f"""describe('example', () => {{
  it('should open page', async () => {{
    await browser.url({url!r});
    await expect(browser).toHaveTitle(expect.stringContaining('Example'));
  }});
}});
"""
    _audit("template",{"url":url}); return {"ok":True,"url":url,"spec":spec}
def plan(url="https://example.com"):
    return {"ok":True,"url":url,"steps":["npm init wdio@latest","configure runner/capabilities","run npx wdio run wdio.conf.js"],"note":"Manual/explicit execution only."}
def check_view():
    npx=shutil.which("npx") or shutil.which("npx.cmd"); wdio=shutil.which("wdio") or shutil.which("wdio.cmd")
    return f"WEBDRIVERIO LAYER v{VERSION} — {SOURCE} ({LICENSE}) | npx={'yes' if npx else 'no'} wdio={'yes' if wdio else 'no'}"
def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "wdio audit khali hai."
    return "wdio audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)
def handle_wdio_command(text, raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower() not in ("wdio","webdriverio"): return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": return check_view()
    if sub=="info": return json.dumps(info(), indent=2, ensure_ascii=False)
    if sub=="template": return template(rest or "https://example.com")["spec"]
    if sub=="plan": return json.dumps(plan(rest or "https://example.com"), indent=2, ensure_ascii=False)
    if sub=="audit":
        try:n=int(rest.split()[0])
        except Exception:n=20
        return audit_view(n)
    return f"❌ {_USAGE}"
def tool_wdio(op="check", url="https://example.com"):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="info": return json.dumps(info(), ensure_ascii=False)
        if op=="template": return json.dumps(template(url), ensure_ascii=False)
        if op=="plan": return json.dumps(plan(url), ensure_ascii=False)
        if op=="audit": return audit_view(20)
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ wdio error: {e}"
