import unittest
from brain import repo132_mailhog as r

class T(unittest.TestCase):
    def test_info(self):
        x=r.info(); self.assertEqual(x['number'],132); self.assertEqual(x['license'],'MIT'); self.assertTrue((r.ROOT/'LICENSE.mailhog').is_file())
    def test_no_remote(self):
        x=r.tool_request(base_url='https://example.com',method='GET',path='/'); self.assertFalse(x['ok'])
        x=r.tool_request(base_url='http://127.0.0.1',method='CONNECT',path='/'); self.assertFalse(x['ok'])

if __name__=='__main__': unittest.main()
