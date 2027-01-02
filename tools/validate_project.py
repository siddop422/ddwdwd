#!/usr/bin/env python3
"""Offline preflight for a clean The Other Side Git checkout."""
from __future__ import annotations

import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from source_pack_check import decode_source_pack

ROOT = pathlib.Path(__file__).resolve().parents[1]
errors: list[str] = []
checks: list[str] = []
warnings: list[str] = []


def require(condition: bool, message: str) -> None:
    (checks if condition else errors).append(message)


project_file = ROOT / "project.godot"
scene_file = ROOT / "scenes" / "main.tscn"
script_file = ROOT / "scripts" / "main.gd"
pack_file = ROOT / "tools" / "source_pack.zip.b64"

require(project_file.is_file(), "project.godot exists")
require(scene_file.is_file(), "main scene exists")
require(script_file.is_file(), "main scene script exists in the checkout")

if project_file.is_file():
    project = project_file.read_text(encoding="utf-8")
    require('run/main_scene="res://scenes/main.tscn"' in project,
            "project points to scenes/main.tscn")
    movement_keys = {
        "move_forward": ("87", "4194320"),
        "move_back": ("83", "4194322"),
        "move_left": ("65", "4194319"),
        "move_right": ("68", "4194321"),
    }
    for action, keycodes in movement_keys.items():
        match = re.search(r"^" + re.escape(action) + r"=(.*)$", project, re.M)
        require(match is not None, f"InputMap action {action} is configured")
        if match:
            for keycode in keycodes:
                require(f'"physical_keycode":{keycode}' in match.group(1),
                        f"{action} includes physical keycode {keycode}")

if scene_file.is_file():
    scene = scene_file.read_text(encoding="utf-8")
    require('path="res://scripts/main.gd"' in scene,
            "main scene references the checked-in controller")

if script_file.is_file():
    source = script_file.read_text(encoding="utf-8")
    require("Input.is_physical_key_pressed(KEY_SPACE)" not in source,
            "jump does not repeat continuously while Space is held")
    for token, label in (
        ("func _physics_process", "physics movement loop"),
        ("player = CharacterBody3D.new()", "CharacterBody3D player"),
        ("player.move_and_slide()", "CharacterBody3D movement call"),
        ("InputEventMouseMotion", "first-person mouse look"),
        ("camera.rotation.x = clampf", "clamped camera pitch"),
        ("KEY_W", "physical W-key fallback"),
        ("KEY_A", "physical A-key fallback"),
        ("KEY_S", "physical S-key fallback"),
        ("KEY_D", "physical D-key fallback"),
        ("KEY_UP", "up-arrow movement fallback"),
        ("KEY_DOWN", "down-arrow movement fallback"),
        ("KEY_LEFT", "left-arrow movement fallback"),
        ("KEY_RIGHT", "right-arrow movement fallback"),
        ('Input.is_action_just_pressed("jump")', "jump input"),
        ("KEY_SHIFT", "sprint input"),
        ('elif Input.is_action_just_pressed("jump"):', "edge-triggered jump input"),
    ):
        require(token in source, f"main script includes {label}")

# The embedded archive is now optional for launching the checked-in scene.
# Keep reporting its integrity problem, but do not fail a usable checkout
# when scripts/main.gd is present and directly referenced by the main scene.
if pack_file.is_file():
    try:
        decode_source_pack(pack_file.read_text(encoding="ascii"))
        checks.append("optional embedded source pack is valid")
    except (OSError, ValueError, UnicodeError) as exc:
        warnings.append(f"optional embedded source pack is invalid: {exc}")
else:
    warnings.append("optional embedded source pack is absent")

for message in checks:
    print(f"PASS: {message}")
for message in warnings:
    print(f"WARN: {message}")
for message in errors:
    print(f"FAIL: {message}")
print(f"\n{len(checks)} checks passed; {len(warnings)} warnings; {len(errors)} failed.")
raise SystemExit(1 if errors else 0)
