import base64
import io
import pathlib
import sys
import unittest
import zipfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from source_pack_check import decode_source_pack


def make_zip_b64() -> str:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("scripts/main.gd", "extends Node\n")
    return base64.b64encode(buffer.getvalue()).decode("ascii")


class SourcePackCheckTests(unittest.TestCase):
    def test_accepts_complete_zip(self):
        self.assertTrue(decode_source_pack(make_zip_b64()).startswith(b"PK"))

    def test_rejects_missing_base64_padding_or_truncation(self):
        with self.assertRaisesRegex(ValueError, "remainder"):
            decode_source_pack(make_zip_b64().rstrip("=")[:-1])

    def test_rejects_invalid_base64_character(self):
        with self.assertRaisesRegex(ValueError, "not valid Base64"):
            decode_source_pack("!!!!")

    def test_rejects_base64_that_is_not_a_zip(self):
        with self.assertRaisesRegex(ValueError, "not a complete"):
            decode_source_pack(base64.b64encode(b"not a zip archive").decode("ascii"))


if __name__ == "__main__":
    unittest.main()
