class_name PhotoCard
extends WoodenMenu
## The new photo, big. The game waits until he has seen it.

signal seen

const HAND := preload("res://assets/fonts/PatrickHand.ttf")

var _photo: Photo


func show_photo(photo: Photo) -> void:
	_photo = photo
	open()


func close() -> void:
	super()
	_photo = null
	seen.emit()


# A tap anywhere is enough.
func _press(_at: Vector2) -> void:
	close()


func _board_size() -> Vector2:
	return Vector2(660, 560)


func _draw() -> void:
	if not is_open:
		return
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.04, 0.06, 0.07, 0.7))
	var paper := _board()
	draw_rect(Rect2(paper.position + Vector2(5, 10), paper.size), Color(0, 0, 0, 0.4))
	draw_rect(paper, Photo.PAPER)
	_photo.draw(self, Rect2(paper.position + Vector2(24, 24), Vector2(612, 408)), 0.0)
	_pen(_photo.level().title, 482, 50, Color("7a2f22"))
	_pen(_photo.level().says, 528, 32, Color("3d3833"))
	draw_cross(_cross())


func _pen(words: String, down: float, high: int, color: Color) -> void:
	var paper := _board()
	draw_string(HAND, paper.position + Vector2(0, down), words, HORIZONTAL_ALIGNMENT_CENTER, paper.size.x, high, color)
