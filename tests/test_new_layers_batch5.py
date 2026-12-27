"""Batch5 new layers smoke tests."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class Batch5LayersSmokeTests(unittest.TestCase):
    def test_instructor(self):
        from brain import instructor_layer as L
        self.assertEqual(L.instructor_get_info()["name"], "Instructor")
        self.assertIn("model", L.model_add("m1", "name:str"))
        self.assertIn("Extracted", L.extract("m1", "name: Alice age: 30"))
        self.assertIn("valid", L.validate('{"a":1}').lower())
        self.assertIsNone(L.handle_instructor("foo bar"))
        self.assertIn("INSTRUCTOR", L.handle_instructor("instructor check"))

    def test_pydantic(self):
        from brain import pydantic_layer as L
        self.assertEqual(L.pydantic_get_info()["name"], "Pydantic")
        self.assertIn("model", L.model_add("m1", "name:str age:int"))
        self.assertIn("valid", L.validate("m1", '{"name":"a","age":1}').lower())
        self.assertIn("schema", L.schema("m1").lower())
        self.assertIsNone(L.handle_pydantic("foo bar"))
        self.assertIn("PYDANTIC", L.handle_pydantic("pydantic check"))

    def test_fastapi(self):
        from brain import fastapi_layer as L
        self.assertEqual(L.fastapi_get_info()["name"], "FastAPI")
        self.assertIn("route", L.route_add("/x", "GET"))
        self.assertIn("middleware", L.middleware_add("cors"))
        self.assertIn("routes", L.endpoint_list().lower())
        self.assertIsNone(L.handle_fastapi("foo bar"))
        self.assertIn("FASTAPI", L.handle_fastapi("fastapi check"))

    def test_fastmcp(self):
        from brain import fastmcp_layer as L
        self.assertEqual(L.fastmcp_get_info()["name"], "FastMCP")
        self.assertIn("tool", L.tool_add("t1", "desc"))
        self.assertIn("resource", L.resource_add("u1", "desc"))
        self.assertIn("prompt", L.prompt_add("p1", "text"))
        self.assertIn("serving", L.serve("stdio").lower())
        self.assertIsNone(L.handle_fastmcp("foo bar"))
        self.assertIn("FASTMCP", L.handle_fastmcp("fastmcp check"))

    def test_langchain_mcp_adapters(self):
        from brain import langchain_mcp_adapters_layer as L
        self.assertEqual(L.lcmcp_get_info()["name"], "LangChain MCP Adapters")
        self.assertIn("server", L.server_add("s1", "http://x"))
        self.assertIn("tools", L.tools_list("s1").lower())
        self.assertIn("invoked", L.tool_invoke("s1", "search", "q"))
        self.assertIsNone(L.handle_langchain_mcp_adapters("foo bar"))
        self.assertIn("LANGCHAIN MCP", L.handle_langchain_mcp_adapters("lcmcp check"))


if __name__ == "__main__":
    unittest.main()
