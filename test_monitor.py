import tempfile
import threading
import unittest
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from monitor import check, validate_url, load, save, export_csv

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200 if self.path == "/ok" else 503)
        self.end_headers()
    def log_message(self,*args): pass

class Tests(unittest.TestCase):
    def test_http(self):
        server = ThreadingHTTPServer(("127.0.0.1",0),Handler)
        threading.Thread(target=server.serve_forever,daemon=True).start()
        try:
            url=f"http://127.0.0.1:{server.server_port}"
            self.assertEqual(check(url+"/ok")["status"],"UP")
            self.assertEqual(check(url+"/fail")["code"],503)
            self.assertEqual(check(url+"/fail")["status"],"DOWN")
        finally:
            server.shutdown(); server.server_close()
    def test_validation(self):
        for url in ["hello","file:///a","https://user:password@example.com"]:
            with self.assertRaises(ValueError):validate_url(url)
    def test_storage(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"state.json"
            self.assertEqual(load(p),([],[]))
            save(["https://example.com"],[],p)
            self.assertEqual(load(p),(["https://example.com"],[]))
            export_csv([],Path(tmp)/"out.csv")
            self.assertIn("time,url,status", (Path(tmp)/"out.csv").read_text(encoding="utf-8-sig"))
if __name__=="__main__": unittest.main()
