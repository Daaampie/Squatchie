class_name ClueSpot
extends Spot
## A clue in the forest. He looks at it once, and then it is in his notebook. What
## he looked at stays where it is.

@export var clue: Clue
## How far he stays from it, in meters.
@export var away := 1.1


func label(_guy: Player) -> String:
	return "" if _notebook().has(clue) else "Look"


func icon() -> Icons.Kind:
	return Icons.Kind.LOOK


func use(guy: Player) -> void:
	await guy.work(&"Tend", global_position, away)
	Input.vibrate_handheld(25)
	_notebook().find(clue)


func _notebook() -> Notebook:
	return get_tree().get_first_node_in_group(&"notebook")
