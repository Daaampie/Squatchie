class_name BearBox
extends Spot
## The bear-proof box. He keeps his wood, food and later finds in it.

## The bigger one from the store.
const BIG := preload("res://data/upgrades/box.tres")

var stash := Stash.new(Stash.Kind.BOX)


func _ready() -> void:
	add_to_group(&"bear_box")
	add_to_group(&"saved")
	$"../BigModel".hide()
	var guy: Player = get_tree().get_first_node_in_group(&"player")
	guy.wallet.got.connect(_on_got)


func _on_got(upgrade: Upgrade) -> void:
	if upgrade != BIG:
		return
	stash.size = 2
	$"../Model".hide()
	$"../BigModel".show()
	$"../Collision".set_deferred(&"disabled", true)
	$"../BigCollision".set_deferred(&"disabled", false)


func save_state() -> Dictionary:
	return stash.save_state()


func load_state(state: Dictionary) -> void:
	stash.load_state(state)


func label(_guy: Player) -> String:
	return "Open box"


func icon() -> Icons.Kind:
	return Icons.Kind.BOX


func use(guy: Player) -> void:
	(get_tree().get_first_node_in_group(&"box_menu") as BoxMenu).open_box(guy.bag, stash)
