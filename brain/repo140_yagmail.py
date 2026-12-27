"""Approval-gated yagmail SMTP adapter repo #140."""
import importlib.util
REPO='https://github.com/kootenpv/yagmail'; PACKAGE_VERSION='0.16.0'; LICENSE='MIT'; UPSTREAM_COMMIT='4b61297e6ec2c32231254b2b32db73244c420e8c'
def info():return {'number':140,'name':'yagmail','repo':REPO,'package_version':PACKAGE_VERSION,'license':LICENSE,'upstream_commit':UPSTREAM_COMMIT,'package_available':importlib.util.find_spec('yagmail') is not None,'native_tools':['repo140_yagmail_send','repo140_yagmail_info'],'approval_required':True,'no_secret_output':True,'no_implicit_send':True,'no_keyring':True}
def send_approved(*,approved,user,password,host,to,subject,contents,port=587,smtp_ssl=False,smtp_starttls=True,attachments=None):
 if not approved:raise PermissionError('explicit approved=true required; no email sent')
 if not user or not password or not host or not to or not subject:raise ValueError('user/password/host/to/subject required')
 if isinstance(to,str):to=[to]
 if not isinstance(contents,(str,list,tuple)):raise TypeError('contents must be string/list')
 import yagmail
 kw={'user':user,'password':password,'host':host,'port':int(port),'smtp_ssl':bool(smtp_ssl),'smtp_starttls':bool(smtp_starttls)}
 mail=yagmail.SMTP(**kw)
 try:return mail.send(to=to,subject=subject,contents=contents,attachments=attachments or None)
 finally:mail.close()
def tool_send(**kwargs):
 try:return {'ok':True,'result':send_approved(**kwargs)}
 except Exception as e:return {'ok':False,'error':str(e)}
def tool_info():return info()
