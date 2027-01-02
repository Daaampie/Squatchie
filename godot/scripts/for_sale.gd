class_name ForSale
extends Spot
## A thing in the shop that he can buy on the spot. PriceTags draws the price.

@export var upgrade: Upgrade
## Where the price hangs, compared to this spot.
@export var tag := Vector3(0, 1.3, 0)


func _enter_tree() -> void:
	super()
	add_to_group(&"for_sale")


func label(guy: Player) -> String:
	if guy.wallet.has(upgrade):
		return ""
	var short := upgrade.price - guy.wallet.cones
	return "Buy" if short <= 0 else "%d more %s" % [short, "cone" if short == 1 else Wallet.MONEY]


func icon() -> Icons.Kind:
	return Icons.Kind.CONE


func can_use(guy: Player) -> bool:
	return guy.wallet.can_buy(upgrade)


func use(guy: Player) -> void:
	# He stays where he is, because the things in the shop are big.
	var away := Vector2(global_position.x - guy.global_position.x, global_position.z - guy.global_position.z).length()
	await guy.work(&"Tend", global_position, away)
	if guy.wallet.buy(upgrade):
		Input.vibrate_handheld(40)
