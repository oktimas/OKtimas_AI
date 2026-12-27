"""Postal API adapter repo #133; reuses OKTIMAS Postal adapter identity."""
from __future__ import annotations
import urllib.error, urllib.parse, urllib.request
REPO='https://github.com/postalserver/postal'; LICENSE='MIT'; UPSTREAM_COMMIT='7cd8bf8f2def2bca6cb857b41cb5ec39cd855dfc'
ROOT=__import__('pathlib').Path(__file__).resolve().parent.parent/'integrations'/'repo133-postal'
def info(): return {'number':133,'name':'Postal','repo':REPO,'license':LICENSE,'upstream_commit':UPSTREAM_COMMIT,'existing_reuse':'brain.postal_integration','native_tools':['repo133_postal_request','repo133_postal_info'],'no_external_data':'caller chooses; no implicit sending','runtime_status':'adapter only; upstream service not live-tested'}
def request_postal(base_url,method,path='/',*,body=None,content_type='application/json',token=None,allow_remote=False,timeout_seconds=15,max_response_bytes=1024*1024):
 p=urllib.parse.urlsplit(base_url); host=(p.hostname or '').lower(); local=host in {'127.0.0.1','localhost','::1'}
 if p.scheme not in {'http','https'} or p.username or p.password or p.query or p.fragment: raise ValueError('invalid base_url')
 if not local and not allow_remote: raise ValueError('remote Postal requires allow_remote=true')
 if not local and p.scheme!='https': raise ValueError('remote Postal requires HTTPS')
 if not host: raise ValueError('host required')
 method=method.upper()
 if method not in {'GET','POST','PUT','PATCH','DELETE'}: raise ValueError('method not allowed')
 if not path.startswith('/') or path.startswith('//') or '..' in path or '\\' in path or '?' in path or '#' in path: raise ValueError('invalid path')
 payload=body.encode() if isinstance(body,str) else body
 if payload is not None and not isinstance(payload,bytes): raise TypeError('body must be string/bytes/null')
 headers={'Content-Type':content_type}
 if token: headers['Authorization']='Bearer '+token
 url=base_url.rstrip('/')+path; req=urllib.request.Request(url,data=payload,headers=headers,method=method); limit=max(1,min(int(max_response_bytes),16*1024*1024))
 try:
  with urllib.request.urlopen(req,timeout=max(1,min(int(timeout_seconds),120))) as r: status=r.status; data=r.read(limit+1); ctype=r.headers.get('Content-Type','')
 except urllib.error.HTTPError as e:
  with e: status=e.code; data=e.read(limit+1); ctype=e.headers.get('Content-Type','')
 return {'ok':200<=status<300,'status':status,'body':data[:limit].decode('utf-8','replace'),'content_type':ctype,'truncated':len(data)>limit,'url':url}
def tool_request(**kwargs):
 try:return request_postal(**kwargs)
 except Exception as e:return {'ok':False,'error':str(e)}
def tool_info():return info()
