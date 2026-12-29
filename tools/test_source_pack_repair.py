"""Tests for safe single-character source-pack repair."""
import base64
import io
import unittest
import zipfile

from repair_source_pack import repair_text


def make_zip() -> str:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("scripts/main.gd", "extends Node\n")
        archive.writestr("tools/helper.py", "print('ok')\n")
    return base64.b64encode(buffer.getvalue()).decode("ascii")


class SourcePackRepairTests(unittest.TestCase):
    def test_valid_pack_is_unchanged(self):
        encoded = make_zip()
        self.assertEqual(repair_text(encoded), (encoded, False))

    def test_recovers_one_inserted_character(self):
        encoded = make_zip()
        damaged = encoded[:19] + encoded[19] + encoded[19:]
        repaired, changed = repair_text(damaged)
        self.assertTrue(changed)
        self.assertEqual(repaired, encoded)

    def test_refuses_truncated_or_ambiguous_input(self):
        with self.assertRaises(ValueError):
            repair_text("not-a-valid-pack")


if __name__ == "__main__":
    unittest.main(verbosity=2)
