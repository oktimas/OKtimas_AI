"""Safe read-only imap-tools adapter repo #139."""
import base64, importlib.util
REPO='https://github.com/ikvk/imap_tools'; PACKAGE_VERSION='1.16.0'; LICENSE='Apache-2.0'; UPSTREAM_COMMIT='134a170cfdce04d52543c54437a05621cfbb3dd4'
def info():return {'number':139,'name':'imap-tools','repo':REPO,'package_version':PACKAGE_VERSION,'license':LICENSE,'upstream_commit':UPSTREAM_COMMIT,'package_available':importlib.util.find_spec('imap_tools') is not None,'native_tools':['repo139_imap_tools_read','repo139_imap_tools_info'],'read_only':True,'mark_seen':False,'no_secret_output':True}
def read_messages(host,*,folder='INBOX',criteria='ALL',username='',password='',port=993,ssl=True,timeout_seconds=30,max_messages=50,max_message_bytes=1024*1024):
 from imap_tools import MailBox,MailBoxUnencrypted
 mailbox_class=MailBox if ssl else MailBoxUnencrypted;max_messages=max(1,min(int(max_messages),1000));max_message_bytes=max(1,min(int(max_message_bytes),16*1024*1024));out=[]
 with mailbox_class(host,port=port,timeout=max(1,min(int(timeout_seconds),120))) as box:
  box.login(username,password,initial_folder=folder,readonly=True)
  for msg in box.fetch(criteria=criteria,limit=max_messages,mark_seen=False,reverse=True,bulk=True):
   raw=msg.obj.as_bytes()[:max_message_bytes];out.append({'uid':msg.uid,'subject':msg.subject,'from':msg.from_,'to':list(msg.to),'date':msg.date.isoformat(),'raw_base64':base64.b64encode(raw).decode(),'truncated':len(msg.obj.as_bytes())>max_message_bytes})
 return {'ok':True,'messages':out,'read_only':True,'mark_seen':False}
def tool_read(**kwargs):
 try:return read_messages(**kwargs)
 except Exception as e:return {'ok':False,'error':str(e)}
def tool_info():return info()
