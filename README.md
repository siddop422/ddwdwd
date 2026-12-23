# The Other Side — Godot reconstruction

This repository contains a Godot 4 clean-room reconstruction based on recoverable metadata from the supplied Unity Windows build.

## Prepare the project

The source script is stored as `scripts/main.gd.gz` to keep the Git repository compact. On Windows, run:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\restore_source.ps1
```

Then import `project.godot` in Godot 4.3+ and press F5.

Controls: WASD move, mouse look, E interact, Q drop, Shift run, Space jump, Esc release/recapture mouse.

The Unity archive was built with Unity 2020.3.32f1 and contained `Assembly-CSharp.dll` plus serialized Unity data, not the original Unity editor project or developer source. This is a new Godot implementation of the recovered maintenance/drilling structure; it is not the original C# source or original art/audio.