import hashlib
import io
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from urllib.error import URLError

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from public_procurement.pipeline.download import DownloadError, StreamResult, StreamingDownloader, _atomic_json, _safe_filename, _sha256, _validate_xlsx, download, run_download


URL = "https://conosce.osce.gob.pe/files/CONOSCE_CONVOCATORIAS2025_0.xlsx"
NAME = "CONOSCE_CONVOCATORIAS2025_0.xlsx"


def xlsx(extra=None, workbook="<workbook/>"):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("[Content_Types].xml", "<Types/>")
        archive.writestr("xl/workbook.xml", workbook)
        if extra:
            archive.writestr(extra, "x")
    return buffer.getvalue()


class FakeDownloader:
    def __init__(self, payload=xlsx(), error=None):
        self.payload, self.error, self.calls = payload, error, 0

    def stream_to(self, url, temporary, conditional_headers=None):
        self.calls += 1
        if self.error:
            temporary.write_bytes(b"partial")
            raise self.error
        temporary.write_bytes(self.payload)
        return StreamResult(len(self.payload), 1, 200, {"ETag": '"test"', "Content-Length": str(len(self.payload))})


class ConditionalDownloader(FakeDownloader):
    def __init__(self, payload=xlsx(), status=200, headers=None):
        super().__init__(payload)
        self.status, self.response_headers, self.request_headers = status, headers or {}, []

    def stream_to(self, url, temporary, conditional_headers=None):
        self.calls += 1
        self.request_headers.append(conditional_headers or {})
        if self.status == 304:
            return StreamResult(0, 1, 304, self.response_headers)
        temporary.write_bytes(self.payload)
        return StreamResult(len(self.payload), 1, self.status, self.response_headers)


