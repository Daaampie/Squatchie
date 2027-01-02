class_name Sunbeams
extends MultiMeshInstance3D
## Beams of sunlight that fall between the trees. They stand still in the forest, and
## only the ones around the camera are there.

## The middle of the view lies this far in front of the camera.
const AHEAD := 9.0
## One beam in every square of this size, in meters.
const SQUARE := 4.5
const WIDE := 7
const DEEP := 5

var _shown := Vector2i.MAX
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	multimesh = multimesh.duplicate()
	multimesh.instance_count = WIDE * DEEP
	# The shader puts the beams in their place, so Godot can't see how big they are.
	custom_aabb = AABB(Vector3(-40, -5, -40), Vector3(80, 30, 80))


func _process(_delta: float) -> void:
	var eye := get_viewport().get_camera_3d().global_position
	var middle := Vector2i(roundi(eye.x / SQUARE), roundi((eye.z - AHEAD) / SQUARE))
	if middle == _shown:
		return
	_shown = middle
	global_position = Vector3(middle.x * SQUARE, 0.0, middle.y * SQUARE)
	for i in WIDE * DEEP:
		var square := middle + Vector2i(i % WIDE - WIDE / 2, i / WIDE - DEEP / 2)
		# The same square always gets the same beam.
		_rng.seed = hash(square)
		var at := Vector3(square.x + _rng.randf_range(-0.4, 0.4), 0.0, square.y + _rng.randf_range(-0.4, 0.4)) * SQUARE
		var size := Vector3(_rng.randf_range(0.6, 1.9), _rng.randf_range(6.0, 9.5), _rng.randf_range(0.15, 1.0))
		multimesh.set_instance_transform(i, Transform3D(Basis.from_scale(size), at - global_position))


## `from` is where they come from: steeper than the real sun, or they lie flat on the
## screen. `color` is black when there are no beams.
func shine(from: Vector3, color: Color) -> void:
	visible = color.get_luminance() > 0.004
	var paint := multimesh.mesh.surface_get_material(0) as ShaderMaterial
	paint.set_shader_parameter(&"from", from.normalized())
	paint.set_shader_parameter(&"color", color)
