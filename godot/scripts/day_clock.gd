class_name DayClock
extends Control
## The clock. There are four kinds, and the player picks one in the settings.
## A clock is made of hundreds of little shapes, so it is drawn to a picture a few
## times per second. The phone then only has to show that one picture.

const ROOM := Vector2(270, 116)
## Seconds between two pictures. It moves slowly, so this is plenty.
const PAUSE := 0.25

## Not needed in the settings menu, which sets `part_of_day` itself.
@export var daylight: Daylight

var kind := ClockFace.Kind.TREE_SLICE:
	set(value):
		kind = value
		_wait = 0.0

## From 0 at dawn to 1 at the next dawn.
var part_of_day := 0.0

## Seconds between two pictures.
var pause := PAUSE

var _wait := 0.0
var _face := ClockFace.new()
var _picture := SubViewport.new()


func _ready() -> void:
	# As sharp as the real screen.
	var sharp := clampf(get_tree().root.get_final_transform().get_scale().x, 1.0, 3.0)
	_picture.size = Vector2i(ROOM * sharp)
	_picture.transparent_bg = true
	_picture.disable_3d = true
	_picture.msaa_2d = Viewport.MSAA_4X
	_picture.render_target_update_mode = SubViewport.UPDATE_DISABLED
	_face.size = Vector2(ROOM.x, 0)
	_face.scale = Vector2.ONE * sharp
	_picture.add_child(_face)
	add_child(_picture)
	var blend := CanvasItemMaterial.new()
	blend.blend_mode = CanvasItemMaterial.BLEND_MODE_PREMULT_ALPHA
	material = blend


func _process(delta: float) -> void:
	if daylight:
		part_of_day = daylight.time / Daylight.WHOLE_DAY
	_wait -= delta
	if _wait <= 0.0 and is_visible_in_tree():
		_wait = pause
		_face.kind = kind
		_face.part_of_day = part_of_day
		_face.queue_redraw()
		_picture.render_target_update_mode = SubViewport.UPDATE_ONCE


func _draw() -> void:
	draw_texture_rect(_picture.get_texture(), Rect2(Vector2((size.x - ROOM.x) / 2.0, 0), ROOM), false)
