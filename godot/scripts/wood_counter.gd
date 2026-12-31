extends Control
## Shows how much firewood he carries. Hidden when he has none.

@export var guy: Player

var _pop := 0.0
var _seen := 0


func _ready() -> void:
	guy.wood_changed.connect(_on_wood_changed)
	hide()


func _process(delta: float) -> void:
	if _pop > 0.0:
		_pop = maxf(_pop - delta * 4.0, 0.0)
		queue_redraw()


func _on_wood_changed() -> void:
	if guy.wood > _seen:
		_pop = 1.0
	_seen = guy.wood
	visible = guy.wood > 0
	queue_redraw()


func _draw() -> void:
	var pill := StyleBoxFlat.new()
	pill.bg_color = Color(ActionButton.INK, 0.6)
	pill.set_corner_radius_all(int(size.y / 2.0))
	draw_style_box(pill, Rect2(Vector2.ZERO, size))
	Icons.draw(self, Spot.Icon.WOOD, Vector2(36, size.y / 2.0), 0.46 * (1.0 + 0.3 * _pop))
	draw_string(get_theme_default_font(), Vector2(66, size.y / 2.0 + 12), str(guy.wood), HORIZONTAL_ALIGNMENT_LEFT, -1, 34, ActionButton.CREAM)
