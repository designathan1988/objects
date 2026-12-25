class_name DemoCamera
extends Camera3D
## Flies: W A S D, Q down, E up, Shift faster, the wheel sets the speed; hold the right button to look round.

var speed: float = 4.0

var _turn: Vector2 = Vector2.ZERO


func look_from(eye: Vector3, target: Vector3) -> void:
	look_at_from_position(eye, target)
	_turn = Vector2(rotation.x, rotation.y)


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT):
		var moved: InputEventMouseMotion = event
		_turn.x = clampf(_turn.x - moved.relative.y * 0.003, -1.5, 1.5)
		_turn.y -= moved.relative.x * 0.003
		rotation = Vector3(_turn.x, _turn.y, 0.0)
	elif event is InputEventMouseButton:
		var button: InputEventMouseButton = event
		if button.pressed and button.button_index == MOUSE_BUTTON_WHEEL_UP:
			speed = minf(speed * 1.2, 60.0)
		elif button.pressed and button.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			speed = maxf(speed / 1.2, 0.3)


func _process(delta: float) -> void:
	var way: Vector3 = Vector3(_pressed(KEY_D) - _pressed(KEY_A), _pressed(KEY_E) - _pressed(KEY_Q), _pressed(KEY_S) - _pressed(KEY_W))
	if way != Vector3.ZERO:
		position += basis * way.normalized() * speed * (3.0 if Input.is_key_pressed(KEY_SHIFT) else 1.0) * delta


static func _pressed(key: Key) -> float:
	return 1.0 if Input.is_physical_key_pressed(key) else 0.0
