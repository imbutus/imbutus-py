import json
import os
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

from imbutus import Imbutus


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, obj):
        self.send_response(code)
        self.send_header("content-type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(obj).encode())

    def do_GET(self):
        if self.path == "/v1/models":
            if self.headers.get("authorization") != "Bearer sk-test":
                return self._send(401, {"error": "unauthorized"})
            return self._send(200, {"data": [{"id": "gpt-4o"}, {"id": "claude-sonnet-4-6"}]})
        self._send(404, {})

    def do_POST(self):
        if self.headers.get("authorization") != "Bearer sk-test":
            return self._send(401, {"error": "bad key"})
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        return self._send(200, {"choices": [{"message": {"content": "echo: " + body["messages"][0]["content"]}}]})


class ClientTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.base = "http://127.0.0.1:%d" % cls.srv.server_address[1]

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def test_models(self):
        ids = [m["id"] for m in Imbutus(api_key="sk-test", base_url=self.base).models()["data"]]
        self.assertEqual(ids, ["gpt-4o", "claude-sonnet-4-6"])

    def test_chat(self):
        out = Imbutus(api_key="sk-test", base_url=self.base).chat("hi")
        self.assertEqual(out["choices"][0]["message"]["content"], "echo: hi")

    def test_bad_key(self):
        with self.assertRaises(RuntimeError) as e:
            Imbutus(api_key="sk-wrong", base_url=self.base).chat("hi")
        self.assertIn("HTTP 401", str(e.exception))


if __name__ == "__main__":
    unittest.main()
