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
