class_name Joystick
extends Control
## Floating joystick. It appears where a thumb lands on the left half of the
## screen, and `push` says which way and how far that thumb is pushed.

## How far the thumb moves for a full push. 110 is about 10 mm on a Pixel 10a.
@export var radius := 110.0
## Pushes smaller than this part of the radius are ignored, so a resting thumb
## does not make the player creep.
@export_range(0.0, 0.5) var dead_zone := 0.12

## Direction and strength, from length 0 (nothing) to 1 (full push).
var push := Vector2.ZERO

var _finger := -1
var _center := Vector2.ZERO
var _thumb := Vector2.ZERO


# Unhandled input, so buttons on the screen get their touches first.
func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		if event.pressed and not event.canceled:
			if _finger == -1 and event.position.x < size.x * 0.5:
				_finger = event.index
				_center = event.position
				_move_thumb(event.position)
		elif event.index == _finger:
			_release()
	elif event is InputEventScreenDrag and event.index == _finger:
		_move_thumb(event.position)


# A phone call, app switch or the settings menu can swallow the moment the thumb lifts.
func _notification(what: int) -> void:
	if what in [NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_PAUSED]:
		_release()


func _move_thumb(at: Vector2) -> void:
	_thumb = at
	# When the thumb slides past the edge the joystick comes along, so turning
	# around always takes the same small movement.
	var offset := _thumb - _center
	if offset.length() > radius:
		_center = _thumb - offset.limit_length(radius)
		offset = _thumb - _center
	var strength := minf(offset.length() / radius, 1.0)
	push = offset.normalized() * strength if strength > dead_zone else Vector2.ZERO
	queue_redraw()


func _release() -> void:
	_finger = -1
	push = Vector2.ZERO
	queue_redraw()


func _draw() -> void:
	if _finger == -1:
		return
	draw_circle(_center, radius, Color(1, 1, 1, 0.12))
	draw_arc(_center, radius, 0.0, TAU, 64, Color(1, 1, 1, 0.45), 4.0, true)
	draw_circle(_thumb, radius * 0.42, Color(1, 1, 1, 0.65))
