REPO='https://github.com/systemd/systemd';LICENSE='LGPL-2.1-or-later';UPSTREAM_COMMIT='36c8cc57cc3d033222fff73b893f9164ad193376'
def info():return {'number':80,'name':'systemd','repo':REPO,'license':LICENSE,'upstream_commit':UPSTREAM_COMMIT,'native_tools':['repo80_systemd_info'],'read_only':True,'no_service_control':True,'no_system_changes':True,'no_disk_changes':True,'runtime_status':'not run'}
def tool_info():return info()
