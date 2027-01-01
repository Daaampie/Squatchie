class_name BearBox
extends Spot
## The bear-proof box. He keeps his wood, food and later finds in it.

var stash := Stash.new(Stash.Kind.BOX)


func _ready() -> void:
	add_to_group(&"bear_box")


func label(_guy: Player) -> String:
	return "Open box"


func icon() -> Icons.Kind:
	return Icons.Kind.BOX


func use(guy: Player) -> void:
	(get_tree().get_first_node_in_group(&"box_menu") as BoxMenu).open_box(guy.bag, stash)
