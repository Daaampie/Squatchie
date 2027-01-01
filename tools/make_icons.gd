extends SceneTree
# Draws all the icons of godot/scripts/icons.gd into one picture. See there for how to run it.


class Sheet extends Node2D:
	func _draw() -> void:
		draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE * Icons.SHARP)
		for icon: Icons.Kind in Icons.Kind.values():
			Icons.paint(self, icon, Icons.corner(icon) + Vector2.ONE * Icons.ROOM / 2.0)


func _initialize() -> void:
	var page := SubViewport.new()
	page.size = Vector2i(Vector2(Icons.IN_ROW, ceilf(Icons.Kind.size() / float(Icons.IN_ROW))) * Icons.ROOM * Icons.SHARP)
	page.transparent_bg = true
	page.disable_3d = true
	page.msaa_2d = Viewport.MSAA_8X
	page.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	page.add_child(Sheet.new())
	root.add_child(page)
	for i in 4:
		await process_frame
	await RenderingServer.frame_post_draw
	var picture := page.get_texture().get_image()
	picture.convert(Image.FORMAT_RGBA8)
	# The colors at the soft edges were mixed with the empty background. Undo that.
	for y in picture.get_height():
		for x in picture.get_width():
			var c := picture.get_pixel(x, y)
			if c.a > 0.0 and c.a < 1.0:
				picture.set_pixel(x, y, Color(minf(c.r / c.a, 1.0), minf(c.g / c.a, 1.0), minf(c.b / c.a, 1.0), c.a))
	picture.save_png(Icons.SHEET.resource_path)
	print("Icons: ", picture.get_size())
	quit()
