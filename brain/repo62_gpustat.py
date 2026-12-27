"""Read-only gpustat integration repo #62."""
import importlib.util
REPO='https://github.com/wookayin/gpustat';PACKAGE_VERSION='1.1.1';LICENSE='MIT';UPSTREAM_COMMIT='39aa6f2e3db1342c4211ba90b43f43bddcda0f78'
def info():return {'number':62,'name':'gpustat','repo':REPO,'package_version':PACKAGE_VERSION,'license':LICENSE,'upstream_commit':UPSTREAM_COMMIT,'package_available':importlib.util.find_spec('gpustat') is not None,'native_tools':['repo62_gpustat_query','repo62_gpustat_info'],'read_only':True,'no_gpu_claim':True}
def query_gpus():
 try:
  import gpustat
  q=gpustat.new_query();data=q.jsonify();return {'ok':True,'gpus':data.get('gpus',data),'driver_version':data.get('driver_version'),'cuda_version':data.get('cuda_version')}
 except Exception as e:return {'ok':False,'error':str(e)}
def tool_query():return query_gpus()
def tool_info():return info()
