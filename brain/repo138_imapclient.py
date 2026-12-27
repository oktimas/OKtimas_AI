"""Safe read-only IMAPClient 4.3.0 adapter (repo #138)."""
from __future__ import annotations
import base64, importlib.util
from pathlib import Path
REPO='https://github.com/mjs/imapclient'; PACKAGE_VERSION='4.3.0'; LICENSE='BSD-3-Clause'; UPSTREAM_COMMIT='8ef261b7565f5bd09011658b154737bc504f9e6d'; ROOT=Path(__file__).resolve().parent.parent/'integrations'/'repo138-imapclient'
def info():return {'number':138,'name':'IMAPClient','repo':REPO,'package_version':PACKAGE_VERSION,'license':LICENSE,'upstream_commit':UPSTREAM_COMMIT,'native_tools':['repo138_imapclient_list','repo138_imapclient_read','repo138_imapclient_info'],'package_available':importlib.util.find_spec('imapclient') is not None,'read_only':True,'no_secret_output':True}
def _connect(host,port,username,password,ssl,starttls,timeout_seconds):
 from imapclient import IMAPClient
 client=IMAPClient(host,port=port,ssl=ssl,timeout=max(1,min(int(timeout_seconds),120)))
 if starttls:client.starttls()
 client.login(username,password);return client
def list_folders(host,*,port=None,username='',password='',ssl=True,starttls=False,timeout_seconds=30):
 c=_connect(host,port,username,password,ssl,starttls,timeout_seconds)
 try:return [{'flags':list(flags),'delimiter':delimiter.decode() if isinstance(delimiter,bytes) else delimiter,'name':name.decode() if isinstance(name,bytes) else name} for flags,delimiter,name in c.list_folders()]
 finally:c.logout()
def read_messages(host,*,folder='INBOX',criteria='ALL',port=None,username='',password='',ssl=True,starttls=False,timeout_seconds=30,max_messages=50,max_message_bytes=1024*1024):
 c=_connect(host,port,username,password,ssl,starttls,timeout_seconds)
 try:
  selected=c.select_folder(folder,readonly=True);uids=sorted(c.search(criteria));uids=uids[-max(1,min(int(max_messages),1000)):];data=c.fetch(uids,['RFC822','FLAGS','INTERNALDATE']);limit=max(1,min(int(max_message_bytes),16*1024*1024));out=[]
  for uid in uids:
   item=data.get(uid,{});raw=item.get(b'RFC822',b'');raw=raw[:limit];out.append({'uid':uid,'raw_base64':base64.b64encode(raw).decode(),'truncated':len(item.get(b'RFC822',b''))>limit,'flags':[x.decode() if isinstance(x,bytes) else str(x) for x in item.get(b'FLAGS',())],'internaldate':str(item.get(b'INTERNALDATE',''))})
  return {'folder':folder,'selected':{k.decode() if isinstance(k,bytes) else k:v for k,v in selected.items()},'messages':out,'read_only':True}
 finally:c.logout()
def tool_list(**kwargs):
 try:return {'ok':True,'folders':list_folders(**kwargs)}
 except Exception as e:return {'ok':False,'error':str(e)}
def tool_read(**kwargs):
 try:return {'ok':True,**read_messages(**kwargs)}
 except Exception as e:return {'ok':False,'error':str(e)}
def tool_info():return info()
