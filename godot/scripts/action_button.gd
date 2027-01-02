class_name ActionButton
extends Control
## The big button under the right thumb. It shows what he can do at the nearest
## spot, and disappears when there is nothing. Holding it keeps going, for example
## to chop a whole tree.

@export var guy: Player
## 84 is about 15 mm across on a Pixel 10a.
@export var radius := 84.0

const INK := Color(0.16, 0.12, 0.1)
const CREAM := Color(0.98, 0.93, 0.8)

## What the button would do now, or null.
var spot: Spot

var _finger := -1
var _can := false
var _word := ""
var _icon := Icons.Kind.WOOD
# Holding the button only goes on with the spot and the word where it started, so
# he never falls asleep right after he put up his tent.
var _held: Spot
var _held_word := ""
# A quick tap can be over before the next frame. It counts anyway.
var _tapped := false
# From 0, hidden, to 1.
var _size := 0.0
# What is drawn now.
var _drawn := []


func _process(delta: float) -> void:
	# Not while the screen is still dark, or he sleeps another day that nobody sees.
	var fade: Fade = get_tree().get_first_node_in_group(&"fade")
	if fade.is_dark():
		_held = null
	elif not guy.is_busy():
		spot = _nearest()
		if spot:
			_word = spot.label(guy)
			_icon = spot.icon()
			_can = spot.can_use(guy)
			if (_finger != -1 or _tapped) and _can and spot == _held and _word == _held_word:
				spot.use(guy)
		elif _finger != -1:
			_held = null
	_tapped = false
	_size = move_toward(_size, 1.0 if spot else 0.0, delta * 7.0)
	# Only when something changed, because drawing costs time on a phone.
	var now := [spot != null, _word, _icon, _can, _finger != -1, _size]
	if now != _drawn:
		_drawn = now
		queue_redraw()


# Before the joystick, which only gets what is left over.
func _input(event: InputEvent) -> void:
	if event is not InputEventScreenTouch:
		return
	if event.pressed and not event.canceled:
		if _finger == -1 and spot and event.position.distance_to(_middle()) < radius * 1.3:
			_finger = event.index
			_tapped = true
			_held = spot
			_held_word = _word
			get_viewport().set_input_as_handled()
	elif event.index == _finger:
		_finger = -1
		get_viewport().set_input_as_handled()


func _notification(what: int) -> void:
	if what in [NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_PAUSED]:
		_let_go()


func _let_go() -> void:
	_finger = -1
	_tapped = false
	_held = null


func _nearest() -> Spot:
	var best: Spot = null
	var closest := INF
	for node in get_tree().get_nodes_in_group(&"spots"):
		var place := node as Spot
		var away := place.global_position.distance_to(guy.global_position)
		if away < place.reach and away < closest and place.label(guy):
			best = place
			closest = away
	return best


func _middle() -> Vector2:
	return global_position + size / 2.0


func _draw() -> void:
	if _size == 0.0:
		return
	var grown := _size * (0.92 if _finger != -1 else 1.0)
	var see := _size * (1.0 if _can else 0.6)
	draw_set_transform(size / 2.0, 0.0, Vector2.ONE * grown)
	draw_circle(Vector2(0, 5), radius, Color(INK, 0.35 * see))
	draw_circle(Vector2.ZERO, radius, Color(CREAM if _can else Color(0.72, 0.72, 0.68), 0.94 * see))
	draw_arc(Vector2.ZERO, radius - 7.0, 0.0, TAU, 64, Color(INK, 0.22 * see), 3.0, true)
	if spot:
		Icons.draw(self, _icon, Vector2(0, -6), 1.0, see)
	var font := get_theme_default_font()
	var wide := font.get_string_size(_word, HORIZONTAL_ALIGNMENT_LEFT, -1, 26).x
	var at := Vector2(-wide / 2.0, radius + 34.0)
	draw_string_outline(font, at, _word, HORIZONTAL_ALIGNMENT_LEFT, -1, 26, 10, Color(INK, 0.8 * _size))
	draw_string(font, at, _word, HORIZONTAL_ALIGNMENT_LEFT, -1, 26, Color(CREAM, _size))
