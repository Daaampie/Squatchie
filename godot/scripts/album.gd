class_name Album
extends Node
## The photos of Squatchie that he hasn't sold yet.

const HELLO := "Is that... is that HIM? Let me see that photo!"

var photos: Array[Photo] = []
## How many he ever took.
var taken := 0


func _enter_tree() -> void:
	add_to_group(&"album")
	add_to_group(&"saved")


## Keeps a new photo. `shot` may be null, when nothing is drawn.
func add(sharp: float, shot: Image) -> Photo:
	var photo := Photo.new()
	taken += 1
	photo.number = taken
	photo.quality = Photo.level_for(sharp)
	if shot and not shot.is_empty():
		photo.develop(shot)
	photos.append(photo)
	(get_tree().get_first_node_in_group(&"save_game") as SaveGame).save_soon()
	return photo


func best() -> Photo:
	var found := photos[0]
	for photo in photos:
		if photo.quality > found.quality:
			found = photo
	return found


func remove(photo: Photo) -> void:
	photos.erase(photo)
	if SaveGame.file and FileAccess.file_exists(photo.file()):
		DirAccess.remove_absolute(photo.file())


## Throws everything away, for a new game.
func clear() -> void:
	while photos:
		remove(photos[0])


func save_state() -> Dictionary:
	return {"taken": taken, "photos": photos.map(func(photo: Photo) -> Array: return [photo.number, photo.quality])}


func load_state(state: Dictionary) -> void:
	taken = int(state.taken)
	photos.clear()
	for kept: Array in state.photos:
		var photo := Photo.new()
		photo.number = int(kept[0])
		photo.quality = clampi(int(kept[1]), 0, Photo.LEVELS.size() - 1)
		photo.read()
		photos.append(photo)
