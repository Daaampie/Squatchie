extends Spot
## Behind the fallen log at the ring of stones. Once he hides here, the same button
## takes the photo.

@onready var _glimpse: Glimpse = get_parent()
@onready var _view: CameraView = get_tree().get_first_node_in_group(&"camera_view")


func label(guy: Player) -> String:
	if guy.hiding:
		return "Photo" if _view.is_up else "Stand up"
	return "Hide" if _glimpse.can_wait() else ""


func icon() -> Icons.Kind:
	return Icons.Kind.CAMERA if _view.is_up else Icons.Kind.HIDE


func use(guy: Player) -> void:
	if not guy.hiding:
		_glimpse.hide_him(guy)
	elif _view.is_up:
		_glimpse.photograph()
	else:
		_glimpse.stand_up()
