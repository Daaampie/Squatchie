extends Spot
## The middle of the ring of stones, where he puts down the stew.

@onready var _glimpse: Glimpse = get_parent()


func label(guy: Player) -> String:
	if not _glimpse.wants_stew():
		return ""
	return "Put down" if guy.has_stew else "Needs stew"


func icon() -> Icons.Kind:
	return Icons.Kind.BOWL


func can_use(guy: Player) -> bool:
	return guy.has_stew


func use(guy: Player) -> void:
	await guy.work(&"Tend", global_position)
	_glimpse.put_down(guy)
