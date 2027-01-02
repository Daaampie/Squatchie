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
	for visit: StoreVisit in get_tree().get_nodes_in_group(&"store_visit"):
		# The building where he comes out again is the one with this door.
		if leads_in and get_parent().is_ancestor_of(visit.outside_at):
			visit.go_in(guy)
		elif not leads_in and visit.is_ancestor_of(self):
			visit.go_out(guy)
