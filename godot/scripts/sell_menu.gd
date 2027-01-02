class_name SellMenu
extends WoodenMenu
## Selling at the counter: one thing at a time, or everything of one kind.

const CARD := Vector2(470, 222)
const HELLO := "Hi there, camper! What did you find for me?"
const NOTHING := "Bring me berries or firewood, and I'll pay you in %s."

var _guy: Player
var _album: Album
var _says := ""
# How much the cones jump, from 1 to 0, after he gets some.
var _pop := 0.0


func _ready() -> void:
	add_to_group(&"sell_menu")


func open_shop(guy: Player) -> void:
	_guy = guy
	_album = get_tree().get_first_node_in_group(&"album")
	var has_some := Items.ALL.any(func(item: Item) -> bool: return guy.bag.count(item) > 0)
	_says = Album.HELLO if _album.photos else HELLO if has_some else NOTHING % Wallet.MONEY
	open()


func _process(delta: float) -> void:
	if _pop > 0.0:
		_pop = maxf(_pop - delta * 4.0, 0.0)
		queue_redraw()


func _board_size() -> Vector2:
	# His photos lie below the other things.
	return Vector2(1040, 430 if not _has_photos() else 610)


func _has_photos() -> bool:
	return _album != null and not _album.photos.is_empty()


func _press(at: Vector2) -> void:
	if _has_photos() and _photo_button().has_point(at):
		var photo := _album.best()
		_album.remove(photo)
		_guy.wallet.earn(photo.level().worth)
		_says = photo.level().thanks
		_pop = 1.0
		Input.vibrate_handheld(20)
		queue_redraw()
		return
	for i in Items.ALL.size():
		for all: bool in [false, true]:
			if _button(i, all).has_point(at):
				_sell(Items.ALL[i], _guy.bag.count(Items.ALL[i]) if all else 1)


func _sell(item: Item, amount: int) -> void:
	var sold := _guy.bag.take(item, amount)
	if sold == 0:
		return
	_guy.wallet.earn(sold * item.worth)
	_says = item.thanks
	_pop = 1.0
	Input.vibrate_handheld(20)
	queue_redraw()


func _card(i: int) -> Rect2:
	var board := _board()
	return Rect2(Vector2(board.get_center().x + (i - Items.ALL.size() / 2.0) * (CARD.x + 20.0) + 10.0, board.position.y + 96), CARD)


func _button(i: int, all: bool) -> Rect2:
	var card := _card(i)
	return Rect2(card.position + Vector2(18 + (222 if all else 0), 134), Vector2(212, 72))


func _photo_card() -> Rect2:
	var first := _card(0)
	return Rect2(first.position + Vector2(0, CARD.y + 20), Vector2(CARD.x * 2.0 + 20.0, 160))


func _photo_button() -> Rect2:
	var card := _photo_card()
	return Rect2(Vector2(card.end.x - 230, card.position.y + 44), Vector2(212, 72))


func _draw_photos() -> void:
	var card := _photo_card()
	var photo := _album.best()
	_draw_box(card, false)
	photo.draw(self, Rect2(card.position + Vector2(22, 14), Vector2(198, 132)), 5.0)
	_write(photo.level().title, card.position + Vector2(246, 72), 34, ClockFace.CREAM)
	_write("You have %d" % _album.photos.size(), card.position + Vector2(246, 110), 26, Color(ClockFace.CREAM, 0.85))
	_draw_button(_photo_button(), "Sell", photo.level().worth, 1.0)


func _draw() -> void:
	if not is_open:
		return
	_draw_menu("Sell")
	# Many cones need more room, or the last number hides behind the cross.
	var wide := get_theme_default_font().get_string_size(str(_guy.wallet.cones), HORIZONTAL_ALIGNMENT_LEFT, -1, 36).x
	var purse := Vector2(_cross().x - maxf(130.0, wide + 72.0), _cross().y)
	Icons.draw(self, Icons.Kind.CONE, purse, 0.5 * (1.0 + 0.35 * _pop))
	_write(str(_guy.wallet.cones), purse + Vector2(28, 13), 36, YELLOW)
	for i in Items.ALL.size():
		var item := Items.ALL[i]
		var has := _guy.bag.count(item)
		var see := 1.0 if has > 0 else 0.4
		var card := _card(i)
		_draw_box(card, false)
		Icons.draw(self, item.icon, card.position + Vector2(74, 70), 0.95, see)
		_write(item.title, card.position + Vector2(146, 60), 34, Color(ClockFace.CREAM, see))
		_write("You have %d" % has, card.position + Vector2(146, 98), 26, Color(ClockFace.CREAM, 0.85 * see))
		for all: bool in [false, true]:
			_draw_button(_button(i, all), "All" if all else "One", item.worth * (has if all else 1), see)
	if _has_photos():
		_draw_photos()
	_write_middle(_says, Vector2(_board().get_center().x, _board().end.y - 42), 30, ClockFace.CREAM)


func _draw_button(box: Rect2, word: String, cones: int, see: float) -> void:
	var paint := StyleBoxFlat.new()
	paint.bg_color = Color(Color("3f6b57"), see)
	paint.set_corner_radius_all(16)
	draw_style_box(paint, box)
	var middle := box.get_center().y
	_write(word, Vector2(box.position.x + 20, middle + 11), 32, Color(ClockFace.CREAM, see))
	Icons.draw(self, Icons.Kind.CONE, Vector2(box.position.x + 118, middle), 0.44, see)
	_write("+%d" % cones, Vector2(box.position.x + 142, middle + 11), 32, Color(YELLOW, see))
