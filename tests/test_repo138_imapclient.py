import unittest
from brain.repo138_imapclient import info
class T(unittest.TestCase):
 def test(self):x=info();self.assertEqual(x['package_version'],'4.3.0');self.assertTrue(x['read_only']);self.assertTrue(x['package_available'])
if __name__=='__main__':unittest.main()
