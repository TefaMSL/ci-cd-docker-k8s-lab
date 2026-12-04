import json
import threading
import unittest
import urllib.request

from app.server import create_server


class TestMicroservice(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = create_server("127.0.0.1", 0)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def _get(self, path: str) -> tuple[int, str]:
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}{path}", timeout=5) as resp:
            return resp.status, resp.read().decode("utf-8")

    def test_healthz(self):
        code, body = self._get("/healthz")
        self.assertEqual(code, 200)
        self.assertEqual(json.loads(body)["status"], "alive")

    def test_readyz(self):
        code, body = self._get("/readyz")
        self.assertEqual(code, 200)
        self.assertEqual(json.loads(body)["status"], "ready")

    def test_status_endpoint(self):
        code, body = self._get("/api/status")
        self.assertEqual(code, 200)
        data = json.loads(body)
        self.assertEqual(data["service"], "ci-cd-docker-k8s-lab")
        self.assertIn("uptime_seconds", data)

    def test_metrics_endpoint(self):
        code, body = self._get("/metrics")
        self.assertEqual(code, 200)
        self.assertIn("app_uptime_seconds", body)
        self.assertIn("app_requests_total", body)


if __name__ == "__main__":
    unittest.main()
