import shutil
REPO='https://github.com/pimalaya/himalaya'; LICENSE='Apache-2.0 OR MIT'; UPSTREAM_COMMIT='4a408ddc8f6c53de2b8412d679d7613b908ad4af'
def info():return {'number':137,'name':'Himalaya','repo':REPO,'license':LICENSE,'upstream_commit':UPSTREAM_COMMIT,'native_tools':['repo137_himalaya_info'],'executable_available':shutil.which('himalaya') is not None,'service':'IMAP/SMTP account required','no_implicit_start':True,'no_send_without_approval':True,'runtime_status':'not run; binary not bundled'}
def tool_info():return info()
