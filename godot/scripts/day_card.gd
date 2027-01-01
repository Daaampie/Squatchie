extends Control
## "Day 4", on the dark screen while he sleeps.

@export var daylight: Daylight


func _ready() -> void:
	modulate.a = 0.0
	hide()
	daylight.woke.connect(_on_woke)


func _on_woke() -> void:
	show()
	queue_redraw()
	var card := create_tween()
	card.tween_property(self, ^"modulate:a", 1.0, 0.4)
	card.tween_interval(1.3)
	card.tween_property(self, ^"modulate:a", 0.0, 0.5)
	card.tween_callback(hide)


func _draw() -> void:
	var middle := size / 2.0
	Icons.draw(self, Icons.Kind.SUN, middle + Vector2(0, -96), 1.1)
	_write("Day %d" % daylight.day, middle + Vector2(0, 30), 76, ActionButton.CREAM)
	_write("Good morning! Your game is saved.", middle + Vector2(0, 86), 30, Color(ActionButton.CREAM, 0.75))


func _write(words: String, at: Vector2, high: int, color: Color) -> void:
	var font := get_theme_default_font()
	var wide := font.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, high).x
	draw_string(font, at - Vector2(wide / 2.0, 0), words, HORIZONTAL_ALIGNMENT_LEFT, -1, high, color)
