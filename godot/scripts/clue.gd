class_name Clue
extends Resource
## Something Squatchie left behind, and what he makes of it. The files are in
## res://data/clues. A new one also goes in the list in clues.gd, and its two
## pictures in blender/paint_clues.py.

## On the left page, in pencil, until he finds it.
@export var hint := ""
## On the left page, next to the picture. Three short lines fit.
@export var notes: PackedStringArray
## On the right page: what it tells him.
@export var question := ""
@export var answer := ""


## Its name in the saved game, such as "prints". It comes from the name of the file.
func key() -> String:
	return resource_path.get_file().get_basename()
