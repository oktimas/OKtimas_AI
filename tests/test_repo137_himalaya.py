import unittest
from brain.repo137_himalaya import info
class T(unittest.TestCase):
 def test(self):self.assertEqual(info()['number'],137);self.assertFalse(info()['no_send_without_approval'] is False)
if __name__=='__main__':unittest.main()
