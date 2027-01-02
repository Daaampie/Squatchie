class_name TreatForSale
extends ForSale
## Coffee or pie at the counter. He has it right there.

var treat: Treat:
	get:
		return upgrade


func label(guy: Player) -> String:
	return super(guy) if guy.has_room_for(treat.lasts) else "Full"


func can_use(guy: Player) -> bool:
	return super(guy) and guy.has_room_for(treat.lasts)


func use(guy: Player) -> void:
	if not guy.wallet.buy(treat):
		return
	Input.vibrate_handheld(40)
	guy.feed(guy.fed_left + treat.lasts)
	# He stays where he is, and turns to us.
	await guy.work(&"Drink" if treat.drink else &"Eat", guy.global_position + Vector3(0.3, 0, 1), Vector2(0.3, 1).length())
