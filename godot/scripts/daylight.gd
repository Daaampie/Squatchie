class_name Daylight
extends Node
## Time passes slowly by itself: a foggy morning, the day, an orange sunset and the
## night. Nothing bad happens when it gets late. The day looks the way it is set in
## the main scene.

## A new day begins.
signal dawn
## He slept, or rested at the fire, and the new day is there.
signal woke

enum Part { MORNING, DAY, EVENING, NIGHT }

## How long everything lasts, in seconds since dawn. In between, it changes smoothly.
const FOG_CLEARS := 45.0
const DAY := 150.0
## From here on the light slowly turns golden.
const AFTERNOON := 300.0
const EVENING := 480.0
const SUNSET_FULL := 545.0
const SUNSET_ENDS := 600.0
const NIGHT := 650.0
const NIGHT_ENDS := 870.0
const WHOLE_DAY := 900.0

const MORNING_LOOK := {
	"sun_angle": -27.0, "sun_color": Color(1.0, 0.78, 0.48), "sun": 2.1, "moon": 0.0,
	"ambient_color": Color(0.5, 0.64, 0.8), "ambient": 0.8,
	"sky": Color(0.79, 0.84, 0.79), "mist": Color(0.93, 0.92, 0.82), "night": 0.0,
	"fog_from": 11.0, "fog_to": 40.0, "haze": 0.62, "dew": 1.0, "contrast": 1.1, "saturation": 1.2, "beams": 0.8,
}
## Late in the afternoon the light is golden and the shadows are long.
const GOLDEN_LOOK := {
	"sun_angle": -29.0, "sun_color": Color(1.0, 0.72, 0.36), "sun": 2.9, "moon": 0.0,
	"ambient_color": Color(0.44, 0.52, 0.74), "ambient": 0.84,
	"sky": Color(0.76, 0.72, 0.6), "mist": Color(0.95, 0.85, 0.66), "night": 0.0,
	"fog_from": 13.0, "fog_to": 38.0, "haze": 0.0, "dew": 0.0, "contrast": 1.12, "saturation": 1.16, "beams": 0.9,
}
const SUNSET_LOOK := {
	"sun_angle": -23.0, "sun_color": Color(1.0, 0.7, 0.4), "sun": 5.4, "moon": 0.0,
	"ambient_color": Color(0.44, 0.52, 0.84), "ambient": 1.05,
	"sky": Color(0.96, 0.7, 0.55), "mist": Color(0.96, 0.76, 0.64), "night": 0.4,
	"fog_from": 13.0, "fog_to": 36.0, "haze": 0.0, "dew": 0.0, "contrast": 1.12, "saturation": 1.14, "beams": 0.75,
}
const NIGHT_LOOK := {
	"sun_angle": -12.0, "sun_color": Color(1.0, 0.4, 0.2), "sun": 0.0, "moon": 0.5,
	"ambient_color": Color(0.2, 0.34, 0.74), "ambient": 0.74,
	"sky": Color(0.045, 0.09, 0.19), "mist": Color(0.15, 0.25, 0.42), "night": 1.0,
	"fog_from": 12.0, "fog_to": 34.0, "haze": 0.0, "dew": 0.0, "contrast": 1.04, "saturation": 1.16, "beams": 0.0,
}

@export var sun: DirectionalLight3D
@export var moon: DirectionalLight3D
## Moonlight for him alone, so you still see him when the forest is dark.
@export var moon_on_him: OmniLight3D
@export var world: WorldEnvironment
@export var mist: MeshInstance3D
@export var beams: Sunbeams
@export var fade: Fade
## 1 is normal. Higher makes the days shorter, to try things out.
@export var speed := 1.0

## False while he is inside. The sun and the moon don't shine there.
var outdoors := true:
	set(value):
		outdoors = value
		_shown = {}

## Seconds since dawn.
var time := 0.0
## The first morning is day 1.
var day := 1

## Only for test apps: the time stands still, to look at one part of the day.
var held := false
# The real time of the game, while another one is held.
var _real := 0.0

var part: Part:
	get:
		if time < DAY:
			return Part.MORNING
		if time < EVENING:
			return Part.DAY
		return Part.EVENING if time < NIGHT else Part.NIGHT

# What it looks like at which time, in order.
var _looks: Array[Array] = []
var _shown := {}


func _enter_tree() -> void:
	add_to_group(&"daylight")
	add_to_group(&"saved")


func save_state() -> Dictionary:
	return {"time": _real if held else time, "day": day}


func load_state(state: Dictionary) -> void:
	time = state.time
	day = int(state.day)
	_show(look_at_time(time))


