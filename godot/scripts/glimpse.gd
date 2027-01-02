class_name Glimpse
extends Node3D
## The glimpse of Squatchie. When the notebook is full, he puts stew in the ring of
## stones, hides behind a log and waits for the night. Squatchie comes, eats, looks
## around and leaves. He is there once a night, and nothing is lost when it goes
## wrong: another night, another bowl.

enum Bowl { NONE, FULL, EMPTY }
enum Visit { NOBODY, QUIET, COMING, EATING, LOOKING, LEAVING, STARTLED, GONE }

## Seconds that it stays quiet before he comes, and how long he looks at the camera.
const QUIET := 9.0
const LOOKS := 4.0
## When he takes the bowl from the ground and puts it back, in seconds.
const TAKES := 0.95
const PUTS_BACK := 5.3
const EATS := 6.0
const COMES: Array[Vector3] = [Vector3(107.5, 0, -19.5), Vector3(107.0, 0, -15.3), Vector3(108.0, 0, -13.35)]
const STARTS := Vector3(107.9, 0, -22.0)
const LEAVES: Array[Vector3] = [Vector3(109.8, 0, -14.8), Vector3(111.2, 0, -18.5), Vector3(111.0, 0, -25.0)]

var bowl := Bowl.NONE
var visit := Visit.NOBODY

# The day of his last visit, so he comes once a night.
var _came := 0
var _time := 0.0
var _guy: Player
var _day_speed := 1.0
var _new_photo: Photo

@onready var _stew: Node3D = $Bowl
@onready var _food: Node3D = $Bowl.find_child("food")
@onready var _squatchie: Squatchie = $Squatchie
@onready var _eyes: Node3D = $Eyes
@onready var _hide_at: Node3D = $HideSpot
@onready var _daylight: Daylight = get_tree().get_first_node_in_group(&"daylight")
@onready var _view: CameraView = get_tree().get_first_node_in_group(&"camera_view")
@onready var _book: Notebook = get_tree().get_first_node_in_group(&"notebook")
@onready var _album: Album = $Album


func _enter_tree() -> void:
	add_to_group(&"glimpse")
	add_to_group(&"saved")


func _ready() -> void:
	_eyes.hide()
	_show_bowl()
	_daylight.dawn.connect(_on_dawn)
	_squatchie.arrived.connect(_on_arrived)


func save_state() -> Dictionary:
	return {"bowl": bowl, "came": _came}


func load_state(state: Dictionary) -> void:
	bowl = int(state.bowl) as Bowl
	_came = int(state.came)
	# It was still night when he left the game, or the morning came without him.
	if bowl == Bowl.EMPTY and _came != _daylight.day:
		bowl = Bowl.NONE
	_show_bowl()


## True when he knows about the stew, and there is none in the ring.
func wants_stew() -> bool:
	return _book.knows_everything() and bowl == Bowl.NONE


func can_wait() -> bool:
	return bowl == Bowl.FULL and _came != _daylight.day


