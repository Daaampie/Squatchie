class_name Wallet
extends RefCounted
## His cones, which is the money of the forest, and everything he bought.

signal changed
## Something new is his. The backpack, the box and the tent listen to this.
signal got(upgrade: Upgrade)

## The name of the money. The picture is Icons.Kind.CONE.
const MONEY := "cones"

var cones := 0
var owned: Array[Upgrade] = []


func earn(amount: int) -> void:
	cones += amount
	changed.emit()


func can_buy(upgrade: Upgrade) -> bool:
	return not has(upgrade) and cones >= upgrade.price


## Returns false, and takes nothing, when he can't buy it.
func buy(upgrade: Upgrade) -> bool:
	if not can_buy(upgrade):
		return false
	cones -= upgrade.price
	# Food and drinks are gone right away.
	if not upgrade is Treat:
		owned.append(upgrade)
	changed.emit()
	got.emit(upgrade)
	return true


func has(upgrade: Upgrade) -> bool:
	return upgrade in owned


func save_state() -> Dictionary:
	return {"cones": cones, "owned": owned.map(func(upgrade: Upgrade) -> String: return upgrade.key())}


func load_state(state: Dictionary) -> void:
	cones = int(state.cones)
	for key: String in state.owned:
		var path := "res://data/upgrades/%s.tres" % key
		if ResourceLoader.exists(path):
			owned.append(load(path))
			got.emit(owned.back())
	changed.emit()
