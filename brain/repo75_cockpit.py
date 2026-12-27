REPO='https://github.com/cockpit-project/cockpit';LICENSE='LGPL-2.1-or-later';UPSTREAM_COMMIT='b7de6156607a02d729eb5ed51b0ae618b1afab5c'
def info():return {'number':75,'name':'Cockpit','repo':REPO,'license':LICENSE,'upstream_commit':UPSTREAM_COMMIT,'native_tools':['repo75_cockpit_info'],'service_required':True,'no_system_changes':True,'no_disk_changes':True,'no_delete':True,'no_root_actions':True,'runtime_status':'not run'}
def tool_info():return info()
