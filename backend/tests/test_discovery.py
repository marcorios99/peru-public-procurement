import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from public_procurement.pipeline.discovery import DiscoveryError, HttpResult, decode_html, discover


LANDING = "https://bi.seace.gob.pe/page"
TINY = "https://tinyurl.com/convocatoria-2025"
FINAL = "https://conosce.osce.gob.pe/files/convocatoria-2025.xlsx"


class FakeClient:
    def __init__(self, responses=None, error=None):
        self.responses, self.error, self.calls = responses or {}, error, []

    def request(self, url, method="GET", headers=None):
        self.calls.append((url, method, headers))
        if self.error:
            raise self.error
        return self.responses[(url, method)]


def result(url, status, headers=None, body="", content=b""):
    return HttpResult(url, status, headers or {}, body, "GET", content)


class DiscoveryTests(unittest.TestCase):
    def catalog(self, **overrides):
        source = {"id": "convocatoria", "year": 2025, "landing_page": LANDING, "link_label": "DESCARGAR", "dataset_tokens": ["convocatoria"], "expected_filename": "convocatoria-2025.xlsx", "enabled": True}
        source.update(overrides.pop("source", {}))
        return {"trust": {"official_landing_domains": ["bi.seace.gob.pe"], "allowed_redirect_domains": ["tinyurl.com"], "allowed_final_domains": ["conosce.osce.gob.pe"]}, "request_policy": {"max_redirects": overrides.pop("max_redirects", 5)}, "sources": [source]}

    def landing(self, href=TINY):
        return result(LANDING, 200, body=f'<div><h2>2025</h2><a href="{href}">DESCARGAR</a></div>')

    def resolved_client(self, final=FINAL, final_headers=None, final_content=b"PK\x03\x04"):
        return FakeClient({(LANDING, "GET"): self.landing(), (TINY, "HEAD"): result(TINY, 302, {"Location": final}), (final, "HEAD"): result(final, 200, final_headers or {"Content-Type": "application/octet-stream"}, content=final_content)})

    def item(self, client, catalog=None):
        return discover(catalog or self.catalog(), 2025, client, "2026-01-01T00:00:00Z")["sources"][0]

    def test_official_page_to_tinyurl_to_institutional_xlsx(self):
        item = self.item(self.resolved_client())
        self.assertEqual("resolved", item["status"])
        self.assertEqual(FINAL, item["resolved_url"])
        self.assertEqual("conosce.osce.gob.pe", item["final_domain"])
        self.assertEqual([{"status_code": 302, "from_url": TINY, "to_url": FINAL}], item["redirect_chain"])
        self.assertEqual("zip_signature", item["verification_method"])

    def test_direct_tinyurl_is_not_accepted_without_official_provenance(self):
        client = FakeClient({(TINY, "HEAD"): result(TINY, 302, {"Location": FINAL}), (FINAL, "HEAD"): result(FINAL, 200, content=b"PK")})
        # _resolve_redirects is only reachable through _record after HTML extraction;
        # a non-official landing page prevents the TinyURL from being requested.
        item = self.item(client, self.catalog(source={"landing_page": TINY}))
        self.assertEqual("error", item["status"])
        self.assertIn("página de aterrizaje", item["error"])
        self.assertEqual([], client.calls)

    def test_rejects_unapproved_redirector_and_external_final_domain(self):
        unapproved = self.item(FakeClient({(LANDING, "GET"): self.landing("https://short.example/a")}))
        self.assertIn("redireccionador permitido", unapproved["error"])
        external = "https://example.com/convocatoria-2025.xlsx"
        rejected = self.item(FakeClient({(LANDING, "GET"): self.landing(), (TINY, "HEAD"): result(TINY, 302, {"Location": external})}))
        self.assertIn("dominio institucional", rejected["error"])

    def test_rejects_cycles_excess_redirects_and_http_downgrade(self):
        cycle = self.item(FakeClient({(LANDING, "GET"): self.landing(), (TINY, "HEAD"): result(TINY, 302, {"Location": TINY})}))
        self.assertIn("ciclo", cycle["error"])
        second = "https://tinyurl.com/second"
        excess = self.item(FakeClient({(LANDING, "GET"): self.landing(), (TINY, "HEAD"): result(TINY, 302, {"Location": second}), (second, "HEAD"): result(second, 302, {"Location": FINAL})}), self.catalog(max_redirects=1))
        self.assertIn("máximo", excess["error"])
        downgrade = self.item(FakeClient({(LANDING, "GET"): self.landing(), (TINY, "HEAD"): result(TINY, 302, {"Location": "http://conosce.osce.gob.pe/files/convocatoria-2025.xlsx"})}))
        self.assertIn("HTTPS", downgrade["error"])

    def test_rejects_wrong_year_or_dataset(self):
        wrong_year = "https://conosce.osce.gob.pe/files/convocatoria-2024.xlsx"
        item = self.item(self.resolved_client(wrong_year))
        self.assertIn("año", item["error"])
        wrong_dataset = "https://conosce.osce.gob.pe/files/contrato-2025.xlsx"
        item = self.item(self.resolved_client(wrong_dataset))
        self.assertIn("dataset", item["error"])
        wrong_filename = "https://conosce.osce.gob.pe/files/convocatoria-2025-revision.xlsx"
        item = self.item(self.resolved_client(wrong_filename))
        self.assertIn("archivo esperado", item["error"])

    def test_generic_content_type_is_validated_by_xlsx_evidence(self):
        item = self.item(self.resolved_client(final_headers={"Content-Type": "application/octet-stream"}, final_content=b"PK\x03\x04"))
        self.assertEqual("resolved", item["status"])
        self.assertEqual("application/octet-stream", item["content_type"])

    def test_timeout_is_recorded_and_manifest_is_stable(self):
        item = self.item(FakeClient(error=DiscoveryError("timed out")))
        self.assertEqual("timed out", item["error"])
        empty = {"trust": {"official_landing_domains": [], "allowed_redirect_domains": [], "allowed_final_domains": []}, "request_policy": {}, "sources": []}
        self.assertEqual(json.dumps(discover(empty, 2025, FakeClient(), "2026-01-01T00:00:00Z"), sort_keys=True), json.dumps(discover(empty, 2025, FakeClient(), "2026-01-01T00:00:00Z"), sort_keys=True))
        with self.assertRaises(DiscoveryError):
            discover(empty, 2024, FakeClient(), "2026-01-01T00:00:00Z")

    def test_html_decoding_handles_utf8_declared_charset_and_existing_text(self):
        self.assertEqual("CONTRATACIÓN ELECTRÓNICA", decode_html("CONTRATACIÓN ELECTRÓNICA".encode(), {"Content-Type": "text/html; charset=utf-8"}))
        self.assertEqual("CONTRATACIÓN", decode_html("CONTRATACIÓN".encode("windows-1252"), {"Content-Type": "text/html; charset=windows-1252"}))
        self.assertEqual("CONTRATACIÓN", decode_html("CONTRATACIÃ“N".encode("windows-1252"), {"Content-Type": "text/html; charset=windows-1252"}))
