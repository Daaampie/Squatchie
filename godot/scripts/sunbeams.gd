class_name Sunbeams
extends MultiMeshInstance3D
## Beams of sunlight that fall between the trees, and not in the open. They stand still
## in the forest, and only the ones around the camera are there.

## The middle of the view lies this far in front of the camera.
const AHEAD := 9.0
## One beam in every square of this size, in meters.
const SQUARE := 3.5
const WIDE := 9
const DEEP := 7
## This part of the squares between the trees has a beam.
const MANY := 0.85

@export var forest: Node3D

# Another number gives other beams.
var _morning := randi()
# The squares with a tree in them.
var _trees := {}
var _shown := Vector2i.MAX
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	for tree: Node3D in forest.get_children():
		_trees[Vector2i(roundi(tree.global_position.x / SQUARE), roundi(tree.global_position.z / SQUARE))] = true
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
		# The same square gets the same beam, until the next morning.
		_rng.seed = hash([square, _morning])
		var at := Vector3(square.x + _rng.randf_range(-0.5, 0.5), 0.0, square.y + _rng.randf_range(-0.5, 0.5)) * SQUARE
		var size := Vector3(lerpf(0.9, 3.2, pow(_rng.randf(), 2.0)), _rng.randf_range(5.5, 10.0), _rng.randf_range(0.4, 1.0))
		if not _between_trees(square) or _rng.randf() > MANY:
			size = Vector3.ZERO
		multimesh.set_instance_transform(i, Transform3D(Basis.from_scale(size), at - global_position))


# Inside a tree you would not see a beam, so it stands next to one.
func _between_trees(square: Vector2i) -> bool:
	if _trees.has(square):
		return false
	return [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN].any(func(side: Vector2i) -> bool: return _trees.has(square + side))


## Puts them in other spots. Every morning is different.
func move() -> void:
	_morning = randi()
	_shown = Vector2i.MAX


## `from` is where they come from: steeper than the real sun, or they lie flat on the
## screen. `color` is black when there are no beams.
func shine(from: Vector3, color: Color) -> void:
	var shines := color.get_luminance() > 0.004
	if visible and not shines:
		move()
	visible = shines
	var paint := multimesh.mesh.surface_get_material(0) as ShaderMaterial
	paint.set_shader_parameter(&"from", from.normalized())
	paint.set_shader_parameter(&"color", color)
