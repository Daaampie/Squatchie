extends StaticBody3D
## Makes the ground as uneven to walk on as it looks, with the slopes to the river.


func _ready() -> void:
	var shape := CollisionShape3D.new()
	shape.shape = ($Mesh as MeshInstance3D).mesh.create_trimesh_shape()
	add_child(shape)
