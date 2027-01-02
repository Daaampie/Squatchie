class_name SaveGame
extends Node
## Keeps the game on the phone by itself. There is no save button: it saves every
## morning, after selling and buying, every half minute, and when the player leaves.
##
## A node that wants to be kept joins the group "saved" and has two functions:
## `save_state` returns what it has to remember (or null for nothing), and
## `load_state` puts that back.

## The automatic checks empty this, so they never touch a real game.
static var file := "user://game.json"

const VERSION := 1
const EVERY := 30.0

@export var guy: Player
@export var camera: FollowCamera
@export var daylight: Daylight

var _wait := 0.0
var _soon := false
var _over := false


# After everything else in the scene is ready, and before WarmUp.
func _ready() -> void:
	add_to_group(&"save_game")
	_load()
	daylight.dawn.connect(save_soon)
	guy.wallet.changed.connect(save_soon)


func _process(delta: float) -> void:
	_wait += delta
	if _soon or _wait > EVERY:
		save()


func _notification(what: int) -> void:
	if what in [NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_WM_CLOSE_REQUEST, NOTIFICATION_WM_GO_BACK_REQUEST] and is_node_ready():
		save()


## Saves in the next frame, when everything that belongs together has changed.
func save_soon() -> void:
	_soon = true


func save() -> void:
	_wait = 0.0
	_soon = false
	# During WarmUp he is in the store for a moment, and that is not where he belongs.
	if _over or not file or get_tree().get_first_node_in_group(&"warm_up"):
		return
	var things := {}
	for node in get_tree().get_nodes_in_group(&"saved"):
		var state: Variant = node.save_state()
		if state != null:
			things[str(owner.get_path_to(node))] = state
	# First a new file and then the swap, so a phone that dies halfway breaks nothing.
	var paper := FileAccess.open(file + ".new", FileAccess.WRITE)
	if not paper or not paper.store_string(JSON.stringify({"version": VERSION, "things": things})):
		push_warning("The game could not be saved.")
		return
	paper.close()
	DirAccess.rename_absolute(file + ".new", file)


## Throws the saved game away and starts again on the first morning.
func start_over() -> void:
	if file:
		DirAccess.remove_absolute(file)
		(get_tree().get_first_node_in_group(&"album") as Album).clear()
	# Nothing of the old game may be saved any more.
	_over = true
	get_tree().reload_current_scene()


func _load() -> void:
	if not file or not FileAccess.file_exists(file):
		return
	var json := JSON.new()
	if json.parse(FileAccess.get_file_as_string(file)) != OK or json.data is not Dictionary:
		push_warning("The saved game could not be read.")
		return
	var things: Dictionary = json.data.get("things", {})
	for path: String in things:
		# A thing that is not in the game any more is left out.
		var node := owner.get_node_or_null(path)
		if node and node.has_method(&"load_state"):
			node.load_state(things[path])
	camera.leave_room()
