class_name FrameLimit
extends Node
## How many pictures per second the game draws: 60, or as many as the screen can
## show. Since version 15, Android keeps every game at 60 until the game asks for
## more, so without a limit it asks for a faster screen.

const CALM := 60
## Godot waits by itself to stay under its limit, and the screen waits too. With both at
## 60, every frame seemed a little too slow, and the Pixel stayed at 40. At 62 Godot hardly
## ever has to wait, and the screen still makes it 60, because it can't show 62.
const LIMIT := 62
## Fast enough for the Pixel 10a. Other phones pick the speed that comes closest.
const FAST := 120
## It takes the screen a moment to change, and it may refuse: then we stop asking.
const PAUSE := 0.25
const TRIES := 12

## Android's own number for the part of the screen that belongs to the app.
const CONTENT := 0x01020002

var no_limit := false:
	set(value):
		no_limit = value
		_start()

var _tries := 0
var _wait := 0.0


func _ready() -> void:
	_start()


# After the phone slept or showed another app, Android has forgotten what we asked.
func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_RESUMED:
		_start()


func _process(delta: float) -> void:
	_wait -= delta
	if _wait > 0.0:
		return
	_wait = PAUSE
	_tries -= 1
	Engine.max_fps = 0 if no_limit else LIMIT
	if no_limit and DisplayServer.screen_get_refresh_rate() > CALM + 1:
		# Godot measures the screen only when it sets up its pictures, so let it do
		# that again. Before this it still thinks that 60 is the fastest.
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED)
		_tries = 0
	else:
		_ask(FAST if no_limit else CALM)
	set_process(_tries > 0)


func _start() -> void:
	Engine.max_fps = 0 if no_limit else LIMIT
	_wait = PAUSE
	_tries = TRIES
	set_process(OS.has_feature("android"))


func _ask(speed: int) -> void:
	if not Engine.has_singleton("AndroidRuntime"):
		return
	var app: JavaObject = Engine.get_singleton("AndroidRuntime").getActivity()
	var picture := _find_picture(app.findViewById(CONTENT)) if app else null
	if picture:
		var surface: JavaObject = picture.getHolder().getSurface()
		# Phones with Android 10 and older don't know this question.
		if surface and surface.has_java_method(&"setFrameRate") and surface.isValid():
			surface.setFrameRate(float(speed), 0)


# The view that Godot draws on lies somewhere inside the app.
func _find_picture(view: JavaObject) -> JavaObject:
	if not view:
		return null
	if view.has_java_method(&"getHolder"):
		return view
	if view.has_java_method(&"getChildCount"):
		for i: int in view.getChildCount():
			var found := _find_picture(view.getChildAt(i))
			if found:
				return found
	return null
