class_name Halos
extends MultiMeshInstance3D
## The soft glow around lamps at night. They don't light up anything, so they cost
## almost nothing.

const PAINT := preload("res://assets/materials/halo.gdshader")

## Where the lamps are.
@export var places: PackedVector3Array
## How wide the glow is, in meters.
@export var size := 1.0
@export var color := Color(1.0, 0.62, 0.24)
@export var strength := 0.4


func _ready() -> void:
	var quad := QuadMesh.new()
	quad.size = Vector2.ONE * size
	var paint := ShaderMaterial.new()
	paint.shader = PAINT
	paint.set_shader_parameter(&"color", color)
	paint.set_shader_parameter(&"strength", strength)
	quad.material = paint
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.mesh = quad
	multimesh.instance_count = places.size()
	for i in places.size():
		multimesh.set_instance_transform(i, Transform3D(Basis(), places[i]))
