class_name Photo
extends RefCounted
## One photo of Squatchie. The picture is a real screenshot, kept next to the saved
## game. The longer he was in the frame, the sharper it is and the more it pays.

## From bad to good. `from` is how sharp it has to be, from 0 to 1, `blur` is how
## blurry the picture gets, and `worth` is in cones.
const LEVELS: Array[Dictionary] = [
	{"from": 0.0, "blur": 9, "worth": 10, "title": "A blurry blob", "says": "Is that him? Or my thumb?", "thanks": "A brown blob! I have a whole wall of those."},
	{"from": 0.4, "blur": 4, "worth": 25, "title": "That could be him!", "says": "You can almost see his face.", "thanks": "Ooh, is that an arm? Nobody will believe us!"},
	{"from": 0.85, "blur": 0, "worth": 50, "title": "It's really him!", "says": "The best photo of my whole vacation.", "thanks": "Well, I'll be! This one goes above the counter!"},
]
const PAPER := Color("efe6d0")
## The flash makes everything a little warmer.
const WARM := Color(1.16, 1.02, 0.84)

var number := 0
var quality := 0
var picture: Texture2D


static func level_for(sharp: float) -> int:
	var best := 0
	for i in LEVELS.size():
		if sharp >= LEVELS[i].from:
			best = i
	return best


func level() -> Dictionary:
	return LEVELS[quality]


func file() -> String:
	return "user://photo_%d.png" % number


## Makes the picture as blurry as its quality, and keeps it on the phone.
func develop(shot: Image) -> void:
	shot.convert(Image.FORMAT_RGB8)
	shot.resize(480, 320, Image.INTERPOLATE_LANCZOS)
	# It is dark out there, and the flash helps a little.
	shot.adjust_bcs(1.5, 1.1, 0.95)
	var blur: int = level().blur
	if blur:
		shot.resize(480 / blur, 320 / blur, Image.INTERPOLATE_LANCZOS)
		shot.resize(480, 320, Image.INTERPOLATE_CUBIC)
	picture = ImageTexture.create_from_image(shot)
	if SaveGame.file:
		shot.save_png(file())


func read() -> void:
	if FileAccess.file_exists(file()):
		var shot := Image.load_from_file(file())
		if shot:
			picture = ImageTexture.create_from_image(shot)


## The photo with a paper edge.
func draw(on: CanvasItem, box: Rect2, edge: float) -> void:
	on.draw_rect(Rect2(box.position + Vector2(3, 5), box.size), Color(0, 0, 0, 0.3))
	on.draw_rect(box, PAPER)
	var inner := box.grow(-edge)
	on.draw_rect(inner, Color("1b2a33"))
	if picture:
		on.draw_texture_rect(picture, inner, false, WARM)
	else:
		Icons.draw(on, Icons.Kind.CAMERA, inner.get_center(), inner.size.y / 160.0)
