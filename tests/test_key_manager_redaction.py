import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import io
import unittest
from contextlib import redirect_stdout

from brain.key_manager import KeyManager


class KeyManagerRedactionTests(unittest.TestCase):
    def test_debug_and_status_never_print_key_material(self):
        secret = "gsk_TEST_SECRET_VALUE_123456789"
        manager = KeyManager.__new__(KeyManager)
        manager.keys = {"GROQ": [secret]}
        manager.current = {"GROQ": 0}

        output = io.StringIO()
        with redirect_stdout(output):
            manager.debug()
            print(manager.status())

        text = output.getvalue()
        self.assertNotIn(secret, text)
        self.assertNotIn(secret[:8], text)
        self.assertNotIn(secret[-4:], text)
        self.assertIn("GROQ: 1 configured", text)
        self.assertIn("configured ← active", text)


if __name__ == "__main__":
    unittest.main()
