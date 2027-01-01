class_name BoxMenu
extends WoodenMenu
## The inside of the bear-proof box. A tap moves everything of one kind between the
## backpack and the box.

const CARD := Vector2(150, 188)
const GAP := 14.0

# The backpack on the left, and the box on the right.
var _sides: Array[Stash] = []
var _pop: Dictionary[Item, float] = {}


func _ready() -> void:
	add_to_group(&"box_menu")


func open_box(bag: Stash, box: Stash) -> void:
	_sides = [bag, box]
	open()


func _process(delta: float) -> void:
	for item in _pop:
		if _pop[item] > 0.0:
			_pop[item] = maxf(_pop[item] - delta * 5.0, 0.0)
			queue_redraw()


func _board_size() -> Vector2:
	return Vector2(1040, 430)


func _press(at: Vector2) -> void:
	for side in 2:
		for i in Items.ALL.size():
			if _card(side, i).has_point(at):
				_sides[side].move_to(_sides[1 - side], Items.ALL[i])
				_pop[Items.ALL[i]] = 1.0
				queue_redraw()


func _half(side: int) -> Rect2:
	var board := _board()
	var wide := (board.size.x - 24.0 * 3.0) / 2.0
	return Rect2(board.position + Vector2(24.0 + side * (wide + 24.0), 90), Vector2(wide, 262))


func _card(side: int, i: int) -> Rect2:
	var half := _half(side)
	var left := half.get_center().x - (CARD.x * Items.ALL.size() + GAP * (Items.ALL.size() - 1)) / 2.0
	return Rect2(Vector2(left + i * (CARD.x + GAP), half.position.y + 60), CARD)


func _draw() -> void:
	if not is_open:
		return
	_draw_menu("Bear-proof box")
	for side in 2:
		var half := _half(side)
		_draw_box(half, false)
		_write_middle(["Backpack", "Box"][side], Vector2(half.get_center().x, half.position.y + 44), 32, YELLOW)
		for i in Items.ALL.size():
			_draw_item(side, Items.ALL[i], _card(side, i))
	_write_middle("Tap to move it to the other side", Vector2(_board().get_center().x, _board().end.y - 26), 27, ClockFace.CREAM)


func _draw_item(side: int, item: Item, card: Rect2) -> void:
	var stash := _sides[side]
	var has := stash.count(item)
	var see := 1.0 if has > 0 else 0.35
	_draw_box(card, false)
	Icons.draw(self, item.icon, card.position + Vector2(CARD.x / 2.0, 66), 0.85 * (1.0 + 0.2 * _pop.get(item, 0.0)), see)
	_write_middle("%d/%d" % [has, stash.limit(item)], Vector2(card.get_center().x, card.end.y - 42), 32, Color(ClockFace.CREAM, see))
	_write_middle(item.title, Vector2(card.get_center().x, card.end.y - 13), 22, Color(ClockFace.CREAM, see))
