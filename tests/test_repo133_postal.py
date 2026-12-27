import unittest
from brain import repo133_postal as r
class T(unittest.TestCase):
 def test_info(self): self.assertEqual(r.info()['license'],'MIT'); self.assertTrue((r.ROOT/'MIT-LICENCE').is_file())
 def test_safe(self): self.assertFalse(r.tool_request(base_url='https://example.com',method='GET',path='/')['ok']); self.assertFalse(r.tool_request(base_url='http://example.com',method='GET',path='/',allow_remote=True)['ok'])
if __name__=='__main__':unittest.main()
