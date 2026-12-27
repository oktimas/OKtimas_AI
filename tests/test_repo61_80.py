import importlib,unittest
MODULES=['repo61_nvtop','repo62_gpustat','repo63_homepage','repo64_homarr','repo65_dashy','repo66_heimdall','repo67_casaos','repo69_yunohost','repo70_runtipi','repo72_dockge','repo73_truenas_middleware','repo74_openmediavault','repo75_cockpit','repo77_fail2ban','repo78_lynis','repo79_osquery','repo80_systemd']
class T(unittest.TestCase):
 def test_all_registered_modules_info(self):
  for name in MODULES:
   with self.subTest(name=name):
    m=importlib.import_module('brain.'+name);x=m.tool_info();self.assertGreaterEqual(x['number'],61);self.assertLessEqual(x['number'],80);self.assertIn('repo',x);self.assertIn('license',x)
 def test_osquery_rejects_writes(self):
  from brain.repo79_osquery import tool_query
  self.assertFalse(tool_query('DELETE FROM processes')['ok']);self.assertFalse(tool_query('SELECT 1; DROP TABLE x')['ok'])
if __name__=='__main__':unittest.main()
