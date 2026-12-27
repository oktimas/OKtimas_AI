"""Read-only osquery adapter; no arbitrary shell."""
import re,shutil,subprocess
REPO='https://github.com/osquery/osquery';LICENSE='Apache-2.0 OR GPL-2.0-only';UPSTREAM_COMMIT='257740350592e9ff6943573410761c84e0027e70'
def info():return {'number':79,'name':'osquery','repo':REPO,'license':LICENSE,'upstream_commit':UPSTREAM_COMMIT,'native_tools':['repo79_osquery_query','repo79_osquery_info'],'executable_available':shutil.which('osqueryi') is not None,'read_only':True,'no_extensions':True,'runtime_status':'not run'}
def query_osquery(sql,*,timeout_seconds=15,max_output_bytes=1024*1024):
 s=sql.strip();body=s[:-1].strip() if s.endswith(';') else s
 if not re.match(r'^(SELECT|WITH)\b',body,re.I) or ';' in body or re.search(r'\b(ATTACH|PRAGMA|INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|REPLACE|VACUUM|LOAD_EXTENSION)\b',body,re.I):raise ValueError('read-only single SELECT/WITH query required')
 exe=shutil.which('osqueryi')
 if not exe:raise RuntimeError('osqueryi not installed')
 p=subprocess.run([exe,'--json','--disable-extensions',body],capture_output=True,timeout=max(1,min(int(timeout_seconds),120)),check=False,shell=False);out=p.stdout[:max(1,min(int(max_output_bytes),16*1024*1024))]
 if p.returncode!=0:raise RuntimeError(p.stderr.decode('utf-8','replace')[-4000:])
 return {'ok':True,'json':out.decode('utf-8','replace'),'truncated':len(p.stdout)>len(out)}
def tool_query(sql,timeout_seconds=15,max_output_bytes=1024*1024):
 try:return query_osquery(sql,timeout_seconds=timeout_seconds,max_output_bytes=max_output_bytes)
 except Exception as e:return {'ok':False,'error':str(e)}
def tool_info():return info()
