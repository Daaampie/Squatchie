extends Spot
## The campfire. It burns until the next morning. He can cook on it, and at night he
## can stay here until the morning.

const WOOD_NEEDED := 3
const BERRY := preload("res://assets/models/berry.glb")

enum Pot { NONE, COOKING, READY }

@export var recipe: Recipe

var lit := false
var pot := Pot.NONE

@onready var _light: Firelight = $Light
@onready var _burning: Array[Node3D] = [$FireLogs, $Flames, $Halo, $Embers, $Smoke, $Light]
@onready var _daylight: Daylight = get_tree().get_first_node_in_group(&"daylight")
@onready var _rack: WoodRack = get_tree().get_first_node_in_group(&"wood_rack")
@onready var _box: BearBox = get_tree().get_first_node_in_group(&"bear_box")


func _ready() -> void:
	for part in _burning:
		part.hide()
	$CookPot.hide()
	$Steam.hide()
	_daylight.dawn.connect(_put_out)
	add_to_group(&"saved")


func save_state() -> Dictionary:
	return {"lit": lit, "pot": pot}


func load_state(state: Dictionary) -> void:
	lit = state.lit
	# What was cooking is ready now.
	pot = Pot.NONE if int(state.pot) == Pot.NONE else Pot.READY
	for part in _burning:
		part.visible = lit
	$CookPot.visible = pot == Pot.READY
	$Steam.visible = pot == Pot.READY


# Smoke catches little light in the dark.
func _process(_delta: float) -> void:
	$Smoke.color = Color.WHITE.lerp(Color(0.3, 0.36, 0.46), Firelight.night)


func label(guy: Player) -> String:
	if pot == Pot.READY:
		return "Pack stew" if _for_him(guy) else "Eat"
	if pot == Pot.COOKING:
		return "Cooking"
	if not lit:
		return "Light fire" if can_use(guy) else "Needs %d wood" % WOOD_NEEDED
	if _is_hungry(guy) and _has_food(guy):
		return "Cook"
	if _daylight.is_night():
		return "Till morning"
	return "" if not _is_hungry(guy) else "Needs %d %s" % [recipe.amount, recipe.needs.title.to_lower()]


func icon() -> Icons.Kind:
	if pot == Pot.READY:
		return Icons.Kind.BOWL
	if pot == Pot.COOKING or lit and not _daylight.is_night():
		return Icons.Kind.POT
	return Icons.Kind.SUN if lit else Icons.Kind.FIRE


func can_use(guy: Player) -> bool:
	if pot != Pot.NONE:
		return pot == Pot.READY
	if lit:
		return _daylight.is_night() or _is_hungry(guy) and _has_food(guy)
	return guy.bag.count(Items.WOOD) + _rack.wood + _box.stash.count(Items.WOOD) >= WOOD_NEEDED


func use(guy: Player) -> void:
	if pot == Pot.READY and _for_him(guy):
		await guy.work(&"Tend", global_position)
		guy.has_stew = true
		_empty_pot()
	elif pot == Pot.READY:
		await _eat(guy)
	elif not lit:
		await guy.work(&"Tend", global_position)
		_use_wood(guy)
		_burn()
	elif _is_hungry(guy) and _has_food(guy):
		await _cook(guy)
	else:
		await _daylight.skip_to_morning(guy)


## When he knows that Squatchie likes stew, the first bowl of a pot is for him.
func _for_him(guy: Player) -> bool:
	return not guy.has_stew and (get_tree().get_first_node_in_group(&"glimpse") as Glimpse).wants_stew()


func _is_hungry(guy: Player) -> bool:
	return not guy.is_fed() or _for_him(guy)


func _has_food(guy: Player) -> bool:
	return guy.bag.count(recipe.needs) + _box.stash.count(recipe.needs) >= recipe.amount


# From his backpack first, then from the rack, then from the box.
func _use_wood(guy: Player) -> void:
	for i in WOOD_NEEDED:
		if guy.bag.take(Items.WOOD):
			continue
		if _rack.wood > 0:
			_rack.take()
		else:
			_box.stash.take(Items.WOOD)


func _cook(guy: Player) -> void:
	pot = Pot.COOKING
	$CookPot.scale = Vector3.ONE * 0.1
	$CookPot.show()
	create_tween().tween_property($CookPot, ^"scale", Vector3.ONE, 0.5).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	await guy.work(&"Tend", global_position)
	_box.stash.take(recipe.needs, recipe.amount - guy.bag.take(recipe.needs, recipe.amount))
	for i in recipe.amount:
		_drop_in(guy.global_position + Vector3.UP * 0.9)
		await get_tree().create_timer(0.14, false).timeout
	$Steam.show()
	$Steam.restart()
	await get_tree().create_timer(recipe.cook_time, false).timeout
	pot = Pot.READY
	Input.vibrate_handheld(40)


func _drop_in(from: Vector3) -> void:
	var berry: Node3D = BERRY.instantiate()
	add_child(berry)
	var start := to_local(from)
	var jump := create_tween()
	jump.tween_method(func(t: float) -> void:
		berry.position = start.lerp(Vector3(0, 0.95, 0), t) + Vector3.UP * sin(t * PI) * 0.7
	, 0.0, 1.0, 0.4)
	jump.tween_callback(berry.queue_free)


func _eat(guy: Player) -> void:
	await guy.work(&"Eat", global_position)
	guy.feed(recipe.fed_for)
	_empty_pot()


func _empty_pot() -> void:
	pot = Pot.NONE
	$Steam.hide()
	var away := create_tween()
	away.tween_property($CookPot, ^"scale", Vector3.ONE * 0.1, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_IN)
	away.tween_callback($CookPot.hide)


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
