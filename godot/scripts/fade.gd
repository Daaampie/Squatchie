class_name Fade
extends ColorRect
## Makes the whole screen dark, and light again. Everything that does so uses this one,
## so two of them never work against each other.

var _change: Tween


func _enter_tree() -> void:
	add_to_group(&"fade")


func is_dark() -> bool:
	return visible and modulate.a > 0.5


## Returns when it is dark.
func to_dark(seconds: float) -> void:
	show()
	await _go(1.0, seconds).finished


func to_light(seconds: float) -> void:
	_go(0.0, seconds).tween_callback(hide)


func _go(to: float, seconds: float) -> Tween:
	if _change:
		_change.kill()
	_change = create_tween()
	_change.tween_property(self, ^"modulate:a", to, seconds)
	return _change
