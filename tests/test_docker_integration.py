"""Tests for docker integration."""

import unittest


class DockerIntegrationTests(unittest.TestCase):
    """Integration tests for Docker."""

    def test_is_docker_available(self):
        """Test is_docker_available function."""
        from brain.docker_integration import is_docker_available
        result = is_docker_available()
        self.assertIsInstance(result, bool)

    def test_docker_get_info(self):
        """Test docker_get_info function."""
        from brain.docker_integration import docker_get_info
        result = docker_get_info()
        self.assertIsInstance(result, dict)
        self.assertIn("name", result)

    def test_docker_memory_add_and_search(self):
        """Test docker_memory_add and docker_memory_search functions."""
        from brain.docker_integration import docker_memory_add, docker_memory_search

        add_result = docker_memory_add("test", "test_ns")
        self.assertIsInstance(add_result, str)

        search_result = docker_memory_search("test", "test_ns")
        self.assertIsInstance(search_result, list)


if __name__ == "__main__":
    unittest.main()
