#!/usr/bin/env python3
"""Repair a source-pack base64 file containing one accidentally duplicated character.

A candidate is accepted only when it decodes as a ZIP and every member passes
CRC validation. Ambiguous or more heavily damaged files are left untouched.
"""
from __future__ import annotations

import argparse
import base64
import binascii
import hashlib
import io
import pathlib
import re
import sys
import zipfile


def validated_zip(encoded: str) -> bytes | None:
    try:
        raw = base64.b64decode(encoded, validate=True)
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            if archive.testzip() is None:
                return raw
    except (binascii.Error, ValueError, zipfile.BadZipFile, OSError):
        return None
    return None


def repair_text(text: str) -> tuple[str, bool]:
    encoded = re.sub(r"\s+", "", text)
    raw = validated_zip(encoded)
    if raw is not None:
        return encoded, False

    # This narrowly handles the observed failure mode: one extra base64
    # character, which leaves the non-padding data length at 1 modulo 4.
    payload = encoded.rstrip("=")
    padding = encoded[len(payload):]
    if len(payload) % 4 != 1 or len(padding) > 2:
        raise ValueError("not a valid pack and not the supported one-character corruption")

    candidates: dict[str, str] = {}
    for index in range(len(payload)):
        candidate = payload[:index] + payload[index + 1:] + padding
        candidate_raw = validated_zip(candidate)
        if candidate_raw is not None:
            digest = hashlib.sha256(candidate_raw).hexdigest()
            candidates.setdefault(digest, candidate)

    if len(candidates) != 1:
        raise ValueError(
            f"expected exactly one CRC-valid repaired ZIP, found {len(candidates)}; "
            "original file left unchanged"
        )
    return next(iter(candidates.values())), True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pack", nargs="?", default="tools/source_pack.zip.b64")
    args = parser.parse_args()
    path = pathlib.Path(args.pack)
    original = path.read_text(encoding="ascii")
    try:
        repaired, changed = repair_text(original)
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    if changed:
        path.write_text(repaired + "\n", encoding="ascii", newline="\n")
        print(f"REPAIRED: {path} (unique CRC-valid ZIP recovered)")
    else:
        print(f"OK: {path} is already a valid ZIP")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
