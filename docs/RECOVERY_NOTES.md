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


## 2026-12-28 automated preflight workflow

- Added `.github/workflows/project-preflight.yml`. GitHub Actions now runs the existing offline project/source/movement validator and discovers/runs all `tools/test_*.py` unit tests on pushes to `main`, pull requests, and manual dispatch.
- Updated README setup notes to describe the workflow.
- Repository writes confirmed on `main`: workflow commit `7ed208cc049bf70b31725d96c3804467cd192197`; README commit `afd1c29e23ee6c2c53f7c658cf9893e4de2af106`.
- The workflow has not yet reported a run for the README commit at the time of this note. No passing CI result is claimed. This change creates repeatable hosted checks; it does not prove in-engine movement.
- The original Unity player archive is not present in the repository tree or current run workspace. The embedded source pack contains the extractor and replacement asset generator, but no actual Unity build archive was supplied here. No authentic Unity models, textures, or audio were extracted in this run.
- Godot headless validation was not run in this environment; no Godot executable was available to invoke.


## 2026-12-29 CI diagnostic improvement

- Inspected the latest GitHub Actions run (run 52334316802, commit 7ed208c). The project validator passed 18 configuration checks, then failed when strict Base64 decoding found the embedded `tools/source_pack.zip.b64` malformed (20,889 non-padding characters; invalid Base64 length). This means the embedded GDScript could not be inspected by CI, and a clean checkout cannot reliably restore the source pack until it is replaced with a verified archive.
- Updated `.github/workflows/project-preflight.yml` so the independent Python regression test step runs with `if: always()`. A project/source-pack validation failure no longer causes the launcher regression tests to be skipped; the overall job still correctly fails if either step fails.
- Updated README setup notes with the exact recovery warning. No original Unity archive was present in the repository tree; no original assets were extracted. Godot headless and interactive movement tests remain unverified.
- This is a CI diagnostics/reliability improvement, not a gameplay movement fix.


## 2026-12-30 source-pack integrity diagnostics

- Re-fetched the current `main` tree and inspected `tools/source_pack.zip.b64`. Its non-whitespace length is 20,891 characters (length modulo four is 3), so strict Base64 decoding fails.
- For diagnosis only, adding the missing Base64 padding decodes 15,666 bytes, but the resulting bytes do not contain a ZIP end-of-central-directory record. The archive is therefore truncated/corrupt; this is not a padding-only repair.
- Added `tools/source_pack_check.py`, a reusable strict decoder that validates Base64 length, ZIP readability and member CRCs before source restoration.
- Updated `tools/validate_project.py` to use the helper and report a specific source-pack integrity failure instead of a generic decode error.
- Added four regression tests covering a valid ZIP, truncated Base64, invalid Base64 characters and non-ZIP bytes.
- Tests run in this change: `python -m unittest discover -s tools -p "test_*.py" -v`. The expected test suite verifies the helper's acceptance/rejection behavior; the existing broken repository payload remains intentionally reported as invalid by project preflight.
- No `scripts/main.gd` could be recovered from the current pack. No movement fix or Godot headless test is claimed. No original Unity archive is present in the repository tree, so no authentic Unity models, textures or sounds were extracted.


## 2026-12-31 safe source restore preflight

- Updated `scripts/restore_source.ps1` to invoke the strict Python source-pack validator before writing the decoded ZIP or extracting files.
- The restore script now checks that the validator exists, checks that Python is available, and stops with a clear error if validation fails. This prevents a malformed embedded archive from being written or partially extracted during recovery.
- Added a command-line entry point to `tools/source_pack_check.py` so the same strict Base64, ZIP directory and member-CRC checks can be used by the PowerShell restore script.
- Added four static regression tests verifying validator invocation, exit-code handling, validation-before-write/extract ordering and the failure message.
- The current embedded archive remains corrupt; this improvement intentionally stops restoration cleanly and does not repair or replace the missing GDScript. Python tests can verify the ordering and helper behavior, but PowerShell execution, Godot headless validation, in-game movement and Unity asset extraction were not performed in this run.


## 2027-01-01 missing main scene script recovery

- Re-inspected the live main tree. scenes/main.tscn referenced res://scripts/main.gd, but that target file did not exist in the repository. This meant the project scene could not load its declared script even before any movement code could execute.
- Added scripts/main.gd as a minimal first-person recovery controller. It creates a CharacterBody3D player with a capsule collider and camera, a simple collidable shelter room, runtime WASD InputMap bindings, direct WASD/arrow-key polling, sprint, jump, mouse look with pitch clamping, and Escape/click mouse capture.
- Added tools/test_first_person_controller.py with static regression checks for the scene-to-script path, player body/collision/move_and_slide, WASD and arrow-key support, mouse look, jump and sprint.
- The Python test file was added to the repository; its checks are static source checks and do not prove GDScript parsing or live physics behavior.
- The local run environment did not have Godot available. An attempt to install a GDScript parser package failed because package-index network resolution was unavailable. Therefore no Godot headless parse or interactive movement test is claimed.
- This is a minimal recovery controller, not the missing full drill/diagnostics storyline. The embedded source pack remains corrupt and is not used by the new scene.
- No Unity player archive or UnityPy extractor implementation is present in the current Git tree. No original Unity models, textures, or sounds were extracted. The new room uses procedural geometry and flat materials only.


## 2027-01-01 preflight now prefers the checked-in scene script

- Updated tools/validate_project.py after confirming the recovered scripts/main.gd is directly present and referenced by scenes/main.tscn. The validator now checks the actual checked-in controller (CharacterBody3D, movement, mouse-look, jump, sprint and arrow-key paths) instead of requiring the corrupt embedded ZIP to contain the source.
- The embedded ZIP integrity problem remains visible as a WARN, but it no longer blocks a project checkout that has a valid main scene script. Missing main script or broken scene/config paths remain hard failures.
- The GitHub Actions run triggered by the earlier controller-test commit completed with the project preflight failing and the Python regression-test step succeeding. That run predates this validator adjustment; a passing run for the updated validator has not yet been observed.


## 2027-01-01 hosted preflight result

- GitHub Actions run #13 for commit 51053b588861610d2f51523b9c78b9308906145c completed successfully on 2027-01-01. Both the project preflight step and the Python regression-test step passed.
- This is CI/static validation only. The runner did not execute a Godot editor/runtime binary, so GDScript parser validation and interactive movement/physics remain unverified.


## 2027-01-02 jump input regression fix

- Removed the continuously-held physical Space-key check from the grounded jump branch. Jump now relies on the existing `jump` InputMap action's `is_action_just_pressed` edge, so a held Space key does not automatically trigger another jump on landing.
- Added a regression test and preflight assertion that require edge-triggered jump input and reject the old held-key condition.
- Static source-level checks are the intended automated coverage. This run does not claim Godot engine parsing or interactive movement verification; those require a Godot 4 executable and an actual play test.
- The Unity player archive and `tools/extract_unity_assets.py` remain absent from the current Git tree; no original Unity models, textures, or audio were extracted or integrated.
