import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from public_procurement.pipeline.__main__ import main


class CliTests(unittest.TestCase):
    def test_download_derives_year_specific_manifest_and_output(self):
        with patch("public_procurement.pipeline.__main__.run_download", return_value=0) as runner, patch.object(sys, "argv", ["pipeline", "download", "--year", "2024"]):
            self.assertEqual(0, main())
        self.assertEqual(Path("data/manifests/source_links_2024.json"), runner.call_args.args[1])
        self.assertEqual(Path("data/manifests/downloads_2024.json"), runner.call_args.args[4])

    def test_download_uses_explicit_manifest(self):
        custom = Path("custom/sources.json")
        with patch("public_procurement.pipeline.__main__.run_download", return_value=0) as runner, patch.object(sys, "argv", ["pipeline", "download", "--year", "2024", "--source-manifest", str(custom)]):
            self.assertEqual(0, main())
        self.assertEqual(custom, runner.call_args.args[1])

    def test_profile_derives_year_specific_download_manifest(self):
        with patch("public_procurement.pipeline.__main__.run_profile", return_value=0) as runner, patch.object(sys, "argv", ["pipeline", "profile", "--year", "2024"]):
            self.assertEqual(0, main())
        self.assertEqual(Path("data/manifests/downloads_2024.json"), runner.call_args.args[0])
