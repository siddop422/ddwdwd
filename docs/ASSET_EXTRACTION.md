# Importing original interior assets

The Unity player contains serialized `.assets`, `.resS` and `.resource` files. The extractor uses UnityPy to interpret their serialized objects.

1. Install dependencies with `python -m pip install -r tools/requirements-extractor.txt`.
2. Run `python tools/extract_unity_assets.py "The Other Side.zip"`.
3. Review `assets/unity_extraction_report.json` and inspect files under `assets/extracted_models`, `assets/extracted_textures` and `assets/extracted_audio`.
4. Match genuine models/textures/audio to the room, accounting for Unity scale, pivot, UV and material differences.

An OBJ export does not reconstruct the original Unity scene hierarchy, colliders, animation controllers or material settings. Do not call fallback/generated files original assets.
