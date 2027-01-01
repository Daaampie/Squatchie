class_name Door
extends Area3D
## A door he walks through by himself. The screen goes dark for a moment, and he is
## on the other side.

## True for the door on the street, false for the one inside.
@export var leads_in := true


func _ready() -> void:
	body_entered.connect(_on_body_entered)


func _on_body_entered(body: Node3D) -> void:
	var guy := body as Player
	if guy == null or guy.resting:
		return
	var visit := get_tree().get_first_node_in_group(&"store_visit") as StoreVisit
	if leads_in:
		visit.go_in(guy)
	else:
		visit.go_out(guy)
