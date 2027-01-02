class_name Player
extends CharacterBody3D
## The vacation guy. A small push of the joystick walks, a full push runs.

@export var joystick: Joystick
## Speeds in meters per second.
@export var walk_speed := 1.8
@export var run_speed := 5.0
## Pushes up to `walk_until` walk, pushes from `run_from` run. In between the
## speed rises smoothly.
@export_range(0.0, 1.0) var walk_until := 0.55
@export_range(0.0, 1.0) var run_from := 0.9
## How quickly he gets up to speed and stops, in meters per second, per second.
@export var acceleration := 22.0
## How quickly he turns to face where he is going. Higher is snappier.
@export var turn_speed := 12.0

## Steps per second are twice this, chosen so that his feet don't slide.
const WALK_STRIDES := 1.9
const RUN_STRIDES := 2.5

## For every movement at a spot: how long it takes, when it does its work (both in
## seconds) and how far he stands from the middle of the spot, in meters.
const WORK := {
	&"Chop": {"time": 0.85, "moment": 0.48, "from": 1.08},
	&"Tend": {"time": 1.7, "moment": 1.2, "from": 1.35},
	&"Eat": {"time": 2.9, "moment": 2.5, "from": 1.5},
	&"Drink": {"time": 2.9, "moment": 2.5, "from": 1.5},
}

## The bigger backpack from the store.
const BIG_PACK := preload("res://data/upgrades/backpack.tres")

## How much faster he is when he is well fed.
const FED_BOOST := 1.15
## Nobody can be well fed for longer than this, in seconds. It is a whole day.
const FULL := 900.0

const CUP := preload("res://assets/models/cup.glb")
## The place of the cup next to his right fist, when he stands with his arms down. The
## ear of the cup is in his fist.
const CUP_AT := Transform3D(Basis.FLIP_X * Basis.FLIP_Z, Vector3(-0.35, 0.63, 0.082))

var bag := Stash.new(Stash.Kind.BAG)
var wallet := Wallet.new()

## How long he is still well fed, in seconds, and how long that was at first.
var fed_left := 0.0
var fed_for := 1.0

## True while he sleeps or rests. Then he doesn't react to anything.
var resting := false

## A bowl of stew in his backpack, for Squatchie.
var has_stew := false:
	set(value):
		has_stew = value
		bag.changed.emit()

## True while he squats behind the log with his camera. Then the joystick is for the
## camera, and the action button still works.
var hiding := false:
	set(value):
		hiding = value
		_camera.visible = value

## Which way he looks.
var facing: float:
	get:
		return _body.rotation.y
	set(value):
		_body.rotation.y = value

var _cup: Node3D = CUP.instantiate()
var _spying := 0.0
var _trail := Vector3.ZERO
var _work: Dictionary = {}
var _work_at := Vector3.ZERO
var _work_left := 0.0
var _work_from := 0.0

@onready var _body: Node3D = $Body
@onready var _animations: AnimationTree = $AnimationTree
@onready var _axe: Node3D = _part("axe")
@onready var _meal: Node3D = _part("meal")
@onready var _big_pack: Node3D = _part("big_pack")
@onready var _camera: Node3D = _part("camera")
# The first three logs in his backpack are visible on top of it.
@onready var _logs: Array[Node3D] = [_part("log_1"), _part("log_2"), _part("log_3")]


func _enter_tree() -> void:
	add_to_group(&"player")
	add_to_group(&"saved")


func save_state() -> Dictionary:
	# In a building he comes back at the door.
	var room := StoreVisit.current(get_tree())
	var at := room.outside_at.global_position if room else global_position
	return {"at": [at.x, at.y, at.z], "facing": facing, "wallet": wallet.save_state(), "bag": bag.save_state(), "fed_left": fed_left, "fed_for": fed_for, "stew": has_stew}


func load_state(state: Dictionary) -> void:
	# A little higher, so he never starts inside the ground.
	global_position = Vector3(state.at[0], state.at[1] + 0.05, state.at[2])
	facing = state.facing
	reset_physics_interpolation()
	# The bigger backpack first, and then what is in it.
	wallet.load_state(state.wallet)
	bag.load_state(state.bag)
	fed_left = state.fed_left
	fed_for = state.fed_for
	has_stew = state.get("stew", false)


func _ready() -> void:
	var bones: Skeleton3D = $Body/Guy.find_child("Skeleton3D", true, false)
	var hand := BoneAttachment3D.new()
	hand.bone_name = &"Hand.R"
	bones.add_child(hand)
	hand.add_child(_cup)
	_cup.transform = bones.get_bone_global_rest(bones.find_bone(hand.bone_name)).affine_inverse() * CUP_AT
	_axe.hide()
	_meal.hide()
	_cup.hide()
	_big_pack.hide()
	_camera.hide()
	# The second layer is for the moonlight that shines on him alone.
	for part: VisualInstance3D in $Body.find_children("*", "VisualInstance3D", true, false):
		part.layers |= 2
	wallet.got.connect(_on_got)
	bag.changed.connect(_show_logs)
	_show_logs()


