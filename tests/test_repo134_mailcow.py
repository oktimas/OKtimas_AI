import unittest
from brain.repo134_mailcow import info
class T(unittest.TestCase):
 def test(self): x=info();self.assertEqual(x['number'],134);self.assertTrue(x['docker_required']);self.assertEqual(x['upstream_commit'],'4721f2e7060e2bec35f1d8c2d32683d49ea78760')
if __name__=='__main__':unittest.main()
