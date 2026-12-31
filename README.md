# The Other Side — Godot 4 reconstruction

A clean-room Godot implementation based on recoverable metadata from the supplied Unity player. This is not the original developer's C# source or original Unity art/audio.

## First-time setup from this Git checkout

1. Open PowerShell in the repository folder.
2. Restore the raw GDScript and utility sources from the source pack:
   `powershell -ExecutionPolicy Bypass -File .\\scripts\\restore_source.ps1`
   The restore script validates the Base64 and complete ZIP before writing or extracting anything; a corrupt archive stops safely.
3. Run the offline source and movement preflight:
   `python tools\\validate_project.py`
4. Generate the procedural replacement textures and WAV effects:
   `python tools\\generate_replacement_assets.py`
5. Import `project.godot` in Godot 4.3+ and press F5.

The downloadable project ZIP supplied in ChatGPT already includes the raw `main.gd`, texture maps and OGG sounds; these restore/generate steps are for a fresh Git checkout.

## Controls

- WASD or Arrow Keys move; mouse look
- E interact / pick up / use
- Q drop held item
- Shift run; Space jump
- Esc release or recapture mouse
- Click **ENTER WORKSHOP** or press Enter once from the title screen

## Included improvements

- Arrow-key movement bindings added as an alternate control path alongside WASD
- Direct title-to-gameplay start (no second briefing screen blocking movement)
- Redundant WASD paths via runtime InputMap actions and physical/logical key polling
- Player capsule/floor snap adjustments
- More industrial interior dressing: ceiling ribs, coolant pipe, cable conduit, ventilation, parts cabinet, tool board, floor drain, extinguisher, pressure valve, work lights, gauges, warning surfaces and signage
- Replacement PBR textures and replacement sound effects
- UnityPy extractor for source Unity Texture2D/Sprite, AudioClip and Mesh data
- Offline project/path validator and standard-library asset generator
- GitHub Actions preflight on pushes to `main`, pull requests and manual runs; the Python regression tests run even when project preflight fails, so independent failures remain visible

## Recovering actual source-game assets

Install the extractor dependency and run:
`python -m pip install -r tools/requirements-extractor.txt`
`python tools/extract_unity_assets.py "The Other Side.zip"`

Only files actually exported by that tool should be described as original. Until UnityPy extraction has been run and assets matched to scene objects, the included textures and sounds remain replacement assets.

## Unity extraction launcher reliability

The PowerShell wrapper declares its `param()` block before executable statements (required by PowerShell), resolves the supplied Unity source before attempting package installation, checks that the extractor and requirements files exist, and propagates pip/Python exit codes.

Run the launcher regression checks with:
`python -m unittest tools/test_extractor_launcher.py`

These are static launcher checks; they do not replace a real PowerShell execution or a Unity asset extraction run.

## Current checkout recovery warning (2026-12-30)

The embedded source pack is still damaged. The current Base64 file contains 20,891 non-whitespace characters, which is not a valid padded Base64 length. Adding the single missing padding character permits byte decoding but does not restore a complete ZIP central directory. The source validator now reports this explicitly and has regression tests for valid archives, truncated Base64, invalid characters and non-ZIP payloads.

Run the source-pack unit tests with:
`python -m unittest discover -s tools -p "test_*.py" -v`

Do not assume a clean Git checkout can restore the playable GDScript until a verified replacement archive is committed. First-person movement cannot be re-tested from the missing script.
