"""Safe native MailHog HTTP API adapter (repo #132), localhost only."""
from __future__ import annotations
import shutil
import urllib.error
import urllib.parse
import urllib.request

REPO = "https://github.com/mailhog/MailHog"
PACKAGE_VERSION = "1.0.0"
LICENSE = "MIT"
UPSTREAM_COMMIT = "e6fa06877ef61ea82bbef234d94bdc75cca478d1"
ROOT = __import__("pathlib").Path(__file__).resolve().parent.parent / "integrations" / "repo132-mailhog"


def info():
    return {"number":132,"name":"MailHog","repo":REPO,"package_version":PACKAGE_VERSION,"license":LICENSE,"upstream_commit":UPSTREAM_COMMIT,"native_tools":["repo132_mailhog_request","repo132_mailhog_info"],"service_required":True,"local_only":True,"executable_available":shutil.which("MailHog") is not None,"no_external_relay_by_this_adapter":True,"runtime_status":"adapter only; upstream MailHog service not bundled or live-tested"}


def request_mailhog(base_url, method, path="/", *, body=None, content_type="application/json", timeout_seconds=15, max_response_bytes=1024*1024):
    parsed = urllib.parse.urlsplit(base_url)
    if parsed.scheme not in {"http","https"} or parsed.hostname not in {"127.0.0.1","localhost","::1"} or parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError("base_url must be loopback without credentials/query/fragment")
    method=method.upper()
    if method not in {"GET","POST","PUT","PATCH","DELETE"}: raise ValueError("method not allowed")
    if not path.startswith("/") or path.startswith("//") or ".." in path or "\\" in path or "#" in path: raise ValueError("invalid local API path")
    payload=body.encode() if isinstance(body,str) else body
    if payload is not None and not isinstance(payload,bytes): raise TypeError("body must be string/bytes/null")
    url=base_url.rstrip("/")+path
    req=urllib.request.Request(url,data=payload,headers={"Content-Type":content_type},method=method)
    limit=max(1,min(int(max_response_bytes),16*1024*1024))
    try:
        with urllib.request.urlopen(req,timeout=max(1,min(int(timeout_seconds),120))) as resp:
            status=resp.status; data=resp.read(limit+1); ctype=resp.headers.get("Content-Type","")
    except urllib.error.HTTPError as e:
        with e: status=e.code; data=e.read(limit+1); ctype=e.headers.get("Content-Type","")
    return {"ok":200<=status<300,"status":status,"body":data[:limit].decode("utf-8","replace"),"content_type":ctype,"truncated":len(data)>limit,"url":url}


def tool_request(**kwargs):
    try: return request_mailhog(**kwargs)
    except Exception as e: return {"ok":False,"error":str(e)}

def tool_info(): return info()
