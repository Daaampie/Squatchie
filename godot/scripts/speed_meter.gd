class_name SpeedMeter
extends Label
## Only in test apps: shows how fast the game runs, and what takes the time. One
## picture at 60 fps may take 16.7 ms, and at 120 fps 8.3 ms.

## It writes down the average of this many seconds.
const PAUSE := 0.5

var _time := 0.0
var _frames := 0
# In microseconds: when this frame began, and how long the code of the game took.
var _began := 0
var _code := 0
var _drawing := 0.0
var _graphics := 0.0


func _ready() -> void:
	# Last in line, so all the other code has had its turn.
	process_priority = 1000
	process_physics_priority = 1000
	get_tree().process_frame.connect(_begin)
	get_tree().physics_frame.connect(_begin)
	position = Vector2(132, 44)
	add_theme_font_size_override(&"font_size", 26)
	add_theme_constant_override(&"outline_size", 8)
	add_theme_color_override(&"font_outline_color", Color(ClockFace.INK, 0.8))


## Measuring costs a little too, so it only happens while this shows.
func turn(on: bool) -> void:
	visible = on
	set_process(on)
	set_physics_process(on)
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), on)


func _begin() -> void:
	_began = Time.get_ticks_usec()


func _physics_process(_delta: float) -> void:
	_code += Time.get_ticks_usec() - _began


func _process(delta: float) -> void:
	_code += Time.get_ticks_usec() - _began
	self_modulate.a = 0.0 if WoodenMenu.current else 1.0
	var screen := get_viewport().get_viewport_rid()
	_time += delta
	_frames += 1
	_drawing += RenderingServer.viewport_get_measured_render_time_cpu(screen) + RenderingServer.get_frame_setup_time_cpu()
	_graphics += RenderingServer.viewport_get_measured_render_time_gpu(screen)
	if _time < PAUSE:
		return
	text = "%d fps\ngame %.1f ms\ndrawing %.1f ms\ngraphics chip %.1f ms" % [roundi(_frames / _time), _code / 1000.0 / _frames, _drawing / _frames, _graphics / _frames]
	_time = 0.0
	_frames = 0
	_code = 0
	_drawing = 0.0
	_graphics = 0.0
