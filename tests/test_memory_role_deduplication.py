import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import os
import tempfile
import unittest

from brain.memory_engine import MemoryEngine


class MemoryRoleDeduplicationTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        db_path = os.path.join(self.temp_dir.name, "memory.db")
        self.memory = MemoryEngine(db_path=db_path)

    def tearDown(self):
        self.memory.stop()
        self.memory.con.close()
        self.temp_dir.cleanup()

    def test_same_text_from_different_roles_is_stored_separately(self):
        user_id = self.memory.remember("Same text for both roles", role="user")
        assistant_id = self.memory.remember(
            "Same text for both roles", role="oktimas"
        )

        self.assertNotEqual(user_id, assistant_id)
        self.assertEqual(
            self.memory.con.execute(
                "SELECT role FROM memories WHERE id IN (?, ?) ORDER BY id",
                (user_id, assistant_id),
            ).fetchall(),
            [("user",), ("oktimas",)],
        )

    def test_duplicate_with_same_role_still_consolidates(self):
        first_id = self.memory.remember("Repeated user message", role="user")
        duplicate_id = self.memory.remember("Repeated user message", role="user")

        self.assertEqual(first_id, duplicate_id)


if __name__ == "__main__":
    unittest.main()
