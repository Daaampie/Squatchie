class_name CameraView
extends Control
## What he sees while he hides: short thoughts on top, the camera button, and the
## frame of his camera. The joystick moves the frame. The picture in it is blurry at
## first, and gets sharper as long as Squatchie is in it.

@export var guy: Player
@export var joystick: Joystick
@export var camera: FollowCamera
@export var action_button: ActionButton
@export var flash: ColorRect
## These go away while he hides, because Squatchie comes from the top of the screen.
@export var in_the_way: Array[Control]

const FRAME := Vector2(390, 260)
## How fast the frame moves with a full push, in pixels per second.
const SPEED := 620.0
const RADIUS := 62.0
const MOST_BLUR := 15.0
## Seconds in the frame until the photo is really sharp: while he walks, and while
## he stands still.
const WALKING := 7.5
const STILL := 4.0
const HAND := preload("res://assets/fonts/PatrickHand.ttf")

## True while he looks through the camera.
var is_up := false
var sharp := 0.0
## The one to photograph, or null while nobody is there.
var squatchie: Squatchie
var stands_still := false
## One photo a night. Then the camera button is gone.
var has_film := true

var _middle := Vector2.ZERO
var _finger := -1
var _words := ""
var _words_left := 0.0
var _time := 0.0
var _was_drawn := false

@onready var _copy: BackBufferCopy = $Copy
@onready var _blurry: ColorRect = $Copy/Blurry


func _enter_tree() -> void:
	add_to_group(&"camera_view")


func _ready() -> void:
	flash.hide()
	# The phone prepares the blur now, in a corner of the dark screen, so that it
	# doesn't stutter when Squatchie is there.
	_blurry.size = Vector2(4, 4)
	await get_tree().create_timer(1.0).timeout
	if not is_up:
		_copy.hide()


func start() -> void:
	has_film = true
	sharp = 0.0
	_middle = size / 2.0


func stop() -> void:
	lower()
	_finger = -1
	_words_left = minf(_words_left, 1.2)


func raise() -> void:
	is_up = true
	_words_left = minf(_words_left, 0.4)


func lower() -> void:
	is_up = false
	sharp = 0.0
	_copy.hide()


func say(words: String, seconds := 3.0) -> void:
	_words = words
	_words_left = seconds


func _process(delta: float) -> void:
	_time += delta
	for thing in in_the_way:
		thing.modulate.a = move_toward(thing.modulate.a, 0.0 if guy.hiding else 1.0, delta * 3.0)
	_words_left = maxf(_words_left - delta, 0.0)
	if is_up:
		_middle = (_middle + joystick.push * SPEED * delta).clamp(FRAME / 2.0 + Vector2(20, 20), size - FRAME / 2.0 - Vector2(20, 20))
		if sees_him():
			sharp = minf(sharp + delta / (STILL if stands_still else WALKING), 1.0)
		else:
			sharp = maxf(sharp - delta * 0.35, 0.0)
		_copy.show()
		_blurry.position = _middle - FRAME / 2.0
		_blurry.size = FRAME
		var zoom := get_viewport().get_screen_transform().get_scale().x
		(_blurry.material as ShaderMaterial).set_shader_parameter(&"blur", MOST_BLUR * (1.0 - sharp) * zoom)
	# Most of the time there is nothing to draw here.
	var draws := is_up or guy.hiding or _words_left > 0.0
	if draws or _was_drawn:
		queue_redraw()
	_was_drawn = draws


## True when his face and his chest are in the frame.
func sees_him() -> bool:
	if not is_up or not squatchie or not squatchie.visible:
		return false
	var frame := Rect2(_middle - FRAME / 2.0, FRAME)
	for high: float in [1.5, 2.4]:
		if not frame.has_point(camera.unproject_position(squatchie.global_position + Vector3.UP * high)):
			return false
	return true


