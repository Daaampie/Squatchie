class_name Recipe
extends Resource
## A meal that he can cook on the campfire. The files are in res://data.

@export var title := ""
@export var needs: Item
@export var amount := 3
## How long it cooks, in seconds.
@export var cook_time := 6.0
## How long he stays well fed, in seconds. A whole day is 900.
@export var fed_for := 450.0
