import shutil
REPO='https://github.com/Syllo/nvtop';LICENSE='GPL-3.0-only';UPSTREAM_COMMIT='86df66338768f2d8421722d5db414c353ba10ba2'
def info():return {'number':61,'name':'nvtop','repo':REPO,'license':LICENSE,'upstream_commit':UPSTREAM_COMMIT,'native_tools':['repo61_nvtop_info'],'executable_available':shutil.which('nvtop') is not None,'read_only':True,'no_gpu_claim':True,'runtime_status':'not run; nvtop and supported GPU driver not verified'}
def tool_info():return info()
