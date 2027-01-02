# The Other Side — Godot 4 recovery build

This repository now contains a **minimal first-person recovery scene**. The previous main scene referenced res://scripts/main.gd, but that script was missing from the Git checkout. The restored controller makes the project start again and provides basic movement, mouse look, jumping, sprinting and a simple procedural shelter room.

This is a recovery baseline, not a claim that the complete earlier drill/diagnostics storyline or original Unity content has been restored.

## Run

1. Install Godot 4.3 or newer.
2. Open project.godot in Godot.
3. Run the project with F5.

The main scene directly references the checked-in scripts/main.gd; no source-pack restore is needed to start this recovery scene.

## Controls

- **WASD or Arrow Keys:** move
- **Mouse:** look around
- **Shift:** sprint
- **Space:** jump
- **Esc:** release or recapture the mouse
- **Click:** recapture the mouse after releasing it

## Movement note

Jumping is edge-triggered: Space must be pressed again for each jump. Holding Space no longer causes repeated automatic hops when the player lands.

## Validation

Run the Python regression suite:

```bash
python -m unittest discover -s tools -p "test_*.py" -v
```

It includes static checks that the main scene points to the restored controller and that movement, mouse look, jump and sprint paths are present. Project preflight now treats the broken embedded source pack as a warning when the checked-in main script is available. These checks do **not** replace Godot's parser or an interactive play test.

When Godot 4 is installed, run a headless import/parse check:

```bash
godot --headless --editor --path . --quit
```

## Known recovery limits

- tools/source_pack.zip.b64 is still corrupt; the strict validator correctly rejects it. Do not run the source restoration script expecting the full previous gameplay to return.
- The complete earlier main.gd gameplay implementation has not been restored. The checked-in script is a smaller recovery controller and simple room.
- The Unity player archive is not in this repository. The Unity extraction Python implementation is also not currently present in the Git tree, so the PowerShell launcher cannot complete extraction.
- No original Unity models, textures or sound effects have been extracted or integrated. The current recovery room uses procedural geometry and flat materials.
- Godot headless validation and interactive movement have not yet been run in this environment.

Only call assets original when they have actually been exported from the Unity files and matched to the intended scene objects.
