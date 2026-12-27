# Recovery and implementation notes

The uploaded archive is a Unity 2020.3.32f1 Windows player with compiled `Assembly-CSharp.dll`, level data and serialized asset/resource files. It does not contain the original Unity editor project or developer C# source.

## Current Godot reconstruction

- The title screen enters the workshop immediately. WASD uses runtime InputMap bindings plus direct physical/logical key checks; the player is a CharacterBody3D with floor snapping.
- The room includes structural ribs, cable runs, coolant lines, ventilation, parts storage, gauges, a tool board, fire extinguisher, pressure valve, floor drain, conduit, work lights and signage.
- PBR fallback maps cover painted concrete, floor plate, brushed metal, dark steel and hazard paint.
- Replacement audio covers room hum, footsteps, object handling, terminal feedback, drill operation and security alarm.
- A static validator checks scene/config paths, movement wiring and expected generated assets.

## Original-asset recovery

`tools/extract_unity_assets.py` exports Unity Texture2D/Sprite, AudioClip and Mesh objects using UnityPy. It has not been run in this environment because UnityPy could not be installed without network access. The present PBR textures and sound effects are replacement assets, not claimed originals. Run the extractor, inspect its report and match actual models/textures/audio to the workshop before replacing fallback objects.

## Validation

The offline project/path and asset sanity checker passed in the packaging environment. A Godot executable was not available here, so engine-side script parsing and in-game movement tests have not been run.


## 2026-12-26 movement fallback update

- Added physical arrow-key bindings to the four existing movement InputMap actions, keeping WASD unchanged. This provides a second keyboard control path if the user's WASD keys/layout are unavailable.
- This is a project input-map change; no claim is made that first-person movement was tested in the Godot runtime. Godot is not installed in the current execution environment.
- Original Unity asset extraction remains blocked in this run: the original player archive is not present in the current mounted files, and UnityPy is not installed. No extraction report or previews were generated; the existing procedural materials and replacement audio remain clearly labelled as replacements.


## 2026-12-27 Unity extractor launcher fix

- Fixed `tools/extract_unity_assets.ps1`: PowerShell requires a script-level `param()` block to precede executable statements; the old wrapper set `$ErrorActionPreference` first and could fail to parse.
- The wrapper now resolves the requested Unity source before installing UnityPy, checks for the extractor and requirements files, and propagates dependency/extractor exit codes.
- Added four Python static regression tests for parameter ordering, early path resolution, required-file checks, and exit-code propagation.
- Tests run in this environment: `python -m unittest tools/test_extractor_launcher.py` — 4 passed.
- PowerShell itself and Godot were not available in this environment, and the original Unity player archive was not present in the mounted workspace. No actual PowerShell execution, Godot runtime test, Unity extraction report, or authentic asset export is claimed.
