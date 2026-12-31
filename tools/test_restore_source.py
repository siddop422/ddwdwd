"""Regression tests for safe source restoration ordering."""
import pathlib
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "restore_source.ps1"


class RestoreSourceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = SCRIPT.read_text(encoding="utf-8")

    def test_calls_strict_python_validator(self):
        self.assertIn("source_pack_check.py", self.source)
        self.assertIn("& $Python.Source $Validator $EncodedPack", self.source)

    def test_checks_validator_exit_code(self):
        self.assertIn("if ($LASTEXITCODE -ne 0)", self.source)

    def test_validation_precedes_archive_write_and_extract(self):
        validation = self.source.index("& $Python.Source $Validator $EncodedPack")
        write = self.source.index("[System.IO.File]::WriteAllBytes")
        extract = self.source.index("Expand-Archive")
        self.assertLess(validation, write)
        self.assertLess(validation, extract)

    def test_failure_message_promises_no_partial_restore(self):
        self.assertIn("no files were restored", self.source)


if __name__ == "__main__":
    unittest.main()
