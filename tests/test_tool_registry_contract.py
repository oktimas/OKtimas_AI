import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import inspect
import unittest

from brain.tool_registry import TOOLS


class ToolRegistryContractTests(unittest.TestCase):
    def test_every_tool_schema_matches_its_callable(self):
        self.assertTrue(TOOLS)
        for name, spec in TOOLS.items():
            with self.subTest(tool=name):
                self.assertTrue(callable(spec.get("func")))
                self.assertIsInstance(spec.get("desc"), str)
                params = spec.get("params")
                self.assertIsInstance(params, list)
                self.assertTrue(all(isinstance(param, str) for param in params))
                self.assertEqual(len(params), len(set(params)))

                signature = inspect.signature(spec["func"])
                signature.bind(**{param: None for param in params})


if __name__ == "__main__":
    unittest.main()
