#!/usr/bin/env python3
"""Offline preflight for a clean The Other Side Git checkout.

The playable GDScript is stored in tools/source_pack.zip.b64 and restored by
scripts/restore_source.ps1. This check validates that source before launch.
"""
from __future__ import annotations

import base64
import configparser
import io
import pathlib
import re
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
errors: list[str] = []
checks: list[str] = []

def require(condition: bool, message: str) -> None:
    (checks if condition else errors).append(message)

project_file = ROOT / "project.godot"
scene_file = ROOT / "scenes" / "main.tscn"
pack_file = ROOT / "tools" / "source_pack.zip.b64"
require(project_file.is_file(), "project.godot exists")
require(scene_file.is_file(), "main scene exists")
require(pack_file.is_file(), "embedded source pack exists")

if project_file.is_file():
    project = project_file.read_text(encoding="utf-8")
    require('run/main_scene="res://scenes/main.tscn"' in project,
            "project points to scenes/main.tscn")
    for action in ("move_forward", "move_back", "move_left", "move_right", "interact", "drop_item"):
        require(re.search(r"^" + re.escape(action) + r"=", project, re.M) is not None,
                f"InputMap action {action} is configured")

if pack_file.is_file():
    try:
        encoded = re.sub(r"\\s+", "", pack_file.read_text(encoding="ascii"))
        archive_bytes = base64.b64decode(encoded, validate=True)
        with zipfile.ZipFile(io.BytesIO(archive_bytes)) as archive:
            names = set(archive.namelist())
            main_name = next((n for n in names if n.endswith("scripts/main.gd")), None)
            require(main_name is not None, "source pack contains scripts/main.gd")
            require(any(n.endswith("tools/generate_replacement_assets.py") for n in names),
                    "source pack contains the replacement asset generator")
            if main_name:
                source = archive.read(main_name).decode("utf-8")
                for token, label in (
                    ("func _physics_process", "physics movement loop"),
                    ("Input.is_physical_key_pressed(KEY_W)", "physical W-key fallback"),
                    ("Input.is_physical_key_pressed(KEY_A)", "physical A-key fallback"),
                    ("Input.is_physical_key_pressed(KEY_S)", "physical S-key fallback"),
                    ("Input.is_physical_key_pressed(KEY_D)", "physical D-key fallback"),
                    ("player.move_and_slide()", "CharacterBody movement call"),
                    ('game_state = "playing"', "gameplay state transition"),
                ):
                    require(token in source, f"source includes {label}")
    except (OSError, ValueError, zipfile.BadZipFile, UnicodeError) as exc:
        errors.append(f"source pack could not be inspected: {exc}")

for message in checks:
    print(f"PASS: {message}")
for message in errors:
    print(f"FAIL: {message}")
print(f"\n{len(checks)} checks passed; {len(errors)} failed.")
raise SystemExit(1 if errors else 0)
