class_name Stash
extends RefCounted
## What is in the backpack or in the bear-proof box.

signal changed

enum Kind { BAG, BOX }

var kind: Kind

## The bigger backpack and the bigger box hold twice as much.
var size := 1:
	set(value):
		size = value
		changed.emit()

var _counts: Dictionary[Item, int] = {}


func _init(what: Kind) -> void:
	kind = what


func count(item: Item) -> int:
	return _counts.get(item, 0)


func limit(item: Item) -> int:
	return (item.fits_in_bag if kind == Kind.BAG else item.fits_in_box) * size


func room(item: Item) -> int:
	return maxi(limit(item) - count(item), 0)


## Look at `room` first. This never throws anything away.
func add(item: Item, amount := 1) -> void:
	_counts[item] = count(item) + amount
	changed.emit()


## Returns how many it really took.
func take(item: Item, amount := 1) -> int:
	var taken := mini(amount, count(item))
	if taken > 0:
		_counts[item] = count(item) - taken
		changed.emit()
	return taken


func save_state() -> Dictionary:
	var state := {}
	for item in Items.ALL:
		state[item.key()] = count(item)
	return state


func load_state(state: Dictionary) -> void:
	for item in Items.ALL:
		_counts[item] = int(state.get(item.key(), 0))
	changed.emit()


## Moves as many as fit to the other one.
func move_to(other: Stash, item: Item) -> void:
	other.add(item, take(item, other.room(item)))
