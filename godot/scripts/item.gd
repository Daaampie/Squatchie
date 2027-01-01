class_name Item
extends Resource
## Something he can carry, such as firewood. The files are in res://data. A new
## item also goes in the list in items.gd.

@export var title := ""
@export var icon: Icons.Kind
## How many fit in the backpack and in the bear-proof box.
@export var fits_in_bag := 6
@export var fits_in_box := 12
## What the store pays for one, in cones, and what the lady says then.
@export var worth := 1
@export var thanks := "Thank you!"


## Its name in the saved game, such as "wood". It comes from the name of the file.
func key() -> String:
	return resource_path.get_file().get_basename()
