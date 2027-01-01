extends Spot
## A door. The screen goes dark for a moment, and he is on the other side.

@export var word := "Go in"
## True for the door on the street, false for the one inside.
@export var leads_in := true


func label(_guy: Player) -> String:
	return word


func icon() -> Icons.Kind:
	return Icons.Kind.DOOR


func use(guy: Player) -> void:
	var visit := get_tree().get_first_node_in_group(&"store_visit") as StoreVisit
	if leads_in:
		visit.go_in(guy)
	else:
		visit.go_out(guy)
