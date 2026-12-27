"""Static regression tests for the PowerShell Unity extractor launcher."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parent


class ExtractorLauncherTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.script = (ROOT / "extract_unity_assets.ps1").read_text(encoding="utf-8")
        cls.normalized = cls.script.replace("\r\n", "\n")

    def test_param_block_is_first_executable_statement(self):
        lines = [line.strip() for line in self.normalized.splitlines() if line.strip()]
        self.assertTrue(lines[0].startswith("param("))
        self.assertLess(lines.index("param("), lines.index("$ErrorActionPreference = 'Stop'"))

    def test_source_is_resolved_before_pip_install(self):
        self.assertIn("Resolve-Path -LiteralPath $UnityArchive", self.script)
        self.assertLess(self.script.index("Resolve-Path -LiteralPath $UnityArchive"),
                        self.script.index("python -m pip install"))

    def test_missing_extractor_and_requirements_fail_early(self):
        self.assertIn("Test-Path -LiteralPath $Extractor -PathType Leaf", self.script)
        self.assertIn("Test-Path -LiteralPath $Requirements -PathType Leaf", self.script)

    def test_exit_codes_are_propagated(self):
        self.assertIn("if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }", self.script)
        self.assertIn("python $Extractor $SourcePath\nexit $LASTEXITCODE", self.script)


if __name__ == "__main__":
    unittest.main(verbosity=2)
