REPO='https://github.com/CISOfy/lynis';LICENSE='GPL-3.0-only';UPSTREAM_COMMIT='a9527dc768f447bce71205fa3f2b0f78492844c0'
def info():return {'number':78,'name':'Lynis','repo':REPO,'license':LICENSE,'upstream_commit':UPSTREAM_COMMIT,'native_tools':['repo78_lynis_info'],'no_implicit_scan':True,'no_system_changes':True,'no_hardening':True,'explicit_scan_required':True,'runtime_status':'not run'}
def tool_info():return info()
