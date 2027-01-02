extends Node3D
## Keeps the trees cheap to draw. Only a tree that stands just in front of him gets the
## material that can fade, because a phone draws that one much slower. Trees even closer
## to the camera are below the edge of the screen, so only their shadow is left.

const FADING := preload("res://assets/materials/leaves_fading.gdshader")
const SOLID := preload("res://assets/materials/leaves.gdshader")
## Where a tree can fade, in meters in front of him. The same as in leaves.gdshaderinc,
## with some room, because this only looks again after he has walked LOOK_AGAIN.
const FROM := -0.4
const UNTIL := 5.2
const LOOK_AGAIN := 0.3

# All trees from north to south, and how far south each one stands.
var _trees: Array[MeshInstance3D] = []
var _south: PackedFloat32Array = []
# The solid materials, and the same ones that can fade.
var _fading := {}
# Trees from the first number on can fade, and from the second on they are only a shadow.
var _first := 0
var _last := 0
var _looked_at := INF

@onready var _guy: Node3D = get_tree().get_first_node_in_group(&"player")


func _ready() -> void:
	for tree: MeshInstance3D in find_children("*", "MeshInstance3D", true, false):
		if (tree.get_active_material(0) as ShaderMaterial).shader == SOLID:
			_trees.append(tree)
	_trees.sort_custom(func(a: Node3D, b: Node3D) -> bool: return a.global_position.z < b.global_position.z)
	for tree in _trees:
		_south.append(tree.global_position.z)
	_first = _trees.size()
	_last = _trees.size()


func _process(_delta: float) -> void:
	var z := _guy.get_global_transform_interpolated().origin.z
	if absf(z - _looked_at) < LOOK_AGAIN:
		return
	_looked_at = z
	var first := _south.bsearch(z + FROM)
	var last := _south.bsearch(z + UNTIL)
	for i in range(mini(first, _first), maxi(last, _last)):
		_show(_trees[i], i >= first, i >= last)
	_first = first
	_last = last


func _show(tree: MeshInstance3D, fades: bool, only_shadow: bool) -> void:
	var paint: ShaderMaterial = _fading_one(tree) if fades else null
	var casts: GeometryInstance3D.ShadowCastingSetting = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY if only_shadow else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	if tree.material_override != paint:
		tree.material_override = paint
	if tree.cast_shadow != casts:
		tree.cast_shadow = casts


func _fading_one(tree: MeshInstance3D) -> ShaderMaterial:
	var solid := tree.mesh.surface_get_material(0) as ShaderMaterial
	if not _fading.has(solid):
		var copy: ShaderMaterial = solid.duplicate()
		copy.shader = FADING
		_fading[solid] = copy
	return _fading[solid]
