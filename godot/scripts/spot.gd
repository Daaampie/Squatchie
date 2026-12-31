class_name Spot
extends Node3D
## Something he can do at this place. The action button shows the nearest one.
## Extend this for every new thing to do, and fill in the functions.

enum Icon { AXE, WOOD, FIRE, SUN }

## How close he has to be, in meters.
@export var reach := 1.7


func _enter_tree() -> void:
	add_to_group(&"spots")


## The word on the button. Empty means there is nothing to do here now.
func label(_guy: Player) -> String:
	return ""


func icon() -> Icon:
	return Icon.WOOD


## False shows a grey button, with a label that says what is missing.
func can_use(_guy: Player) -> bool:
	return true


func use(_guy: Player) -> void:
	pass
