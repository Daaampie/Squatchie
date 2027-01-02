class_name Fireflies
extends MultiMeshInstance3D
## Fireflies at night, in the open spots between the trees and along the river. They hang
## still in the forest, and only the ones around the camera are there. The shader makes
## them wander and blink, so the game itself has nothing to do.

## The middle of the view lies this far in front of the camera.
const AHEAD := 8.0
## Every square of this size, in meters, can have a few.
const SQUARE := 3.0
const WIDE := 9
const DEEP := 7
const EACH := 3
## This part of the squares has them, so they come in groups.
const MANY := 0.45

@export var daylight: Daylight

var _shown := Vector2i.MAX
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	multimesh = multimesh.duplicate()
	multimesh.instance_count = WIDE * DEEP * EACH
	# The shader moves them, so Godot can't see where they are.
	custom_aabb = AABB(Vector3(-20, -3, -16), Vector3(40, 8, 32))


func _process(_delta: float) -> void:
	# They wake up when the sunset is over.
	visible = daylight.outdoors and daylight.look_at_time(daylight.time).night > 0.45
	if not visible:
		return
	var eye := get_viewport().get_camera_3d().global_position
	var middle := Vector2i(roundi(eye.x / SQUARE), roundi((eye.z - AHEAD) / SQUARE))
	if middle == _shown:
		return
	_shown = middle
	global_position = Vector3(middle.x * SQUARE, 0.0, middle.y * SQUARE)
	for i in WIDE * DEEP:
		var square := middle + Vector2i(i % WIDE - WIDE / 2, i / WIDE - DEEP / 2)
		# The same square always has the same ones, but every night others.
		_rng.seed = hash([square, daylight.day])
		var here := _rng.randf() < MANY
		for k in EACH:
			var at := Vector3(square.x + _rng.randf_range(-0.5, 0.5), 0.0, square.y + _rng.randf_range(-0.5, 0.5)) * SQUARE
			at.y = _rng.randf_range(0.35, 1.7)
			var size := _rng.randf_range(0.7, 1.15) if here else 0.0
			multimesh.set_instance_transform(i * EACH + k, Transform3D(Basis.from_scale(Vector3.ONE * size), at - global_position))
