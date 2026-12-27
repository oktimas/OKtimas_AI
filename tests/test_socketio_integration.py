"""Tests for socketio integration."""

import unittest


class SocketIOIntegrationTests(unittest.TestCase):
    """Integration tests for Socket.IO."""

    def test_is_socketio_available(self):
        """Test is_socketio_available function."""
        from brain.socketio_integration import is_socketio_available
        result = is_socketio_available()
        self.assertIsInstance(result, bool)

    def test_socketio_get_info(self):
        """Test socketio_get_info function."""
        from brain.socketio_integration import socketio_get_info
        result = socketio_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
