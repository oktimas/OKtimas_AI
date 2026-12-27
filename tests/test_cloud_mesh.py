import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import unittest
import urllib.request
import json
import time
from unittest.mock import Mock, patch

from brain.cloud_mesh_daemon import (
    dispatch_remote_notification,
    CloudMeshDaemon,
)


class CloudMeshDaemonTests(unittest.TestCase):
    def test_dispatch_remote_notification_success(self):
        with patch("urllib.request.urlopen") as mock_open:
            res = dispatch_remote_notification("Mission Accomplished", "All 100 tasks done")
            self.assertIn("dispatched", res)

    def test_daemon_healthcheck_endpoint(self):
        daemon = CloudMeshDaemon(port=18770)  # Isolated test port
        start_msg = daemon.start()
        self.assertIn("running", start_msg)
        time.sleep(0.3)

        try:
            req = urllib.request.Request("http://127.0.0.1:18770/health")
            with urllib.request.urlopen(req, timeout=3) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(data["status"], "healthy")
                self.assertEqual(data["owner"], "Hassan Ali")
        finally:
            stop_msg = daemon.stop()
            self.assertIn("stopped", stop_msg)


if __name__ == "__main__":
    unittest.main()
