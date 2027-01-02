class_name StoreVisit
extends Node3D
## The inside of a building: Bass Squatch or The Big Sip. It lies far away from the map,
## and only one of them is there at a time, so the phone never draws both.

@export var guy: Player
@export var camera: FollowCamera
@export var outdoors: Node3D
@export var daylight: Daylight
@export var fade: Fade
## The colors and the light of the room. The camera carries them while he is inside.
@export var colors: Environment
## Where in the room the camera follows him. Closer to a wall it stays behind.
@export var camera_area := AABB(Vector3(-4, 0, -0.5), Vector3(8, 0, 2.7))
## Where he stands after he came in, and after he went out again.
@export var inside_at: Marker3D
@export var outside_at: Marker3D

## The screen takes this long to go dark, in seconds, and the same to come back.
const DARK := 0.35

var is_inside := false

@onready var _room: Node3D = $Room
# Where the camera is compared to him.
@onready var _view: Marker3D = $View


func _enter_tree() -> void:
	add_to_group(&"store_visit")


func _ready() -> void:
	_room.hide()


## The room where he is now, or null when he is outside.
static func current(tree: SceneTree) -> StoreVisit:
	for visit: StoreVisit in tree.get_nodes_in_group(&"store_visit"):
		if visit.is_inside:
			return visit
	return null


func go_in(who: Player) -> void:
	await _walk_through(who, true, inside_at)


func go_out(who: Player) -> void:
	await _walk_through(who, false, outside_at)


## Changes places at once, without going dark.
func set_inside(inside: bool) -> void:
	is_inside = inside
	_room.visible = inside
	outdoors.visible = not inside
	daylight.outdoors = not inside
	if inside:
		camera.enter_room(_view.transform, global_transform * camera_area, colors)
	else:
		camera.leave_room()


func _walk_through(who: Player, inside: bool, to: Marker3D) -> void:
	who.resting = true
	await fade.to_dark(DARK)
	who.place_at(to)
	set_inside(inside)
	# A moment in the dark for the phone to catch up, and then the camera jumps along.
	await get_tree().physics_frame
	await get_tree().physics_frame
	await get_tree().process_frame
	set_inside(inside)
	who.resting = false
	fade.to_light(DARK)
