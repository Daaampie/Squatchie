extends Node3D
## A phone needs a moment the first time it draws something new, and the game
## stutters then. So while the screen is still dark, this shows everything once that
## is normally hidden: the axe, the fire, the tent, flying wood chips and so on.

@export var guy: Player
@export var fade: Fade
## Everything in here that is hidden gets its turn, one thing after the other.
@export var places: Array[Node3D]
## Things that only appear during the game. Add new effects here.
@export var extras: Array[PackedScene]
## The room behind a door. He and the camera go there for a moment.
@export var store: StoreVisit

## The screen never stays dark for longer than this, in frames.
const LONGEST := 180


func _enter_tree() -> void:
	add_to_group(&"warm_up")


func _ready() -> void:
	# Nothing is drawn during the automatic checks.
	if DisplayServer.get_name() == "headless":
		queue_free()
		return
	guy.resting = true
	# The time waits too, so that no new day begins in the middle of this.
	var speed := store.daylight.speed
	store.daylight.speed = 0.0
	fade.modulate.a = 1.0
	fade.show()
	# The camera looks at him when the game starts.
	global_position = guy.global_position
	for i in extras.size():
		var thing: Node3D = extras[i].instantiate()
		add_child(thing)
		thing.position = Vector3(i - extras.size() / 2.0, 0.5, -1.0)
		if thing is CPUParticles3D:
			thing.emitting = true
	var end := Engine.get_process_frames() + LONGEST
	# The fire, the lamp in the tent, or both change how everything around them is drawn.
	for place in places:
		await _show(_hidden_in(place), end)
	var hidden: Array[Node3D] = []
	for place in places:
		hidden.append_array(_hidden_in(place))
	await _show(hidden, end)
	store.set_inside(true)
	var home := guy.global_position
	var facing := guy.facing
	guy.place_at(store.inside_at)
	await _show([], end)
	guy.global_position = home
	guy.facing = facing
	guy.reset_physics_interpolation()
	store.set_inside(false)
	store.daylight.speed = speed
	guy.resting = false
	# From now on the game can be saved.
	remove_from_group(&"warm_up")
	fade.to_light(0.8)
	queue_free()


func _show(things: Array[Node3D], end: int) -> void:
	for thing in things:
		thing.show()
	# Until the phone has nothing new to prepare.
	var calm := 0
	var made := _made()
	while calm < 6 and Engine.get_process_frames() < end:
		await get_tree().process_frame
		calm = calm + 1 if _made() == made else 0
		made = _made()
	for thing in things:
		thing.hide()


func _hidden_in(place: Node3D) -> Array[Node3D]:
	var found: Array[Node3D] = []
	for node: Node3D in place.find_children("*", "Node3D", true, false):
		if not node.visible:
			found.append(node)
	return found


func _made() -> int:
	return int(Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_SURFACE) + Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_DRAW)
			+ Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_SPECIALIZATION) + Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_MESH))
