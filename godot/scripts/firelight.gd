class_name Firelight
extends OmniLight3D
## Makes the light of a campfire or lantern flicker.

## 0 is day, 1 is night. Daylight changes it for all lights together.
static var night := 0.0

static var _noise := _make_noise()

## 0 is steady, 0.3 is a lively campfire.
@export_range(0.0, 1.0) var flicker := 0.25
@export var speed := 7.0
## How much further it shines at night. 1 is the same as during the day.
@export var night_reach := 1.0
## How much brighter it is at night.
@export var night_energy := 1.0

## 0 is off, 1 is normal. For a fire that starts or dies.
var strength := 1.0

var _time := randf() * 100.0

@onready var _energy := light_energy
@onready var _reach := omni_range


func _process(delta: float) -> void:
	_time += delta * speed
	var wave := _noise.get_noise_1d(_time) * 1.6
	light_energy = _energy * strength * (1.0 + wave * flicker) * lerpf(1.0, night_energy, night)
	omni_range = _reach * lerpf(1.0, night_reach, night)


# Waves that never repeat, so a fire does not beat like a heart.
static func _make_noise() -> FastNoiseLite:
	var noise := FastNoiseLite.new()
	noise.frequency = 0.22
	noise.fractal_octaves = 3
	return noise
