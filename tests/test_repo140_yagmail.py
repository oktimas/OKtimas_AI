import unittest
from brain.repo140_yagmail import info,tool_send
class T(unittest.TestCase):
 def test_info(self):x=info();self.assertEqual(x['package_version'],'0.16.0');self.assertTrue(x['approval_required']);self.assertTrue(x['package_available'])
 def test_no_send_without_approval(self):x=tool_send(approved=False,user='x',password='secret',host='localhost',to=['a@example.invalid'],subject='x',contents='x');self.assertFalse(x['ok']);self.assertNotIn('secret',str(x))
if __name__=='__main__':unittest.main()
