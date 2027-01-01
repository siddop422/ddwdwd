extends Node3D

## Minimal first-person recovery controller for the clean Git checkout.
## The previous main scene referenced this missing script, so the project could not start.

const WALK_SPEED: float = 4.2
const RUN_SPEED: float = 6.2
const JUMP_SPEED: float = 5.0
const GRAVITY: float = 18.0
const MOUSE_SENSITIVITY: float = 0.0022

var player: CharacterBody3D
var camera: Camera3D
var controls_label: Label
var mouse_captured: bool = true


func _ready() -> void:
	_configure_inputs()
	_build_room()
	_build_player()
	_build_hud()
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _configure_inputs() -> void:
	var bindings: Dictionary = {
		"move_forward": KEY_W,
		"move_back": KEY_S,
		"move_left": KEY_A,
		"move_right": KEY_D,
		"jump": KEY_SPACE
	}
	for action_name: String in bindings:
		if not InputMap.has_action(action_name):
			InputMap.add_action(action_name)
		var key_code: int = bindings[action_name]
		var found: bool = false
		for event: InputEvent in InputMap.action_get_events(action_name):
			if event is InputEventKey and (event as InputEventKey).physical_keycode == key_code:
				found = true
				break
		if not found:
			var key_event: InputEventKey = InputEventKey.new()
			key_event.physical_keycode = key_code
			InputMap.action_add_event(action_name, key_event)


func _build_room() -> void:
	_add_box("Concrete floor", Vector3(0.0, -0.2, 0.0), Vector3(16.0, 0.4, 16.0), Color(0.25, 0.29, 0.29))
	_add_box("Back wall", Vector3(0.0, 2.5, -8.0), Vector3(16.0, 5.0, 0.35), Color(0.34, 0.38, 0.37))
	_add_box("Front wall", Vector3(0.0, 2.5, 8.0), Vector3(16.0, 5.0, 0.35), Color(0.34, 0.38, 0.37))
	_add_box("Left wall", Vector3(-8.0, 2.5, 0.0), Vector3(0.35, 5.0, 16.0), Color(0.30, 0.34, 0.34))
	_add_box("Right wall", Vector3(8.0, 2.5, 0.0), Vector3(0.35, 5.0, 16.0), Color(0.30, 0.34, 0.34))
	_add_box("Ceiling", Vector3(0.0, 5.0, 0.0), Vector3(16.0, 0.3, 16.0), Color(0.12, 0.16, 0.17))
	_add_box("Workbench", Vector3(0.0, 0.85, -3.0), Vector3(4.0, 0.18, 1.2), Color(0.12, 0.17, 0.18))
	_add_box("Workbench legs", Vector3(0.0, 0.4, -3.0), Vector3(3.7, 0.9, 0.12), Color(0.20, 0.24, 0.24))
	var light: OmniLight3D = OmniLight3D.new()
	light.position = Vector3(0.0, 4.2, 0.0)
	light.light_color = Color(0.78, 0.86, 0.83)
	light.light_energy = 2.0
	light.omni_range = 12.0
	add_child(light)


func _add_box(box_name: String, box_position: Vector3, box_size: Vector3, box_color: Color) -> void:
	var body: StaticBody3D = StaticBody3D.new()
	body.name = box_name
	body.position = box_position
	var mesh_instance: MeshInstance3D = MeshInstance3D.new()
	var box_mesh: BoxMesh = BoxMesh.new()
	box_mesh.size = box_size
	mesh_instance.mesh = box_mesh
	var material: StandardMaterial3D = StandardMaterial3D.new()
	material.albedo_color = box_color
	material.roughness = 0.88
	mesh_instance.material_override = material
	body.add_child(mesh_instance)
	var collision: CollisionShape3D = CollisionShape3D.new()
	var shape: BoxShape3D = BoxShape3D.new()
	shape.size = box_size
	collision.shape = shape
	body.add_child(collision)
	add_child(body)


