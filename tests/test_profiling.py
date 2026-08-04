import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

from openpyxl import Workbook

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from public_procurement.pipeline.profiling import ProfileError, _safe_source, profile_entry, run_profile


class ProfilingTests(unittest.TestCase):
    def test_profiles_title_blank_rows_duplicate_headers_and_excel_dates(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); source = root / "data/raw/example.xlsx"; source.parent.mkdir(parents=True)
            book = Workbook(); sheet = book.active; sheet.title = "Datos"; sheet.append(["Título"]); sheet.append([]); sheet.append(["Código", "Código", "Fecha", "Monto"]); sheet.append(["A1", "A1", __import__('datetime').date(2025, 1, 1), 10]); sheet.append([" A2 ", "", None, 20]); book.create_sheet("Vacía"); book.save(source)
            digest = hashlib.sha256(source.read_bytes()).hexdigest()
            entry = {"dataset_id": "ejemplo", "year": 2025, "relative_path": "data/raw/example.xlsx", "observed_filename": "example.xlsx", "sha256": digest}
            profile = profile_entry(entry, root, 2025); main = profile["sheets"][0]
            self.assertEqual(3, main["header"]["row"]); self.assertTrue(main["columns"][0]["header_duplicate"]); self.assertTrue(main["columns"][2]["date_hint"]); self.assertTrue(main["columns"][3]["amount_hint"]); self.assertEqual(2, len(profile["sheets"]))
            bad = dict(entry); bad["relative_path"] = "../escape.xlsx"
            with self.assertRaises(ProfileError): _safe_source(bad, root)

    def test_rejects_download_manifest_for_a_different_year(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            manifest = root / "downloads.json"
            manifest.write_text('{"year": 2025, "downloads": []}', encoding="utf-8")
            self.assertEqual(2, run_profile(manifest, 2024, root, root / "profiles", root / "reports"))
