class_name Firelight
extends OmniLight3D
## Makes the light of a campfire or lantern flicker.

## 0 is day, 1 is night. Daylight changes it for all lights together.
static var night := 0.0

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
	var wave := sin(_time) * 0.5 + sin(_time * 2.3) * 0.3 + sin(_time * 0.37) * 0.2
	light_energy = _energy * strength * (1.0 + wave * flicker) * lerpf(1.0, night_energy, night)
	omni_range = _reach * lerpf(1.0, night_reach, night)
