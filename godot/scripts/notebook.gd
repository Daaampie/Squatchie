class_name Notebook
extends WoodenMenu
## His notebook, and the button that opens it. The left page shows the clues he
## found, and the right page what they tell him. It opens by itself for a new clue.
##
## The pages and the little paintings are one picture (blender/paint_clues.py), and
## only the words are written here. It is drawn again only while something moves.

const PICTURE := preload("res://assets/textures/notebook.png")
const HAND := preload("res://assets/fonts/PatrickHand.ttf")
const INK := Color("3a2c26")
const PENCIL := Color("85755f")
const RED_INK := Color("a5352b")

const BUTTON_AT := Vector2(84, 150)
const BUTTON_SIZE := 34.0

## All places are measured on a screen of this size. The notebook stays in the middle.
const SCREEN := Vector2(1616, 720)
## The same numbers as in paint_clues.py.
const PAGES := Rect2(186, 22, 1236, 690)
const SHARP := 1.5
const CELL := Vector2(290, 200)
const BOARD := Rect2(196, 30, 1224, 674)
const LEFT_PAGE := 260.0
const RIGHT_PAGE := 856.0
## The middle of the first picture on each page, and how far apart they are.
const FOUND_AT := Vector2(376, 206)
const FOUND_STEP := 186.0
const ANSWER_AT := Vector2(996, 187)
const ANSWER_STEP := 142.0

## Seconds since a new clue: when it is taped in, when he writes about it, and when
## he knows what it means.
const TAPED := 0.35
const DROP := 0.25
const WRITES := 0.8
const LETTERS := 42.0
const PAUSE := 0.35

var _found: Dictionary[Clue, bool] = {}
# The clue that is being added now, or null, and since when.
var _new: Clue
var _time := 0.0


func _enter_tree() -> void:
	add_to_group(&"notebook")
	add_to_group(&"saved")


func _ready() -> void:
	set_process(false)


func save_state() -> Variant:
	return _found.keys().map(func(clue: Clue) -> String: return clue.key())


func load_state(state: Array) -> void:
	for clue in Clues.ALL:
		if clue.key() in state:
			_found[clue] = true


func has(clue: Clue) -> bool:
	return clue in _found


func knows_everything() -> bool:
	return _found.size() == Clues.ALL.size()


## Opens the notebook and puts a new clue in it.
func find(clue: Clue) -> void:
	if has(clue):
		return
	_found[clue] = true
	_new = clue
	_time = 0.0
	(get_tree().get_first_node_in_group(&"save_game") as SaveGame).save()
	open()
	set_process(true)


func close() -> void:
	_new = null
	set_process(false)
	super()


# Only while a new clue is being added.
func _process(delta: float) -> void:
	_time += delta
	if _time > _ends(_new):
		_new = null
		set_process(false)
	queue_redraw()


func _input(event: InputEvent) -> void:
	if current:
		super(event)
		return
	var touch := event as InputEventScreenTouch
	if touch and touch.pressed and not touch.canceled and touch.position.distance_to(BUTTON_AT) < BUTTON_SIZE * 1.4 and can_open():
		open()
		get_viewport().set_input_as_handled()


func _board() -> Rect2:
	return Rect2(BOARD.position + _corner(), BOARD.size)


func _cross() -> Vector2:
	return Vector2(1400, 50) + _corner()


func _corner() -> Vector2:
	return (size - SCREEN) / 2.0


func _draw() -> void:
	if not is_open:
		if not current:
			draw_circle(BUTTON_AT, BUTTON_SIZE, Color(ActionButton.INK, 0.5), true, -1.0, true)
			Icons.draw(self, Icons.Kind.NOTEBOOK, BUTTON_AT, 0.5)
		return
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.04, 0.06, 0.07, 0.6))
	draw_set_transform(_corner())
	draw_texture_rect_region(PICTURE, PAGES, Rect2(Vector2.ZERO, PAGES.size * SHARP))
	_pen("Clues", Vector2(LEFT_PAGE, 98), 44, INK)
	_pen("My plan", Vector2(RIGHT_PAGE, 98), 44, INK)
	for i in Clues.ALL.size():
		_draw_clue(i, Clues.ALL[i])
	var left := Clues.ALL.size() - _found.size()
	if left == 0 and not _new:
		var album: Album = get_tree().get_first_node_in_group(&"album")
		_pen_middle("I saw him! He is real!" if album.taken > 0 else "Now I know where to wait for him!", Vector2(1114, 622), 36, INK)
		draw_line(Vector2(886, 640), Vector2(1338, 634), RED_INK, 4.0, true)
	elif left > 0:
		_pen_middle(["", "One more to find.", "Two more to find.", "I need to look around."][left], Vector2(1114, 622), 32, PENCIL)
	draw_set_transform(Vector2.ZERO)
	draw_cross(_cross())


func _draw_clue(i: int, clue: Clue) -> void:
	var at := FOUND_AT + Vector2(0, FOUND_STEP * i)
	var answer_at := ANSWER_AT + Vector2(0, ANSWER_STEP * i)
	# How long ago he found it. INF is before he opened the notebook.
	var ago := (_time if clue == _new else INF) if has(clue) else -INF
	_pen(clue.question, answer_at + Vector2(122, -16), 27, RED_INK)
	if ago < TAPED:
		# The hint goes over two lines when it is long.
		draw_multiline_string(HAND, Vector2(520, at.y - 4), clue.hint, HORIZONTAL_ALIGNMENT_LEFT, 250, 27, 2, PENCIL)
	else:
		_draw_picture(i, 0, at, clampf((ago - TAPED) / DROP, 0.0, 1.0))
		var letters := (ago - WRITES) * LETTERS
		for k in clue.notes.size():
			if letters > 0.0:
				_pen(clue.notes[k], Vector2(520, at.y - 26 + 38 * k), 27, INK, letters)
			letters -= clue.notes[k].length()
	var knows := ago - _writes_until(clue) - PAUSE
	if knows > 0.0:
		_draw_picture(i, 1, answer_at, clampf(knows / DROP, 0.0, 1.0))
		_pen(clue.answer, answer_at + Vector2(122, 28), 34, INK, (knows - DROP) * LETTERS)
	else:
		_pen("Not sure yet", answer_at + Vector2(122, 28), 32, PENCIL)


# It lands on the page: `down` goes from 0 to 1.
func _draw_picture(i: int, row: int, at: Vector2, down: float) -> void:
	var room := CELL * (1.0 + 0.35 * (1.0 - down) * (1.0 - down))
	draw_texture_rect_region(PICTURE, Rect2(at - room / 2.0, room), Rect2(Vector2(CELL.x * i, PAGES.size.y + CELL.y * row) * SHARP, CELL * SHARP), Color(1, 1, 1, down))


func _writes_until(clue: Clue) -> float:
	return WRITES + "".join(clue.notes).length() / LETTERS


func _ends(clue: Clue) -> float:
	return _writes_until(clue) + PAUSE + DROP + clue.answer.length() / LETTERS + 0.1


func _pen(words: String, at: Vector2, high: int, color: Color, letters := INF) -> void:
	if letters > 0.0:
		draw_string(HAND, at, words if letters >= words.length() else words.left(ceili(letters)), HORIZONTAL_ALIGNMENT_LEFT, -1, high, color)


func _pen_middle(words: String, at: Vector2, high: int, color: Color) -> void:
	_pen(words, at - Vector2(HAND.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, high).x / 2.0, 0), high, color)
