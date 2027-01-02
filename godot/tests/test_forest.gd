extends SceneTree
## Walks and jumps through the forest, and checks that the trees in front of him can
## fade, and that only the ones below the edge of the screen are left out.
## godot --headless --path godot --fixed-fps 60 --script res://tests/test_forest.gd

const FOREST := preload("res://scripts/forest.gd")

var _failed := 0


func _initialize() -> void:
	_run()


func _run() -> void:
	SaveGame.file = ""
	var main: Node3D = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await _wait(5)
	var guy: Player = main.get_node("Player")
	var forest: Node3D = main.get_node("RiverBend/Forest")
	_check("there are trees", forest._trees.size() > 1000)
	_check("they are right at the start", _wrong(forest, guy) == 0)
	for at: Vector3 in [Vector3(63, 0, 55), Vector3(41, 0, -4), Vector3(44, 0, 40), Vector3(120, 0, -20), Vector3(14, 0, 58)]:
		guy.global_position = at
		guy.reset_physics_interpolation()
		await _wait(3)
		_check("they are right after a jump to %s" % at, _wrong(forest, guy) == 0)
	var most := 0
	for i in 200:
		guy.global_position.z -= 0.13
		await _wait(1)
		most = maxi(most, _wrong(forest, guy))
	for i in 200:
		guy.global_position.z += 0.13
		await _wait(1)
		most = maxi(most, _wrong(forest, guy))
	_check("they stay right while he walks", most == 0)
	print("Failed checks: %d" % _failed)
	quit(1 if _failed else 0)


# How many trees look different than they should. See leaves.gdshaderinc.
func _wrong(forest: Node3D, guy: Player) -> int:
	var wrong := 0
	var z := guy.get_global_transform_interpolated().origin.z
	for tree: MeshInstance3D in forest._trees:
		var away := tree.global_position.z - z
		var fades := tree.material_override != null and (tree.material_override as ShaderMaterial).shader == FOREST.FADING
		var gone := tree.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		if (away > 0.0 and not fades) or (away < 4.8 and gone) or (away > 5.6 and not gone) or (away < -0.8 and fades):
			wrong += 1
	return wrong


func _wait(frames: int) -> void:
	for i in frames:
		await physics_frame
		await process_frame


func _check(what: String, passed: bool) -> void:
	print(("ok    " if passed else "FAIL  ") + what)
	if not passed:
		_failed += 1
