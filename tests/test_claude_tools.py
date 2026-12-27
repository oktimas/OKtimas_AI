"""
Tests for OKTIMAS Claude 3.7 / 3.5 Sonnet Tool Suite: str_replace_editor & terminal_exec
"""
import os
import unittest
import tempfile

from tools.claude_tools import str_replace_editor, terminal_exec


class TestClaudeTools(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_str_replace_editor_workflow(self):
        file_path = os.path.join(self.temp_dir.name, "example.py")

        # 1. Create file
        create_res = str_replace_editor("create", file_path, file_text="def hello():\n    print('world')\n")
        self.assertIn("File created successfully", create_res)

        # 2. View file
        view_res = str_replace_editor("view", file_path)
        self.assertIn("print('world')", view_res)

        # 3. String replace
        rep_res = str_replace_editor("str_replace", file_path, old_str="print('world')", new_str="print('OKTIMAS AI')")
        self.assertIn("Successfully replaced string", rep_res)

        # 4. Verify content
        with open(file_path, "r") as f:
            content = f.read()
        self.assertIn("print('OKTIMAS AI')", content)

        # 5. Insert line
        insert_res = str_replace_editor("insert", file_path, insert_line=1, new_str="    # Elite Claude Pattern")
        self.assertIn("Successfully inserted line", insert_res)

    def test_terminal_exec(self):
        res = terminal_exec("Write-Output 'OKTIMAS CLAUDE TERMINAL READY'")
        self.assertIn("TERMINAL EXIT CODE: 0", res)
        self.assertIn("OKTIMAS CLAUDE TERMINAL READY", res)


if __name__ == "__main__":
    unittest.main()
