class_name Upgrade
extends Resource
## Something for his camp that he can buy in the store, once. The files are in
## res://data/upgrades. A ForSale spot in the shop sells it.
## Treat is for what he buys again and again.

@export var title := ""
## What it does, in a few words.
@export var about := ""
## What it costs, in cones.
@export var price := 30
## The news after he bought it.
@export var arrives := "It's waiting at your camp!"


## Its name in the saved game, such as "backpack". It comes from the name of the file.
func key() -> String:
	return resource_path.get_file().get_basename()
