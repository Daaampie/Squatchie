extends Control
## Shows what is in his backpack, and a bowl while he is well fed. Every thing that
## he has none of is hidden. His cones are on top.

@export var guy: Player

const PILL := Vector2(146, 56)
const GAP := 10.0

# How much each picture jumps, from 1 to 0, after he gets something.
var _pop: Dictionary[Item, float] = {}
var _seen: Dictionary[Item, int] = {}
var _fed := 0
var _cones := 0
var _cone_pop := 0.0


func _ready() -> void:
	guy.bag.changed.connect(_on_bag_changed)
	guy.wallet.changed.connect(_on_wallet_changed)


func _process(delta: float) -> void:
	for item in _pop:
		if _pop[item] > 0.0:
			_pop[item] = maxf(_pop[item] - delta * 4.0, 0.0)
			queue_redraw()
	if _cone_pop > 0.0:
		_cone_pop = maxf(_cone_pop - delta * 4.0, 0.0)
		queue_redraw()
	# The ring gets shorter in small steps.
	var fed := ceili(guy.fed_left / 5.0)
	if fed != _fed:
		_fed = fed
		queue_redraw()


func _on_bag_changed() -> void:
	for item in Items.ALL:
		var now := guy.bag.count(item)
		if now > _seen.get(item, 0):
			_pop[item] = 1.0
		_seen[item] = now
	queue_redraw()


func _on_wallet_changed() -> void:
	if guy.wallet.cones > _cones:
		_cone_pop = 1.0
	_cones = guy.wallet.cones
	queue_redraw()


func _draw() -> void:
	var at := Vector2(size.x - PILL.x, 0)
	var font := get_theme_default_font()
	var pill := StyleBoxFlat.new()
	pill.bg_color = Color(ActionButton.INK, 0.6)
	pill.set_corner_radius_all(int(PILL.y / 2.0))
	# His cones, from the first time that he earned some.
	if guy.wallet.cones > 0 or guy.wallet.owned:
		draw_style_box(pill, Rect2(at, PILL))
		Icons.draw(self, Icons.Kind.CONE, at + Vector2(36, PILL.y / 2.0), 0.46 * (1.0 + 0.3 * _cone_pop))
		draw_string(font, at + Vector2(66, PILL.y / 2.0 + 12), str(guy.wallet.cones), HORIZONTAL_ALIGNMENT_LEFT, -1, 34, WoodenMenu.YELLOW)
		at.y += PILL.y + GAP
	for item in Items.ALL:
		if guy.bag.count(item) == 0:
			continue
		draw_style_box(pill, Rect2(at, PILL))
		Icons.draw(self, item.icon, at + Vector2(36, PILL.y / 2.0), 0.46 * (1.0 + 0.3 * _pop.get(item, 0.0)))
		var has := str(guy.bag.count(item))
		var wide := font.get_string_size(has, HORIZONTAL_ALIGNMENT_LEFT, -1, 34).x
		draw_string(font, at + Vector2(66, PILL.y / 2.0 + 12), has, HORIZONTAL_ALIGNMENT_LEFT, -1, 34, ActionButton.CREAM)
		draw_string(font, at + Vector2(68 + wide, PILL.y / 2.0 + 12), "/%d" % guy.bag.limit(item), HORIZONTAL_ALIGNMENT_LEFT, -1, 24, Color(ActionButton.CREAM, 0.7))
		at.y += PILL.y + GAP
	if guy.has_stew:
		draw_style_box(pill, Rect2(at, PILL))
		Icons.draw(self, Icons.Kind.BOWL, at + Vector2(36, PILL.y / 2.0), 0.46)
		draw_string(font, at + Vector2(66, PILL.y / 2.0 + 9), "for him", HORIZONTAL_ALIGNMENT_LEFT, -1, 24, ActionButton.CREAM)
		at.y += PILL.y + GAP
	if _fed > 0:
		var middle := Vector2(size.x - 30, at.y + 32)
		draw_circle(middle, 30.0, Color(ActionButton.INK, 0.6), true, -1.0, true)
		draw_arc(middle, 27.0, -PI / 2.0, -PI / 2.0 + TAU * guy.fed_left / guy.fed_for, 40, WoodenMenu.YELLOW, 4.0, true)
		Icons.draw(self, Icons.Kind.BOWL, middle, 0.38)
