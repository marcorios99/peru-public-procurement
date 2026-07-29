import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from public_procurement.pipeline.discovery import DiscoveryError, HttpResult, discover


class FakeClient:
    def __init__(self, responses=None, error=None):
        self.responses, self.error = responses or {}, error

    def request(self, url, method="GET", headers=None):
        if self.error:
            raise self.error
        return self.responses[(url, method)]


class DiscoveryTests(unittest.TestCase):
    def catalog(self):
        return {"allowed_hosts": ["bi.seace.gob.pe"], "sources": [{"id": "convocatoria", "year": 2025, "landing_page": "https://bi.seace.gob.pe/page", "link_label": "DESCARGAR", "enabled": True}]}

    def test_relative_link_and_redirect(self):
        html = '<div><h2>2025</h2><a href="/files/a.xlsx">DESCARGAR</a></div>'
        client = FakeClient({("https://bi.seace.gob.pe/page", "GET"): HttpResult("https://bi.seace.gob.pe/page", 200, {}, html), ("https://bi.seace.gob.pe/files/a.xlsx", "HEAD"): HttpResult("https://bi.seace.gob.pe/files/final.xlsx", 200, {"Content-Type": "xlsx"})})
        item = discover(self.catalog(), 2025, client, "2026-01-01T00:00:00Z")["sources"][0]
        self.assertEqual("resolved", item["status"])
        self.assertEqual("https://bi.seace.gob.pe/files/final.xlsx", item["resolved_url"])

    def test_failure_cases_and_stability(self):
        missing = FakeClient({("https://bi.seace.gob.pe/page", "GET"): HttpResult("https://bi.seace.gob.pe/page", 200, {}, "<h2>2024</h2>")})
        self.assertEqual("error", discover(self.catalog(), 2025, missing, "2026-01-01T00:00:00Z")["sources"][0]["status"])
        bad_html = '<div><h2>2025</h2><a href="https://example.com/a.xlsx">DESCARGAR</a></div>'
        bad = FakeClient({("https://bi.seace.gob.pe/page", "GET"): HttpResult("https://bi.seace.gob.pe/page", 200, {}, bad_html)})
        self.assertIn("dominio oficial", discover(self.catalog(), 2025, bad, "2026-01-01T00:00:00Z")["sources"][0]["error"])
        timeout = FakeClient(error=DiscoveryError("timed out"))
        self.assertEqual("timed out", discover(self.catalog(), 2025, timeout, "2026-01-01T00:00:00Z")["sources"][0]["error"])
        with self.assertRaises(DiscoveryError):
            discover(self.catalog(), 2024, FakeClient(), "2026-01-01T00:00:00Z")
        empty = {"allowed_hosts": ["bi.seace.gob.pe"], "sources": []}
        self.assertEqual(json.dumps(discover(empty, 2025, FakeClient(), "2026-01-01T00:00:00Z"), sort_keys=True), json.dumps(discover(empty, 2025, FakeClient(), "2026-01-01T00:00:00Z"), sort_keys=True))
