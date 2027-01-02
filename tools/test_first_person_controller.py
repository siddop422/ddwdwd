"""Static regression checks for the recovered first-person scene controller."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "scripts" / "main.gd"
SCENE = ROOT / "scenes" / "main.tscn"
PROJECT = ROOT / "project.godot"


class FirstPersonControllerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = SOURCE.read_text(encoding="utf-8")
        cls.scene = SCENE.read_text(encoding="utf-8")
        cls.project = PROJECT.read_text(encoding="utf-8")

    def test_scene_script_resolves_to_restored_file(self):
        self.assertIn('path="res://scripts/main.gd"', self.scene)
        self.assertTrue(SOURCE.is_file())

    def test_character_body_and_collision_are_created(self):
        self.assertIn("player = CharacterBody3D.new()", self.source)
        self.assertIn("capsule_node.shape = capsule", self.source)
        self.assertIn("player.move_and_slide()", self.source)

    def test_wasd_and_arrow_keys_are_supported(self):
        for key in ("KEY_W", "KEY_A", "KEY_S", "KEY_D",
                    "KEY_UP", "KEY_LEFT", "KEY_DOWN", "KEY_RIGHT"):
            self.assertIn(key, self.source)

    def test_mouse_look_and_escape_are_supported(self):
        self.assertIn("InputEventMouseMotion", self.source)
        self.assertIn("camera.rotation.x = clampf", self.source)
        self.assertIn("event.keycode == KEY_ESCAPE", self.source)

    def test_jump_and_sprint_are_supported(self):
        self.assertIn('InputMap.add_action(action_name)', self.source)
        self.assertIn('Input.is_action_just_pressed("jump")', self.source)
        self.assertIn("KEY_SHIFT", self.source)

    def test_jump_requires_a_fresh_press_not_a_held_key(self):
        self.assertIn('elif Input.is_action_just_pressed("jump"):', self.source)
        self.assertNotIn("Input.is_physical_key_pressed(KEY_SPACE)", self.source)

    def test_project_still_uses_existing_main_scene(self):
        self.assertIn('run/main_scene="res://scenes/main.tscn"', self.project)


if __name__ == "__main__":
    unittest.main()
