extends Spot
## The campfire. It burns until the next morning, and at night he can stay here
## until then.

const WOOD_NEEDED := 3

var lit := false

@onready var _light: Firelight = $Light
@onready var _burning: Array[Node3D] = [$FireLogs, $Flames, $Halo, $Embers, $Smoke, $Light]
@onready var _daylight: Daylight = get_tree().get_first_node_in_group(&"daylight")
@onready var _rack: WoodRack = get_tree().get_first_node_in_group(&"wood_rack")


func _ready() -> void:
	for part in _burning:
		part.hide()
	_daylight.dawn.connect(_put_out)


# Smoke catches little light in the dark.
func _process(_delta: float) -> void:
	$Smoke.color = Color.WHITE.lerp(Color(0.3, 0.36, 0.46), Firelight.night)


func label(guy: Player) -> String:
	if lit:
		return "Till morning" if _daylight.is_night() else ""
	return "Light fire" if can_use(guy) else "Needs %d wood" % WOOD_NEEDED


func icon() -> Icon:
	return Icon.SUN if lit else Icon.FIRE


func can_use(guy: Player) -> bool:
	return lit or guy.wood + _rack.wood >= WOOD_NEEDED


func use(guy: Player) -> void:
	if lit:
		await _daylight.skip_to_morning(guy)
		return
	await guy.work(&"Tend", global_position)
	for i in WOOD_NEEDED:
		if guy.wood > 0:
			guy.wood -= 1
		else:
			_rack.take()
	_burn()


func _burn() -> void:
	lit = true
	for part in _burning:
		part.show()
	$Embers.restart()
	$Smoke.restart()
	var grow := create_tween().set_parallel()
	for part: Node3D in [$Flames, $Halo]:
		part.scale = Vector3.ONE * 0.05
		grow.tween_property(part, ^"scale", Vector3.ONE, 1.6).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_light.strength = 0.0
	grow.tween_property(_light, ^"strength", 1.0, 1.4)


func _put_out() -> void:
	if not lit:
		return
	lit = false
	$Embers.hide()
	var die := create_tween().set_parallel()
	for part: Node3D in [$Flames, $Halo]:
		die.tween_property(part, ^"scale", Vector3.ONE * 0.05, 2.0)
	die.tween_property(_light, ^"strength", 0.0, 2.0)
	await die.finished
	# Unless he was very quick to light it again.
	if not lit:
		for part in _burning:
			part.hide()