class DownloadTests(unittest.TestCase):
    def catalog(self):
        return {"request_policy": {"user_agent": "tests"}, "download_policy": {"max_attempts": 2}, "trust": {"allowed_final_domains": ["conosce.osce.gob.pe"]}, "sources": [{"id": "convocatoria", "year": 2025, "enabled": True, "expected_filename": NAME}]}

    def source_manifest(self, status="resolved", name=NAME):
        return {"manifest_version": 2, "year": 2025, "sources": [{"dataset_id": "convocatoria", "year": 2025, "status": status, "resolved_url": URL, "observed_filename": name}]}

    def test_streaming_download_atomic_publish_and_hash(self):
        with tempfile.TemporaryDirectory() as directory:
            raw = Path(directory) / "raw"
            payload = xlsx()
            manifest = download(self.catalog(), self.source_manifest(), 2025, raw, downloader=FakeDownloader(payload))
            item = manifest["downloads"][0]
            target = raw / "oece" / "convocatoria" / "year=2025" / NAME
            self.assertEqual("downloaded", item["status"])
            self.assertTrue(target.exists())
            self.assertFalse(target.with_name(target.name + ".part").exists())
            self.assertEqual(hashlib.sha256(payload).hexdigest(), item["sha256"])
            self.assertEqual({"zip_signature": True, "valid_zip": True, "xlsx_structure": True}, item["validation"])

    def test_cleanup_on_error_timeout_and_missing_or_unresolved_manifest(self):
        with tempfile.TemporaryDirectory() as directory:
            raw = Path(directory) / "raw"
            item = download(self.catalog(), self.source_manifest(), 2025, raw, downloader=FakeDownloader(error=DownloadError("timed out")))["downloads"][0]
            self.assertEqual("error", item["status"])
            self.assertFalse(any(raw.rglob("*.part")))
            with self.assertRaises(DownloadError):
                download(self.catalog(), {"manifest_version": 2, "year": 2025, "sources": []}, 2025, raw)
            with self.assertRaises(DownloadError):
                download(self.catalog(), self.source_manifest("error"), 2025, raw)

    def test_rejects_source_manifest_for_a_different_year_before_downloading(self):
        catalog = self.catalog()
        catalog["sources"][0]["year"] = 2024
        manifest = self.source_manifest()
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(DownloadError):
                download(catalog, manifest, 2024, Path(directory) / "raw", downloader=FakeDownloader())

    def test_year_specific_raw_paths_do_not_overwrite_each_other(self):
        with tempfile.TemporaryDirectory() as directory:
            raw = Path(directory) / "raw"
            download(self.catalog(), self.source_manifest(), 2025, raw, downloader=FakeDownloader())
            catalog_2024 = self.catalog()
            catalog_2024["sources"][0]["year"] = 2024
            manifest_2024 = self.source_manifest()
            manifest_2024["year"] = 2024
            manifest_2024["sources"][0]["year"] = 2024
            download(catalog_2024, manifest_2024, 2024, raw, downloader=FakeDownloader())
            self.assertTrue((raw / "oece" / "convocatoria" / "year=2025" / NAME).exists())
            self.assertTrue((raw / "oece" / "convocatoria" / "year=2024" / NAME).exists())

    def test_xlsx_validation_rejects_html_empty_invalid_zip_and_non_xlsx(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "file.xlsx"
            for payload in (b"", b"<html>error</html>", b"not a zip", b"PK-not-a-zip"):
                path.write_bytes(payload)
                with self.assertRaises(DownloadError):
                    _validate_xlsx(path)
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("readme.txt", "not xlsx")
            with self.assertRaises(DownloadError):
                _validate_xlsx(path)
            path.write_bytes(xlsx())
            self.assertTrue(_validate_xlsx(path)["xlsx_structure"])
            self.assertEqual(hashlib.sha256(xlsx()).hexdigest(), _sha256(path))

    def test_idempotence_corrupt_existing_new_version_and_filename_safety(self):
        with tempfile.TemporaryDirectory() as directory:
            raw = Path(directory) / "raw"
            first = download(self.catalog(), self.source_manifest(), 2025, raw, downloader=FakeDownloader())
            second = download(self.catalog(), self.source_manifest(), 2025, raw, first, downloader=FakeDownloader())
            self.assertEqual("skipped_unchanged", second["downloads"][0]["status"])
            self.assertFalse(second["downloads"][0]["content_changed"])
            target = raw / "oece" / "convocatoria" / "year=2025" / NAME
            target.write_bytes(b"corrupt")
            repaired = download(self.catalog(), self.source_manifest(), 2025, raw, second, downloader=FakeDownloader())
            self.assertEqual("updated", repaired["downloads"][0]["status"])
            self.assertTrue(repaired["downloads"][0]["content_changed"])
            changed = xlsx("xl/worksheets/sheet1.xml")
            changed_manifest = self.source_manifest()
            changed_manifest["sources"][0]["resolved_url"] = URL + "?revision=2"
            updated = download(self.catalog(), changed_manifest, 2025, raw, repaired, downloader=FakeDownloader(changed))
            self.assertEqual("updated", updated["downloads"][0]["status"])
            self.assertTrue(updated["downloads"][0]["content_changed"])
            self.assertTrue((target.parent / "versions").exists())
            for unsafe in ("../escape.xlsx", "C:\\escape.xlsx", "folder/file.xlsx", "file.txt"):
                with self.assertRaises(DownloadError):
                    _safe_filename(unsafe)

    def test_remote_etag_and_last_modified_304_revalidate_without_download(self):
        with tempfile.TemporaryDirectory() as directory:
            raw = Path(directory) / "raw"
            first = download(self.catalog(), self.source_manifest(), 2025, raw, downloader=FakeDownloader())
            etag = ConditionalDownloader(status=304, headers={"ETag": '"test"', "Last-Modified": "Wed, 21 Oct 2015 07:28:00 GMT"})
            result = download(self.catalog(), self.source_manifest(), 2025, raw, first, downloader=etag)["downloads"][0]
            self.assertEqual("skipped_unchanged", result["status"])
            self.assertEqual("conditional_etag_304", result["remote_check_method"])
            self.assertEqual('"test"', etag.request_headers[0]["If-None-Match"])
            self.assertTrue(result["content_changed"] is False)
            prior = dict(first["downloads"][0])
            prior.update({"etag": None, "last_modified": "Wed, 21 Oct 2015 07:28:00 GMT"})
            modified = {**first, "downloads": [prior]}
            last_modified = ConditionalDownloader(status=304, headers={"Last-Modified": prior["last_modified"]})
            result = download(self.catalog(), self.source_manifest(), 2025, raw, modified, downloader=last_modified)["downloads"][0]
            self.assertEqual("conditional_last_modified_304", result["remote_check_method"])
            self.assertIn("If-Modified-Since", last_modified.request_headers[0])

    def test_same_url_download_comparison_detects_changed_or_identical_content(self):
        with tempfile.TemporaryDirectory() as directory:
            raw = Path(directory) / "raw"
            original = xlsx(workbook="<workbook/>")
            first = download(self.catalog(), self.source_manifest(), 2025, raw, downloader=FakeDownloader(original))
            no_validators = dict(first["downloads"][0])
            no_validators.update({"etag": None, "etag_is_weak": None, "last_modified": None})
            previous = {**first, "downloads": [no_validators]}
            same = ConditionalDownloader(original, headers={"Content-Length": str(len(original))})
            item = download(self.catalog(), self.source_manifest(), 2025, raw, previous, downloader=same)["downloads"][0]
            self.assertEqual("skipped_unchanged", item["status"])
            self.assertFalse(item["content_changed"])
            self.assertEqual("download_and_compare_hash_download", item["remote_check_method"])
            changed = xlsx(workbook="<Workbook/>")
            self.assertEqual(len(original), len(changed))
            different = ConditionalDownloader(changed, headers={"Content-Length": str(len(changed))})
            item = download(self.catalog(), self.source_manifest(), 2025, raw, previous, downloader=different)["downloads"][0]
            self.assertEqual("updated", item["status"])
            self.assertTrue(item["content_changed"])
            self.assertTrue((raw / "oece" / "convocatoria" / "year=2025" / "versions").exists())

    def test_corrupt_local_copy_never_accepts_304_and_weak_etag_is_not_trusted(self):
        with tempfile.TemporaryDirectory() as directory:
            raw = Path(directory) / "raw"
            first = download(self.catalog(), self.source_manifest(), 2025, raw, downloader=FakeDownloader())
            target = raw / "oece" / "convocatoria" / "year=2025" / NAME
            target.write_bytes(b"corrupt")
            replacement = ConditionalDownloader(xlsx(), headers={"ETag": 'W/"weak"'})
            item = download(self.catalog(), self.source_manifest(), 2025, raw, first, downloader=replacement)["downloads"][0]
            self.assertEqual("updated", item["status"])
            self.assertEqual({}, replacement.request_headers[0])
            weak_previous = dict(first["downloads"][0])
            weak_previous.update({"etag": 'W/"weak"', "etag_is_weak": True, "last_modified": None})
            weak = ConditionalDownloader(xlsx(), headers={"ETag": 'W/"weak"'})
            item = download(self.catalog(), self.source_manifest(), 2025, raw, {**first, "downloads": [weak_previous]}, downloader=weak)["downloads"][0]
            self.assertEqual("download_and_compare_hash_download", item["remote_check_method"])
            self.assertEqual({}, weak.request_headers[0])

    def test_streaming_retries_and_no_unexpected_redirect(self):
        class Response:
            status = 200
            headers = {}
            def geturl(self): return URL
            def __init__(self): self.data = io.BytesIO(xlsx())
            def read(self, size): return self.data.read(size)
            def __enter__(self): return self
            def __exit__(self, *args): return False
        class Opener:
            def __init__(self): self.calls = 0
            def open(self, request, timeout):
                self.calls += 1
                if self.calls == 1: raise URLError("temporary")
                return Response()
        with tempfile.TemporaryDirectory() as directory:
            downloader = StreamingDownloader(1, "tests", 100000, 2, 0, sleep=lambda _: None)
            downloader.opener = Opener()
            streamed = downloader.stream_to(URL, Path(directory) / "file.part")
            self.assertEqual(2, streamed.attempts)
            self.assertEqual(len(xlsx()), streamed.size)
            failing = StreamingDownloader(1, "tests", 100000, 2, 0, sleep=lambda _: None)
            failing.opener = type("Fail", (), {"open": lambda *_, **__: (_ for _ in ()).throw(URLError("timeout"))})()
            with self.assertRaises(DownloadError):
                failing.stream_to(URL, Path(directory) / "failed.part")

    def test_atomic_manifest_write_and_runner_rejects_missing_source_manifest(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "downloads.json"
            _atomic_json(path, {"ok": True})
            self.assertEqual({"ok": True}, json.loads(path.read_text()))
            self.assertFalse(path.with_name(path.name + ".part").exists())
            catalog = Path(directory) / "sources.yml"
            catalog.write_text("sources: []\ntrust: {}\nrequest_policy: {}\n")
            self.assertEqual(2, run_download(catalog, Path(directory) / "missing.json", 2025, Path(directory) / "raw", path))
