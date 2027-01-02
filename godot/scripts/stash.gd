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
# What still flies through the air to this stash. It already has a place in it.
var _coming: Dictionary[Item, int] = {}


func _init(what: Kind) -> void:
	kind = what


func count(item: Item) -> int:
	return _counts.get(item, 0)


func limit(item: Item) -> int:
	return (item.fits_in_bag if kind == Kind.BAG else item.fits_in_box) * size


func room(item: Item) -> int:
	return maxi(limit(item) - count(item) - _coming.get(item, 0), 0)


## Look at `room` first. This never throws anything away.
func add(item: Item, amount := 1) -> void:
	_counts[item] = count(item) + amount
	changed.emit()


## Keeps a place for things that are on their way. `arrive` puts them in one by one.
func expect(item: Item, amount: int) -> void:
	_coming[item] = _coming.get(item, 0) + amount


func arrive(item: Item) -> void:
	_coming[item] = maxi(_coming.get(item, 0) - 1, 0)
	add(item)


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
		# When the game closes now, nothing gets lost on the way.
		state[item.key()] = count(item) + _coming.get(item, 0)
	return state


func load_state(state: Dictionary) -> void:
	for item in Items.ALL:
		_counts[item] = int(state.get(item.key(), 0))
	changed.emit()


## Moves as many as fit to the other one.
func move_to(other: Stash, item: Item) -> void:
	other.add(item, take(item, other.room(item)))
