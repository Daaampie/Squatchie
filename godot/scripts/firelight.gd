extends OmniLight3D
## Makes the light of a campfire or lantern flicker.

## 0 is steady, 0.3 is a lively campfire.
@export_range(0.0, 1.0) var flicker := 0.25
@export var speed := 7.0

var _time := randf() * 100.0

@onready var _energy := light_energy


func _process(delta: float) -> void:
	_time += delta * speed
	var wave := sin(_time) * 0.5 + sin(_time * 2.3) * 0.3 + sin(_time * 0.37) * 0.2
	light_energy = _energy * (1.0 + wave * flicker)
