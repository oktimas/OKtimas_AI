"""Mailcow service integration metadata; never launches Docker or mutates config."""
REPO='https://github.com/mailcow/mailcow-dockerized'; LICENSE='GPL-3.0-only'; PACKAGE_VERSION='source-snapshot'; UPSTREAM_COMMIT='4721f2e7060e2bec35f1d8c2d32683d49ea78760'
def info(): return {'number':134,'name':'Mailcow','repo':REPO,'license':LICENSE,'package_version':PACKAGE_VERSION,'upstream_commit':UPSTREAM_COMMIT,'integration':'separate Mailcow Docker service; safe external endpoint adapter required','native_tools':['repo134_mailcow_info'],'docker_required':True,'service_required':True,'no_implicit_docker':True,'no_remote_binding':True,'runtime_status':'not run; Docker unavailable','license_boundary':'GPLv3 original retained; no source copied; no relicensing'}
def tool_info():return info()
