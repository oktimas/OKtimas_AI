import unittest
from brain.repo136_mox import info
class T(unittest.TestCase):
 def test(self):self.assertEqual(info()['number'],136);self.assertTrue(info()['service_required'])
if __name__=='__main__':unittest.main()
