import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from public_procurement.pipeline.discovery import HttpResult, _probe


class HeadFallbackTests(unittest.TestCase):
    def test_uses_range_get_when_head_is_not_supported(self):
        class Client:
            def __init__(self):
                self.calls = []

            def request(self, url, method="GET", headers=None):
                self.calls.append((method, headers))
                if method == "HEAD":
                    return HttpResult(url, 405, {})
                return HttpResult(url, 200, {"Content-Type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"})

        client = Client()
        result = _probe(client, "https://bi.seace.gob.pe/file.xlsx")
        self.assertEqual(200, result.status)
        self.assertEqual([("HEAD", None), ("GET", {"Range": "bytes=0-1023"})], client.calls)
