# Chapter 6: The glimpse

**Status:** done. Daampie tried it on the Pixel 10a ("Works amazingly well").

**Goal:** wait in the right place, spot Squatchie, take the photo before he is gone, and sell it at the store.

**Branch:** `claude/project-thread-txj39k`

## Checklist

- [x] Pictures of Squatchie first. Four fur versions were not it; the low-poly one after Daampie's pictures is, with the small dark eyes
- [x] Squatchie himself, with his moves
- [x] The eye in the trail camera photo has his colors
- [x] Stew in the ring of stones, and hiding behind the log until it is night
- [x] The camera and the photos
- [x] Selling photos at Bass Squatch
- [x] Everything is saved, with an automatic check
- [x] Daampie tried it on the Pixel 10a: "Works amazingly well"

## How it goes

1. **When the notebook is full,** the first bowl from the cooking pot is for Squatchie: "Pack stew". He can also cook it when he isn't hungry.
2. **At the ring of stones** he puts the bowl down, at any time of the day.
3. **He hides behind the fallen log** just below the ring. If it isn't night yet, the evening goes by in a moment. While he hides, the clock stands still.
4. **First it is quiet.** Then there are eyes between the trees, and then Squatchie walks in from the top. He eats the stew, looks right at you, and leaves. He is there for about 20 seconds.
5. **The camera button** shows a frame, which moves with the joystick. The picture is blurry at first. It gets sharper while his face and chest are in the frame, and faster when he stands still.
6. **The photo button** takes it. He is startled and hurries off. Then the photo is shown.
7. **At the counter** of Bass Squatch the photos are under the berries and the wood. The best one sells first.

**Nothing can go wrong for good.** Standing up scares him away, and a photo can miss him. Then he comes another night. If he didn't taste the stew, it stays there.

| Photo | How sharp | Cones |
| --- | --- | --- |
| A blurry blob | Less than 40% | 10 |
| That could be him! | 40% | 25 |
| It's really him! | 85% | 50 |

## Change something

| What | Where |
| --- | --- |
| How long it is quiet, how long he looks, and where he walks | The top of `scripts/glimpse.gd` |
| Where the bowl, the hiding place and the eyes are | `scenes/glimpse.tscn` |
| The frame, and how fast the picture gets sharp | The top of `scripts/camera_view.gd` |
| The photos: prices, how blurry, and the words | `LEVELS` in `scripts/photo.gd` |
| How Squatchie looks and moves | `blender/make_squatchie.py` |
| How the guy hides, and his camera | `spy` and `camera` in `blender/make_character.py` |

The photos are real screenshots of the frame. They are kept on the phone next to the saved game, until they are sold.

The blur only covers the frame. The phone copies the screen for it while the camera is up, so check the speed at that moment.

## Check the glimpse

```sh
godot --headless --path godot --fixed-fps 60 --script res://tests/test_glimpse.gd
```

## The big round of bug testing

Before Daampie tried this chapter, the whole game was tested: every meter of the map, every upgrade, saving at odd moments, and minutes of random taps. Two new checks look for the bugs that came out of it:

```sh
godot --headless --path godot --fixed-fps 60 --script res://tests/test_odd_moments.gd
godot --headless --path godot --fixed-fps 60 --script res://tests/test_map.gd
```

| To keep it that way | How |
| --- | --- |
| A rock, tree or other small thing stands in a bad spot | Put it in `MOVED` in `tools/make_map.py`. Never remove one, because the saved game knows them by their number |
| The screen goes dark for something new | Use `to_dark` and `to_light` in `scripts/fade.gd`. The buttons wait until it is light |
| Something flies to his backpack | Call `expect` of the backpack first, so there is a place for it and it is saved |
| Something is drawn by a script | Only call `queue_redraw` when something changed |
