# Chapter 1: Player movement

**Status:** done. Daampie tried it on the Pixel 10a on 2026-12-31.

**Goal:** the vacation guy walks around a plain test area, and it feels good on a phone.

**Branch:** `claude/project-thread-ihdxya`

## Checklist

- [x] Plain test area with rocks and stumps to walk around, and logs around the edge
- [x] Fixed, tilted camera that follows the player and never turns
- [x] Placeholder character with a simple walk and run
- [x] Joystick that appears where the left thumb lands
- [x] Small push walks slowly, full push runs
- [x] Automatic check of the controls
- [x] Daampie tries it on the Pixel 10a
- [x] Daampie approves the speeds, camera and joystick, with no changes needed

## How it works

- The joystick reacts only on the left half of the screen, so the right side stays free for the two buttons.
- When the thumb slides past the edge of the joystick, the joystick comes along. Turning around then always takes the same small movement.
- He walks at one steady speed up to about half a push. From there he speeds up smoothly until he runs.
- He stops when you let go or leave the app.
- On a computer, the mouse works as the thumb.

## Approved numbers

Daampie likes how these feel, so ask before changing them. Click the node in Godot to change them.

| What | Now | Where |
| --- | --- | --- |
| Walking speed | 1.8 meters per second | `scenes/player.tscn`, Player |
| Running speed | 5 meters per second | `scenes/player.tscn`, Player |
| Walks until / runs from | 55% / 90% of a full push | `scenes/player.tscn`, Player |
| Turning speed | 12 | `scenes/player.tscn`, Player |
| Joystick size | 110 (about 10 mm on the Pixel 10a) | `scenes/main.tscn`, UI/Joystick |
| Camera height and distance | 8.4 meters up, 7.6 meters back, tilted 45 degrees | `scenes/main.tscn`, Camera |
| How tightly the camera follows | 7 | `scenes/main.tscn`, Camera |

## Not in this chapter

- The action and camera buttons, because they have nothing to do yet
- The real character model, the map and the final look

## Check the controls

```sh
godot --headless --path godot --fixed-fps 60 --script res://tests/test_walking.gd
```
