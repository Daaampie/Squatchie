class_name Footprints
extends MultiMeshInstance3D
## The prints of his boots on soft ground. They are clear on earth and sand, faint in
## the grass, and not there on the road, on wood and on stone. They fade away by themselves.

## The most prints there are at once. After that the oldest one makes room.
const MOST := 48
## How long a print stays, in seconds. The same as in footprint.gdshader.
const STAYS := 24.0
## A foot this close to the ground stands on it, in meters.
const DOWN := 0.035
const UP := 0.07

@export var guy: Player
@export var ground: Node3D
@export var mask: Texture2D
@export var mask_from := Vector2(-24, -50)

## How many he has made since the game started.
var made := 0

var _clock := 0.0
var _last := -INF
var _image: Image
var _bones: Skeleton3D
var _feet: Array[int] = []
var _stands: Array[bool] = [true, true]


func _ready() -> void:
	multimesh = multimesh.duplicate()
	multimesh.use_custom_data = true
	multimesh.instance_count = MOST
	for i in MOST:
		multimesh.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ZERO), Vector3.ZERO))
	custom_aabb = AABB(Vector3(-500, -10, -500), Vector3(1000, 20, 1000))
	_image = mask.get_image()
	_bones = guy.find_child("Skeleton3D", true, false)
	_feet = [_bones.find_bone("Foot.L"), _bones.find_bone("Foot.R")]


func _physics_process(delta: float) -> void:
	_clock += delta
	visible = _clock - _last < STAYS
	if visible:
		(multimesh.mesh.surface_get_material(0) as ShaderMaterial).set_shader_parameter(&"now", _clock)
	var moves := Vector2(guy.velocity.x, guy.velocity.z).length() > 0.5
	for i in 2:
		var at := _bones.global_transform * _bones.get_bone_global_pose(_feet[i]).origin
		var up := at.y - guy.global_position.y - _bones.get_bone_global_rest(_feet[i]).origin.y
		if up > UP:
			_stands[i] = false
		elif up < DOWN and not _stands[i]:
			_stands[i] = true
			if moves:
				_step(at, i)


func _step(at: Vector3, foot: int) -> void:
	var soft := _softness(at)
	if soft == 0.0:
		return
	var ray := PhysicsRayQueryParameters3D.create(at + Vector3.UP * 0.5, at + Vector3.DOWN * 0.6, 0xFFFFFFFF, [guy.get_rid()])
	var hit := get_world_3d().direct_space_state.intersect_ray(ray)
	if hit.is_empty() or hit.collider != ground:
		return
	var up: Vector3 = hit.normal
	var side := up.cross(Vector3(sin(guy.facing), 0.0, cos(guy.facing))).normalized()
	multimesh.set_instance_transform(made % MOST, Transform3D(Basis(side, up, side.cross(up)), hit.position + up * 0.02))
	multimesh.set_instance_custom_data(made % MOST, Color(_clock, soft, 1.0 if foot == 0 else -1.0))
	made += 1
	_last = _clock


## 1 is earth or sand, less is grass, and 0 is too hard for a print.
func _softness(at: Vector3) -> float:
	var pixel := Vector2i((Vector2(at.x, at.z) - mask_from) * 10.0)
	if not Rect2i(Vector2i.ZERO, _image.get_size()).has_point(pixel):
		return 0.0
	# In meters from the edge, just like in ground.gdshader.
	var here := (_image.get_pixelv(pixel) - Color(0.5, 0.5, 0.5, 0.5)) * 6.0
	if here.b > -0.2:
		return 0.0
	return 1.0 if here.r > -0.1 or at.y < -0.4 else 0.55
