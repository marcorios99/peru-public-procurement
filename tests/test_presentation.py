import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from public_procurement.pipeline.presentation import format_size, present_discovery, present_download, present_profile


class PresentationTests(unittest.TestCase):
    def capture(self, callback):
        output = io.StringIO()
        with redirect_stdout(output):
            callback()
        return output.getvalue()

    def test_size_formatting_and_discovery_summary(self):
        self.assertEqual("512 bytes", format_size(512))
        self.assertEqual("1.0 KiB", format_size(1024))
        manifest = {"year": 2024, "sources": [{"dataset_id": "contrato", "status": "resolved", "observed_filename": "contratos.xlsx", "final_domain": "conosce.osce.gob.pe"}]}
        output = self.capture(lambda: present_discovery(manifest, Path("configs/sources.yml"), Path("data/manifests/source_links_2024.json")))
        self.assertIn("catalog year 2024", output)
        self.assertIn("[resolved] contrato", output)
        self.assertIn("1 resolved, 0 failed", output)

    def test_download_states_and_quiet_mode(self):
        manifest = {"year": 2024, "summary": {"downloaded": 1, "updated": 1, "skipped": 1, "failed": 1}, "downloads": [
            {"dataset_id": "a", "status": "downloaded", "relative_path": "data/raw/a.xlsx", "size_bytes": 1024, "remote_check_method": "initial_download"},
            {"dataset_id": "b", "status": "updated", "relative_path": "data/raw/b.xlsx", "size_bytes": 2048, "remote_check_method": "download_and_compare_hash_download"},
            {"dataset_id": "c", "status": "skipped_unchanged", "relative_path": "data/raw/c.xlsx", "size_bytes": 1024, "remote_check_method": "conditional_etag_304"},
            {"dataset_id": "d", "status": "error", "relative_path": None, "error": "timed out"},
        ]}
        output = self.capture(lambda: present_download(manifest, Path("sources.json"), Path("downloads.json")))
        self.assertIn("[downloaded] a", output)
        self.assertIn("[updated] b", output)
        self.assertIn("[unchanged] c", output)
        self.assertIn("conditional ETag / 304", output)
        self.assertIn("[failed] d", output)
        self.assertEqual("", self.capture(lambda: present_download(manifest, Path("sources.json"), Path("downloads.json"), quiet=True)))

    def test_profile_summary_and_quiet_mode(self):
        summary = {"year": 2024, "datasets": [{"dataset_id": "contrato", "sheets": [{"name": "Data", "rows": 10, "columns": 3}, {"name": "Other", "rows": 2, "columns": 2}]}]}
        output = self.capture(lambda: present_profile(summary, Path("downloads.json"), Path("data/profiling"), Path("reports/profiling")))
        self.assertIn("[profiled] contrato", output)
        self.assertIn("2 sheets, 12 rows, 3 columns", output)
        self.assertIn("Profile summary", output)
        self.assertEqual("", self.capture(lambda: present_profile(summary, Path("downloads.json"), Path("data/profiling"), Path("reports/profiling"), quiet=True)))