func _ready() -> void:
	var env := world.environment
	var day := {
		"sun_angle": sun.rotation_degrees.x, "sun_color": sun.light_color, "sun": sun.light_energy, "moon": 0.0,
		"ambient_color": env.ambient_light_color, "ambient": env.ambient_light_energy,
		"sky": env.background_color, "mist": Color(0.75, 0.84, 0.83), "night": 0.0,
		"fog_from": env.fog_depth_begin, "fog_to": env.fog_depth_end, "haze": 0.0, "dew": 0.0,
		"contrast": env.adjustment_contrast, "saturation": env.adjustment_saturation, "beams": 0.5,
	}
	_looks = [[0.0, MORNING_LOOK], [FOG_CLEARS, MORNING_LOOK], [DAY, day], [AFTERNOON, day], [EVENING, GOLDEN_LOOK], [SUNSET_FULL, SUNSET_LOOK],
			[SUNSET_ENDS, SUNSET_LOOK], [NIGHT, NIGHT_LOOK], [NIGHT_ENDS, NIGHT_LOOK], [WHOLE_DAY, MORNING_LOOK]]
	_show(look_at_time(time))


func _process(delta: float) -> void:
	if held:
		return
	time += delta * speed
	if time >= WHOLE_DAY:
		time -= WHOLE_DAY
		_start_day()
	_show(look_at_time(time))


## Shows another time of this day, which stands still. The saved game keeps the real time.
func hold(at: float) -> void:
	if not held:
		_real = time
	held = true
	time = at
	_show(look_at_time(time))


## Back to the real time.
func let_go() -> void:
	if held:
		held = false
		time = _real
		_show(look_at_time(time))


func is_night() -> bool:
	return part == Part.NIGHT


## The screen goes dark for a moment and a new day begins.
func skip_to_morning(guy: Player) -> void:
	guy.resting = true
	var today := day
	await fade.to_dark(0.9)
	# It may just have become morning by itself.
	if day == today:
		held = false
		time = 0.0
		beams.move()
		_start_day()
	woke.emit()
	await get_tree().create_timer(1.9).timeout
	guy.resting = false
	fade.to_light(1.4)


## The screen goes dark for a moment, and then it is night.
func skip_to_night(guy: Player) -> void:
	guy.resting = true
	await fade.to_dark(0.9)
	let_go()
	time = maxf(time, NIGHT + 20.0)
	await get_tree().create_timer(1.0).timeout
	guy.resting = false
	fade.to_light(1.4)


func look_at_time(at: float) -> Dictionary:
	var next := 1
	while next < _looks.size() - 1 and at >= _looks[next][0]:
		next += 1
	var from: Dictionary = _looks[next - 1][1]
	var to: Dictionary = _looks[next][1]
	var t := smoothstep(_looks[next - 1][0], _looks[next][0], at)
	var look := {}
	for key: String in from:
		look[key] = lerp(from[key], to[key], t)
	# The sun and moon are never there together, so there is one shadow at a time.
	if from.moon != to.moon:
		var out := maxf(1.0 - t / 0.55, 0.0)
		var up := maxf((t - 0.55) / 0.45, 0.0)
		look.sun = from.sun * out + to.sun * up
		look.moon = from.moon * out + to.moon * up
	return look


func _start_day() -> void:
	day += 1
	get_tree().call_group(&"grows_back", &"grow_back")
	dawn.emit()


func _show(look: Dictionary) -> void:
	# Most of the time nothing changes.
	if look == _shown:
		return
	_shown = look
	sun.rotation_degrees.x = look.sun_angle
	sun.light_color = look.sun_color
	sun.light_energy = look.sun
	sun.visible = outdoors and look.sun > 0.0
	moon.light_energy = look.moon
	moon.visible = outdoors and look.moon > 0.0
	moon_on_him.light_energy = look.moon * 2.8
	moon_on_him.visible = moon.visible
	var env := world.environment
	env.ambient_light_color = look.ambient_color
	env.ambient_light_energy = look.ambient
	env.background_color = look.sky
	env.fog_light_color = look.sky
	env.fog_depth_begin = look.fog_from
	env.fog_depth_end = look.fog_to
	env.adjustment_contrast = look.contrast
	env.adjustment_saturation = look.saturation
	var paint := (mist.mesh as PlaneMesh).material as ShaderMaterial
	paint.set_shader_parameter(&"color", look.mist)
	paint.set_shader_parameter(&"haze", look.haze)
	beams.shine(sun.global_basis.z * Vector3(1.0, 0.0, 1.0) * 0.72 + Vector3.UP, look.sun_color * look.beams if outdoors else Color.BLACK)
	Firelight.night = look.night
	RenderingServer.global_shader_parameter_set(&"night", look.night)
	RenderingServer.global_shader_parameter_set(&"dew", look.dew)
