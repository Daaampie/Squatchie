extends MeshInstance3D
## The sheet of mist is only as big as what the camera sees, and moves along with it.

## The middle of the view lies this far in front of the camera.
const AHEAD := 12.0
## The corners of the sheet, in meters. It moves in these steps, so the mist itself
## stays where it is.
const STEP := 2.0


func _process(_delta: float) -> void:
	var eye := get_viewport().get_camera_3d().global_position
	global_position = Vector3(snappedf(eye.x, STEP), global_position.y, snappedf(eye.z - AHEAD, STEP))
