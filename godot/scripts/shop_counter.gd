extends Spot
## The counter of the shop. The lady behind it buys what he gathered.


func label(_guy: Player) -> String:
	return "Sell"


func icon() -> Icons.Kind:
	return Icons.Kind.CONE


func use(guy: Player) -> void:
	(get_tree().get_first_node_in_group(&"sell_menu") as SellMenu).open_shop(guy)