## The picture in the frame, without the buttons. Null when nothing is drawn.
func take() -> Image:
	if DisplayServer.get_name() == "headless":
		return null
	var ui: CanvasLayer = get_parent()
	var crop := Rect2(_middle - FRAME / 2.0, FRAME)
	ui.hide()
	await RenderingServer.frame_post_draw
	var shot := get_viewport().get_texture().get_image()
	ui.show()
	var zoom := Vector2(shot.get_size()) / size
	return shot.get_region(Rect2i(Rect2(crop.position * zoom, crop.size * zoom)))


func flash_now() -> void:
	flash.show()
	flash.modulate.a = 0.9
	var fade := create_tween()
	fade.tween_property(flash, ^"modulate:a", 0.0, 0.5)
	fade.tween_callback(flash.hide)


func button_at() -> Vector2:
	return action_button.global_position + action_button.size / 2.0 + Vector2(-178, -92)


# Before the joystick, like the action button.
func _input(event: InputEvent) -> void:
	var touch := event as InputEventScreenTouch
	if not touch:
		return
	if touch.pressed and not touch.canceled:
		if guy.hiding and has_film and not guy.is_busy() and touch.position.distance_to(button_at()) < RADIUS * 1.25:
			_finger = touch.index
			if is_up:
				lower()
			else:
				raise()
			get_viewport().set_input_as_handled()
	elif touch.index == _finger:
		_finger = -1
		get_viewport().set_input_as_handled()


func _draw() -> void:
	if _words_left > 0.0:
		var see := minf(_words_left * 2.0, 1.0)
		var at := Vector2(0, lerpf(70, 176, in_the_way[0].modulate.a))
		draw_string_outline(HAND, at, _words, HORIZONTAL_ALIGNMENT_CENTER, size.x, 46, 12, Color(ActionButton.INK, 0.8 * see))
		draw_string(HAND, at, _words, HORIZONTAL_ALIGNMENT_CENTER, size.x, 46, Color(ActionButton.CREAM, see))
	if is_up:
		_draw_frame()
	if guy.hiding and has_film:
		_draw_button()


func _draw_frame() -> void:
	var box := Rect2(_middle - FRAME / 2.0, FRAME)
	draw_rect(box.grow(3), Color(ActionButton.INK, 0.75), false, 12.0)
	# Four corners, which turn yellow when he is in the frame.
	var color := WoodenMenu.YELLOW if sees_him() else ActionButton.CREAM
	for side: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
		var corner := _middle + side * (FRAME / 2.0 - Vector2(16, 16))
		draw_polyline(PackedVector2Array([corner - Vector2(side.x * 42, 0), corner, corner - Vector2(0, side.y * 42)]), color, 6.0, true)
	# How sharp it is, with a mark where the photo gets better.
	var bar := Rect2(box.position + Vector2(70, FRAME.y - 32), Vector2(FRAME.x - 140, 14))
	draw_rect(bar.grow(3), Color(ActionButton.INK, 0.7))
	draw_rect(Rect2(bar.position, Vector2(bar.size.x * sharp, bar.size.y)), WoodenMenu.YELLOW)
	for i in range(1, Photo.LEVELS.size()):
		var x: float = bar.position.x + bar.size.x * Photo.LEVELS[i].from
		draw_line(Vector2(x, bar.position.y - 3), Vector2(x, bar.end.y + 3), ActionButton.CREAM, 4.0)


func _draw_button() -> void:
	var at := button_at()
	# It calls for attention when he is there and the camera is still down.
	var calls := 0.07 * sin(_time * 9.0) if squatchie and squatchie.visible and not is_up else 0.0
	var wide := RADIUS * (1.0 + calls) * (0.92 if _finger != -1 else 1.0)
	draw_circle(at + Vector2(0, 4), wide, Color(ActionButton.INK, 0.35))
	draw_circle(at, wide, Color(WoodenMenu.YELLOW if is_up else ActionButton.CREAM, 0.94))
	draw_arc(at, wide - 6.0, 0.0, TAU, 48, Color(ActionButton.INK, 0.22), 3.0, true)
	Icons.draw(self, Icons.Kind.CAMERA, at, 0.78)