func _build_player() -> void:
	player = CharacterBody3D.new()
	player.name = "Player"
	player.position = Vector3(0.0, 1.0, 5.0)
	player.floor_snap_length = 0.28
	var capsule_node: CollisionShape3D = CollisionShape3D.new()
	var capsule: CapsuleShape3D = CapsuleShape3D.new()
	capsule.radius = 0.34
	capsule.height = 1.8
	capsule_node.shape = capsule
	player.add_child(capsule_node)
	camera = Camera3D.new()
	camera.name = "FirstPersonCamera"
	camera.position = Vector3(0.0, 0.62, 0.0)
	camera.current = true
	camera.fov = 76.0
	player.add_child(camera)
	add_child(player)


func _build_hud() -> void:
	var layer: CanvasLayer = CanvasLayer.new()
	add_child(layer)
	controls_label = Label.new()
	controls_label.position = Vector2(18.0, 18.0)
	controls_label.text = "WASD / ARROWS move   SHIFT run   SPACE jump   ESC release mouse"
	controls_label.add_theme_color_override("font_color", Color(0.88, 0.92, 0.88))
	controls_label.add_theme_font_size_override("font_size", 16)
	layer.add_child(controls_label)
	var crosshair: Label = Label.new()
	crosshair.text = "+"
	crosshair.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	crosshair.position = Vector2(-8.0, -16.0)
	crosshair.add_theme_color_override("font_color", Color(0.9, 0.95, 0.9))
	crosshair.add_theme_font_size_override("font_size", 24)
	layer.add_child(crosshair)


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and mouse_captured:
		player.rotate_y(-(event as InputEventMouseMotion).relative.x * MOUSE_SENSITIVITY)
		camera.rotate_x(-(event as InputEventMouseMotion).relative.y * MOUSE_SENSITIVITY)
		camera.rotation.x = clampf(camera.rotation.x, -1.35, 1.35)
	elif event is InputEventMouseButton and event.pressed and not mouse_captured:
		_capture_mouse()
	elif event is InputEventKey and event.pressed and event.keycode == KEY_ESCAPE:
		if mouse_captured:
			_release_mouse()
		else:
			_capture_mouse()


func _capture_mouse() -> void:
	mouse_captured = true
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _release_mouse() -> void:
	mouse_captured = false
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


func _physics_process(delta: float) -> void:
	var left_pressed: bool = Input.is_action_pressed("move_left") or Input.is_physical_key_pressed(KEY_A) or Input.is_physical_key_pressed(KEY_LEFT)
	var right_pressed: bool = Input.is_action_pressed("move_right") or Input.is_physical_key_pressed(KEY_D) or Input.is_physical_key_pressed(KEY_RIGHT)
	var forward_pressed: bool = Input.is_action_pressed("move_forward") or Input.is_physical_key_pressed(KEY_W) or Input.is_physical_key_pressed(KEY_UP)
	var back_pressed: bool = Input.is_action_pressed("move_back") or Input.is_physical_key_pressed(KEY_S) or Input.is_physical_key_pressed(KEY_DOWN)
	var move_input: Vector2 = Vector2(float(right_pressed) - float(left_pressed), float(back_pressed) - float(forward_pressed))
	if move_input.length_squared() > 1.0:
		move_input = move_input.normalized()
	var direction: Vector3 = (player.global_transform.basis * Vector3(move_input.x, 0.0, move_input.y)).normalized()
	var sprinting: bool = Input.is_physical_key_pressed(KEY_SHIFT)
	var speed: float = RUN_SPEED if sprinting else WALK_SPEED
	if direction.length_squared() > 0.001:
		player.velocity.x = direction.x * speed
		player.velocity.z = direction.z * speed
	else:
		player.velocity.x = move_toward(player.velocity.x, 0.0, WALK_SPEED * 7.0 * delta)
		player.velocity.z = move_toward(player.velocity.z, 0.0, WALK_SPEED * 7.0 * delta)
	if not player.is_on_floor():
		player.velocity.y -= GRAVITY * delta
	elif Input.is_action_just_pressed("jump") or Input.is_physical_key_pressed(KEY_SPACE):
		player.velocity.y = JUMP_SPEED
	player.move_and_slide()