func put_down(guy: Player) -> void:
	guy.has_stew = false
	bowl = Bowl.FULL
	_show_bowl()
	_stew.scale = Vector3.ONE * 0.5
	create_tween().tween_property(_stew, ^"scale", Vector3.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	if can_wait():
		_view.say("Now I hide behind that log.", 4.0)
	else:
		_view.say("He was here tonight. Maybe tomorrow!", 4.0)


func hide_him(guy: Player) -> void:
	_guy = guy
	await guy.step_to(_hide_at.global_position, $Bowl.global_position)
	# He squats already while the evening goes by.
	guy.hiding = true
	_look_at_ring(true)
	if not _daylight.is_night():
		_view.say("Now I wait until it gets dark...", 2.0)
		await _daylight.skip_to_night(guy)
	# The night waits with him.
	_day_speed = _daylight.speed
	_daylight.speed = 0.0
	_view.start()
	_view.say("Shh... don't move.")
	visit = Visit.QUIET
	_time = 0.0


func stand_up() -> void:
	var was := visit
	_guy.hiding = false
	_view.stop()
	_look_at_ring(false)
	_daylight.speed = _day_speed
	if was == Visit.QUIET:
		visit = Visit.NOBODY
		_eyes.hide()
	elif was in [Visit.COMING, Visit.EATING, Visit.LOOKING, Visit.LEAVING]:
		_view.say("Oh no, he saw me!")
		_scare()
	elif was == Visit.GONE:
		visit = Visit.NOBODY


func photograph() -> void:
	var there := _squatchie.visible
	var hit := _view.sees_him()
	var sharp := _view.sharp
	_guy.resting = true
	var shot: Image = await _view.take()
	_guy.resting = false
	_view.flash_now()
	_view.lower()
	Input.vibrate_handheld(60)
	if hit:
		_view.has_film = false
		_new_photo = _album.add(sharp, shot)
		_view.say("Got him!")
	else:
		_view.say("Oops, that was the forest." if not there else "Oh no, I missed him!")
	if there and visit != Visit.STARTLED:
		_scare()


func _process(delta: float) -> void:
	if visit == Visit.NOBODY:
		return
	var before := _time
	_time += delta
	match visit:
		Visit.QUIET:
			if _passed(before, 3.6):
				_view.say("What was that?")
			# Two eyes between the trees. They blink once.
			_eyes.visible = _time > 3.8 and _time < 7.2 and not (_time > 5.4 and _time < 5.6)
			if _time > QUIET:
				_come()
		Visit.COMING:
			if _passed(before, 3.2) and not _view.is_up:
				_view.say("It's HIM! My camera, quick!", 4.0)
		Visit.EATING:
			if _passed(before, TAKES):
				_stew.hide()
				_squatchie.hold_bowl(true)
			if _passed(before, PUTS_BACK):
				_squatchie.hold_bowl(false)
				bowl = Bowl.EMPTY
				_show_bowl()
			if _time > EATS:
				_enter(Visit.LOOKING)
				_squatchie.stand()
				_squatchie.turn_to(_guy.global_position)
				_squatchie.looks_at = _guy
				_view.say("He looks right at me...")
		Visit.LOOKING:
			if _time > LOOKS:
				_enter(Visit.LEAVING)
				_view.stands_still = false
				_squatchie.looks_at = null
				_squatchie.walk(LEAVES)
		Visit.STARTLED:
			if _passed(before, 0.9):
				_squatchie.hurry(LEAVES)


func _come() -> void:
	_eyes.hide()
	_came = _daylight.day
	_enter(Visit.COMING)
	_squatchie.appear(STARTS, COMES[0])
	_squatchie.walk(COMES)
	_view.squatchie = _squatchie
	_view.stands_still = false


func _on_arrived() -> void:
	if visit == Visit.COMING:
		_enter(Visit.EATING)
		_squatchie.turn_to($Bowl.global_position)
		_squatchie.eat()
		_view.stands_still = true
	elif visit in [Visit.LEAVING, Visit.STARTLED]:
		_squatchie.vanish()
		_view.squatchie = null
		_enter(Visit.GONE)
		if _new_photo:
			_show_photo()
		elif _guy.hiding:
			_view.say("He's gone. Maybe another night...", 5.0)
			stand_up()
		else:
			visit = Visit.NOBODY


# The bowl stays where it is, also when he had it in his hands. He did taste it.
func _scare() -> void:
	if visit == Visit.EATING and _time > TAKES:
		bowl = Bowl.EMPTY
	_show_bowl()
	_squatchie.looks_at = _guy
	_squatchie.startle()
	_enter(Visit.STARTLED)


func _show_photo() -> void:
	var card: PhotoCard = get_tree().get_first_node_in_group(&"photo_card")
	card.show_photo(_new_photo)
	_new_photo = null
	await card.seen
	if _guy.hiding:
		stand_up()
	visit = Visit.NOBODY
	_view.say("They buy this at Bass Squatch!", 4.0)


func _enter(next: Visit) -> void:
	visit = next
	_time = 0.0


func _passed(before: float, moment: float) -> bool:
	return before < moment and _time >= moment


func _look_at_ring(ring: bool) -> void:
	var camera := get_viewport().get_camera_3d() as FollowCamera
	if not camera:
		return
	if ring:
		camera.look_at_place($Look.global_position, 1.1)
	else:
		camera.look_at_him()


func _on_dawn() -> void:
	if bowl == Bowl.EMPTY:
		bowl = Bowl.NONE
		_show_bowl()


func _show_bowl() -> void:
	_stew.visible = bowl != Bowl.NONE
	_food.visible = bowl == Bowl.FULL
