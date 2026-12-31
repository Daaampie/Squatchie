class_name Daylight
extends Node
## The light of the day, the sunset and the night. The day looks the way it is set
## in the main scene. There is no clock: the evening starts with the campfire.

enum Part { DAY, SUNSET, NIGHT }

## Seconds.
@export var to_sunset := 7.0
@export var sunset_stays := 25.0
@export var to_night := 14.0

@export var sun: DirectionalLight3D
@export var moon: DirectionalLight3D
@export var world: WorldEnvironment
## The two layers of mist.
@export var mist: Array[MeshInstance3D]
@export var fade: ColorRect

const SUNSET := {
	"sun_angle": -27.0, "sun_color": Color(1.0, 0.56, 0.27), "sun": 2.5, "moon": 0.0,
	"ambient_color": Color(0.64, 0.53, 0.62), "ambient": 0.92,
	"sky": Color(0.88, 0.55, 0.38), "mist": Color(1.0, 0.7, 0.5), "night": 0.35,
}
const NIGHT := {
	"sun_angle": -12.0, "sun_color": Color(1.0, 0.4, 0.2), "sun": 0.0, "moon": 0.55,
	"ambient_color": Color(0.29, 0.41, 0.64), "ambient": 0.75,
	"sky": Color(0.055, 0.1, 0.17), "mist": Color(0.16, 0.26, 0.38), "night": 1.0,
}

var part := Part.DAY

var _day := {}
var _change: Tween


func _enter_tree() -> void:
	add_to_group(&"daylight")


func _ready() -> void:
	var env := world.environment
	_day = {
		"sun_angle": sun.rotation_degrees.x, "sun_color": sun.light_color, "sun": sun.light_energy, "moon": 0.0,
		"ambient_color": env.ambient_light_color, "ambient": env.ambient_light_energy,
		"sky": env.background_color, "mist": Color(0.75, 0.84, 0.83), "night": 0.0,
	}
	_show(_day)


func is_night() -> bool:
	return part == Part.NIGHT


## First an orange sunset that stays for a while, then the dark.
func start_evening() -> void:
	part = Part.SUNSET
	_change = create_tween()
	_change.tween_method(_blend.bind(_day, SUNSET), 0.0, 1.0, to_sunset).set_trans(Tween.TRANS_SINE)
	_change.tween_interval(sunset_stays)
	_change.tween_method(_blend.bind(SUNSET, NIGHT), 0.0, 1.0, to_night)
	_change.tween_callback(func() -> void: part = Part.NIGHT)


## The screen goes dark for a moment, `meanwhile` runs, and it is day again.
func sleep_till_morning(guy: Player, meanwhile: Callable) -> void:
	guy.resting = true
	fade.show()
	var close := create_tween()
	close.tween_property(fade, ^"modulate:a", 1.0, 0.9)
	await close.finished
	meanwhile.call()
	get_tree().call_group(&"grows_back", &"grow_back")
	part = Part.DAY
	_show(_day)
	await get_tree().create_timer(0.6).timeout
	guy.resting = false
	var open := create_tween()
	open.tween_property(fade, ^"modulate:a", 0.0, 1.4)
	open.tween_callback(fade.hide)


func _blend(t: float, from: Dictionary, to: Dictionary) -> void:
	var look := {}
	for key: String in from:
		look[key] = lerp(from[key], to[key], t)
	# The sun is gone before the moon comes up, so there is one shadow at a time.
	if to.moon > 0.0:
		look.sun = from.sun * maxf(1.0 - t / 0.55, 0.0)
		look.moon = to.moon * maxf((t - 0.55) / 0.45, 0.0)
	_show(look)


func _show(look: Dictionary) -> void:
	sun.rotation_degrees.x = look.sun_angle
	sun.light_color = look.sun_color
	sun.light_energy = look.sun
	sun.visible = look.sun > 0.0
	moon.light_energy = look.moon
	moon.visible = look.moon > 0.0
	var env := world.environment
	env.ambient_light_color = look.ambient_color
	env.ambient_light_energy = look.ambient
	env.background_color = look.sky
	env.fog_light_color = look.sky
	for layer in mist:
		((layer.mesh as PlaneMesh).material as ShaderMaterial).set_shader_parameter(&"color", look.mist)
	Firelight.night = look.night
	RenderingServer.global_shader_parameter_set(&"night", look.night)
