extends Spot
## His tent. It starts in its bag, and he puts it up in three steps. Then he can
## sleep in it until the next morning.

enum Step { PACKED, FLAT, HALF, UP }

const CANVAS := preload("res://assets/materials/painted_nature.tres")
const DARK := preload("res://assets/materials/tent_inside.tres")
## He stays this far from the middle, in meters, so that it fits in front of him.
const AWAY := 2.9
## The deck from the store, and how high the tent stands on it, in meters.
const DECK := preload("res://data/upgrades/deck.tres")
const DECK_HIGH := 0.22

var step := Step.PACKED

@onready var _tent: Node3D = $Model
@onready var _cloth: Node3D = $Cloth
@onready var _bag: Node3D = $Bag
@onready var _things: Node3D = $Things
@onready var _light: Firelight = $Light
@onready var _wall: CollisionShape3D = $Body/Wall


func _ready() -> void:
	add_to_group(&"saved")
	_tent.hide()
	_cloth.hide()
	_things.hide()
	_light.hide()
	_light.strength = 0.0
	_wall.disabled = true
	$Deck.hide()
	var guy: Player = get_tree().get_first_node_in_group(&"player")
	guy.wallet.got.connect(_on_got)
	# The canvas glows at night, but only when there is a lamp inside.
	_paint(CANVAS, DARK)


func save_state() -> int:
	return step


func load_state(state: float) -> void:
	step = int(state) as Step
	_bag.visible = step == Step.PACKED
	_cloth.visible = step == Step.FLAT
	_tent.visible = step >= Step.HALF
	if step == Step.HALF:
		_tent.scale = Vector3(1.0, 0.5, 1.0)
	if step == Step.UP:
		_things.show()
		_paint(null, null)
		_light.show()
		_light.strength = 1.0
		await _nobody_inside(get_tree().get_first_node_in_group(&"player"))
		_wall.disabled = false


func label(guy: Player) -> String:
	if step != Step.UP:
		return "Put up tent"
	# The door is at the front.
	return "Sleep" if to_local(guy.global_position).z > 1.0 else ""


func icon() -> Icons.Kind:
	return Icons.Kind.TENT if step != Step.UP else Icons.Kind.MOON


func use(guy: Player) -> void:
	if step == Step.UP:
		_sleep(guy)
		return
	if step == Step.PACKED:
		await guy.work(&"Tend", _bag.global_position, 1.0)
	else:
		await guy.work(&"Tend", global_position, AWAY)
	Input.vibrate_handheld(25)
	match step:
		Step.PACKED:
			step = Step.FLAT
			_bag.hide()
			_cloth.show()
			_cloth.scale = Vector3(0.25, 1.0, 0.25)
			_grow(_cloth, Vector3.ONE, 0.5)
		Step.FLAT:
			step = Step.HALF
			_cloth.hide()
			_tent.show()
			_tent.scale = Vector3(1.0, 0.06, 1.0)
			_grow(_tent, Vector3(1.0, 0.5, 1.0), 0.6)
		Step.HALF:
			step = Step.UP
			await _grow(_tent, Vector3.ONE, 0.6).finished
			_things.show()
			_things.scale = Vector3.ONE * 0.5
			_grow(_things, Vector3.ONE, 0.3)
			_paint(null, null)
			_light.show()
			create_tween().tween_property(_light, ^"strength", 1.0, 0.8)
			await _nobody_inside(guy)
			_wall.disabled = false


# He crawls in while it gets dark, and stands at the door in the morning.
func _sleep(guy: Player) -> void:
	guy.work(&"Tend", to_global(Vector3(0, 0, 1.0)))
	create_tween().tween_property(_light, ^"strength", 0.15, 0.9)
	var daylight: Daylight = get_tree().get_first_node_in_group(&"daylight")
	daylight.woke.connect(func() -> void:
		guy.place_at($Morning)
		_light.strength = 1.0
	, CONNECT_ONE_SHOT)
	await daylight.skip_to_morning(guy)


func _on_got(upgrade: Upgrade) -> void:
	if upgrade != DECK:
		return
	position.y += DECK_HIGH
	$Deck.show()
	for shape: CollisionShape3D in $DeckBody.get_children():
		shape.set_deferred(&"disabled", false)


func _grow(what: Node3D, to: Vector3, seconds: float) -> Tween:
	var grow := create_tween()
	grow.tween_property(what, ^"scale", to, seconds).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	return grow


func _paint(canvas: Material, inside: Material) -> void:
	var mesh: MeshInstance3D = _tent.find_children("*", "MeshInstance3D", true, false)[0]
	for i in mesh.mesh.get_surface_count():
		var glows := mesh.mesh.surface_get_material(i).resource_path.ends_with("glow.tres")
		mesh.set_surface_override_material(i, inside if glows else canvas)


# So he never gets stuck in the canvas.
func _nobody_inside(guy: Player) -> void:
	var half: Vector3 = (_wall.shape as BoxShape3D).size / 2.0 + Vector3.ONE * 0.4
	while true:
		var at := _wall.to_local(guy.global_position)
		if absf(at.x) > half.x or absf(at.z) > half.z:
			return
		await get_tree().physics_frame
