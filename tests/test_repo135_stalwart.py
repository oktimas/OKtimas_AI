import unittest
from brain.repo135_stalwart import info
class T(unittest.TestCase):
 def test(self): self.assertEqual(info()['number'],135);self.assertTrue(info()['service_required'])
if __name__=='__main__':unittest.main()
