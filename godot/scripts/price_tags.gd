extends Control
## The prices in the shop. A small tag hangs at everything that is for sale, and it
## grows into a card when he walks up to it.

@export var guy: Player
@export var button: ActionButton

const CARD_HIGH := 124.0
## How long the news stays after he bought something, in seconds.
const NEWS := 4.0

# From 0, a small tag, to 1, the whole card.
var _open: Dictionary[ForSale, float] = {}
# Where the cards and tags are in this picture.
var _taken: Array[Rect2] = []
var _news: Dictionary[Upgrade, float] = {}
# What is drawn now.
var _drawn := []


func _ready() -> void:
	guy.wallet.got.connect(func(upgrade: Upgrade) -> void: _news[upgrade] = NEWS)


func _process(delta: float) -> void:
	var room := StoreVisit.current(get_tree())
	visible = room != null
	if not visible:
		_news.clear()
		_open.clear()
		return
	for upgrade in _news:
		_news[upgrade] = maxf(_news[upgrade] - delta, 0.0)
	for spot: ForSale in get_tree().get_nodes_in_group(&"for_sale"):
		if not room.is_ancestor_of(spot):
			continue
		var near: bool = button.spot == spot or _news.get(spot.upgrade, 0.0) > 0.0
		_open[spot] = move_toward(_open.get(spot, 0.0), 1.0 if near else 0.0, delta * 6.0)
	# Only when he moves or something changes, because drawing costs time on a phone.
	var now := [get_viewport().get_camera_3d().global_position.snappedf(0.002), _open.values(), _news.keys().filter(func(upgrade: Upgrade) -> bool: return _news[upgrade] > 0.0), guy.wallet.owned.size()]
	if now != _drawn:
		_drawn = now
		queue_redraw()


func _draw() -> void:
	var camera := get_viewport().get_camera_3d()
	# The card of the nearest one comes first. Small tags in its way are left out.
	_taken.clear()
	var spots := _open.keys()
	spots.sort_custom(func(a: ForSale, b: ForSale) -> bool: return _open[a] > _open[b])
	for spot: ForSale in spots:
		var at := spot.global_position + spot.tag
		if not camera.is_position_behind(at):
			_draw_tag(spot, camera.unproject_position(at))


func _draw_tag(spot: ForSale, at: Vector2) -> void:
	var upgrade := spot.upgrade
	var mine := guy.wallet.has(upgrade)
	var open := smoothstep(0.0, 1.0, _open[spot])
	var about := upgrade.arrives if _news.get(upgrade, 0.0) > 0.0 else upgrade.about
	var small := Vector2(112 if mine else 102, 48)
	var big := Vector2(maxf(_wide(about, 25), _wide(upgrade.title, 34)) + 52, CARD_HIGH)
	var box := Rect2(Vector2.ZERO, small.lerp(big, open))
	box.position = at - Vector2(box.size.x / 2.0, box.size.y)
	# A card never falls off the screen.
	if open > 0.0:
		box.position = box.position.lerp(box.position.clamp(Vector2(120, 120), size - box.size - Vector2(120, 20)), open)
	if _taken.any(box.intersects):
		return
	_taken.append(box)
	var paint := StyleBoxFlat.new()
	paint.bg_color = Color(ActionButton.CREAM, 0.96)
	paint.set_corner_radius_all(14)
	paint.border_color = Color("3f6b57") if mine else Color("8f603c")
	paint.set_border_width_all(4)
	paint.shadow_color = Color(0, 0, 0, 0.3)
	paint.shadow_size = 5
	paint.shadow_offset = Vector2(0, 3)
	draw_style_box(paint, box)
	var middle := box.get_center().x
	if open > 0.9:
		_write(upgrade.title, Vector2(middle - _wide(upgrade.title, 34) / 2.0, box.position.y + 40), 34, ActionButton.INK)
		_write(about, Vector2(middle - _wide(about, 25) / 2.0, box.position.y + 70), 25, Color(ActionButton.INK, 0.8))
	elif open > 0.1:
		return
	var low := box.end.y - 24
	if mine:
		_write("Yours", Vector2(middle - _wide("Yours", 28) / 2.0, low + 10), 28, Color("2f6b4c"))
	else:
		var price := str(upgrade.price)
		var left := middle - (38 + _wide(price, 32)) / 2.0
		Icons.draw(self, Icons.Kind.CONE, Vector2(left + 15, low), 0.38)
		_write(price, Vector2(left + 38, low + 11), 32, ActionButton.INK)


func _wide(words: String, high: int) -> float:
	return get_theme_default_font().get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, high).x


func _write(words: String, at: Vector2, high: int, color: Color) -> void:
	draw_string(get_theme_default_font(), at, words, HORIZONTAL_ALIGNMENT_LEFT, -1, high, color)
