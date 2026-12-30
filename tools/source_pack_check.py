"""Strict validation helpers for the embedded source ZIP."""
from __future__ import annotations

import base64
import binascii
import io
import zipfile


def decode_source_pack(encoded_text: str) -> bytes:
    """Decode and fully validate a Base64 ZIP archive.

    Rejects malformed Base64, truncated ZIP containers, and corrupt members
    before callers try to restore source files.
    """
    encoded = "".join(encoded_text.split())
    if not encoded:
        raise ValueError("source pack is empty")
    if len(encoded) % 4:
        raise ValueError(
            f"source pack Base64 length is {len(encoded)} characters "
            f"(remainder {len(encoded) % 4}); payload is truncated or padding is missing"
        )
    try:
        archive_bytes = base64.b64decode(encoded, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ValueError(f"source pack is not valid Base64: {exc}") from exc

    try:
        with zipfile.ZipFile(io.BytesIO(archive_bytes)) as archive:
            bad_member = archive.testzip()
            if bad_member is not None:
                raise ValueError(f"source pack ZIP member failed CRC validation: {bad_member}")
            if not archive.namelist():
                raise ValueError("source pack ZIP contains no files")
    except (zipfile.BadZipFile, EOFError) as exc:
        raise ValueError(f"source pack is not a complete, readable ZIP archive: {exc}") from exc
    return archive_bytes