## Turns to a spot and plays a movement there. Returns at the moment it does its
## work, such as when the axe hits the tree. `from` is how far he stands from the
## spot, if that is different from the normal distance.
func work(what: StringName, at: Vector3, from := 0.0) -> void:
	_work = WORK[what]
	_work_at = at
	_work_left = _work.time
	_work_from = from if from > 0.0 else float(_work.from)
	_axe.visible = what == &"Chop"
	_meal.visible = what == &"Eat"
	_cup.visible = what == &"Drink"
	_animations.set("parameters/%s/request" % what, AnimationNodeOneShot.ONE_SHOT_REQUEST_FIRE)
	await get_tree().create_timer(_work.moment, false, true).timeout


func is_busy() -> bool:
	return _work_left > 0.0 or resting


func feed(seconds: float) -> void:
	fed_for = seconds
	fed_left = seconds


func is_fed() -> bool:
	return fed_left > 0.0


func has_room_for(seconds: float) -> bool:
	return fed_left + seconds <= FULL


## Steps to a place and looks at something, and then does nothing else until he is there.
func step_to(there: Vector3, look_at_it: Vector3) -> void:
	resting = true
	velocity = Vector3.ZERO
	var way := look_at_it - there
	var turned := facing + angle_difference(facing, atan2(way.x, way.z))
	var step := create_tween().set_parallel().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	step.tween_property(self, ^"global_position", Vector3(there.x, global_position.y, there.z), 0.5)
	step.tween_property(_body, ^"rotation:y", turned, 0.4)
	await step.finished
	resting = false


## Puts him somewhere else at once, looking the way the marker points (+z).
func place_at(marker: Marker3D) -> void:
	global_position = marker.global_position
	velocity = Vector3.ZERO
	# He no longer looks at what he was doing.
	_work_left = 0.0
	_body.global_rotation.y = marker.global_rotation.y
	reset_physics_interpolation()


func _on_got(upgrade: Upgrade) -> void:
	if upgrade == BIG_PACK:
		bag.size = 2
		_big_pack.show()


func _show_logs() -> void:
	for i in _logs.size():
		_logs[i].visible = bag.count(Items.WOOD) > i


func _part(title: String) -> Node3D:
	return $Body/Guy.find_child(title, true, false)


func _physics_process(delta: float) -> void:
	fed_left = maxf(fed_left - delta, 0.0)
	# The camera never turns, so up on the joystick is always away from it.
	var push := joystick.push
	var direction := Vector3(push.x, 0.0, push.y).normalized()
	var target := direction * _speed_for(push.length())
	if is_busy() or hiding:
		direction = Vector3.ZERO
		target = Vector3.ZERO
	if _work_left > 0.0:
		_work_left -= delta
		if _work_left <= 0.0:
			_axe.hide()
			_meal.hide()
			_cup.hide()
		# He looks at his work, and steps to the right distance from it.
		direction = global_position.direction_to(_work_at)
		direction.y = 0.0
		direction = direction.normalized()
		var too_far := Vector2(global_position.x - _work_at.x, global_position.z - _work_at.z).length() - _work_from
		target = direction * clampf(too_far * 8.0, -walk_speed, walk_speed)

	var ground_velocity := Vector3(velocity.x, 0.0, velocity.z)
	ground_velocity = ground_velocity.move_toward(target, acceleration * delta)
	velocity = Vector3(ground_velocity.x, velocity.y, ground_velocity.z)
	if not is_on_floor():
		velocity += get_gravity() * delta
	move_and_slide()

	if direction:
		facing = lerp_angle(facing, atan2(direction.x, direction.z), 1.0 - exp(-turn_speed * delta))
	_spying = move_toward(_spying, 1.0 if hiding else 0.0, delta * 4.0)
	_animations.set(&"parameters/Spy/blend_amount", smoothstep(0.0, 1.0, _spying))
	_animate()


# The trees read this, so they can fade when they stand in front of him. The grass bends
# away from him, and stands up again when his trail has followed him.
func _process(delta: float) -> void:
	var here := get_global_transform_interpolated().origin
	RenderingServer.global_shader_parameter_set(&"player_position", here)
	_trail = here if _trail.distance_to(here) > 4.0 else _trail.lerp(here, 1.0 - exp(-3.5 * delta))
	RenderingServer.global_shader_parameter_set(&"player_trail", _trail)


func _speed_for(strength: float) -> float:
	if strength == 0.0:
		return 0.0
	var speed := lerpf(walk_speed, run_speed, smoothstep(walk_until, run_from, strength))
	return speed * FED_BOOST if is_fed() else speed


# Mixes standing, walking and running to match how fast he really goes, so he
# also stands still when he pushes against a tree.
func _animate() -> void:
	var real := get_real_velocity()
	var speed := Vector2(real.x, real.z).length()
	var strides := remap(speed, walk_speed, run_speed, WALK_STRIDES, RUN_STRIDES)
	if speed < walk_speed:
		strides = WALK_STRIDES * maxf(speed / walk_speed, 0.5)
	_animations.set(&"parameters/Moving/blend_amount", smoothstep(0.0, walk_speed * 0.7, speed))
	_animations.set(&"parameters/Pace/blend_position", inverse_lerp(walk_speed, run_speed, speed))
	_animations.set(&"parameters/Strides/scale", strides)
