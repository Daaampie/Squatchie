# Squatchie: master plan

You are Squatchie, a Sasquatch with enormous feet and a bottomless appetite. Sneak into camp, steal snacks, stay blurry in photos, and carry the loot home to your cave.

**Tech:** Godot 4.8 stable, Blender, GitHub. **Target:** Android phones, on Google Play.

**Next task:** Daampie reviews this plan and answers the open questions below.

## How we work

- One chapter at a time. A chapter file in `docs/chapters/` is written only when Daampie says that chapter is starting.
- Claude asks before each new step and waits for a yes.
- Big things, such as the map, start with a sketch or picture.
- Each step gets its own branch. Nothing is merged until Daampie has tried it.
- Claude makes the scenes, scripts and models, and quickly tests the game. Daampie judges screenshots and tries the game.
- After each step: check it off here, note any decisions, and name the single next task.

## Checklist

### Phase 0: Setup

- [x] Starter `.gitignore` for Godot and Blender
- [x] First version of this plan
- [ ] Daampie approves the plan and the open questions are answered
- [ ] Empty Godot 4.8 project in `godot/`, set up for phones
- [ ] First test build opens on a real Android phone

### Phase 1: MVP

The order below is a proposal. It moves danger up from last place to fourth, because sneaking is only fun to test once something can catch you.

- [ ] **Chapter 1: Player movement.** Walk Squatchie around a plain test area with touch controls and the tilted camera.
- [ ] **Chapter 2: World and map.** Blurry Creek Campground, sketch first. Trees fade when they block the player.
- [ ] **Chapter 3: Stealing snacks.** Take snacks from tents and coolers, and carry them.
- [ ] **Chapter 4: Danger.** One camper with a flashlight and camera, hiding, and the Blur Meter. Three sharp photos end the night.
- [ ] **Chapter 5: Reward.** Bring loot home to the cave, where it counts as snacks to spend.
- [ ] **Chapter 6: Cave.** Rest, buy one upgrade, save the game, and start the next night.

**The MVP is done when** you can play a full loop on a phone: leave the cave, steal, get home or get caught, buy the upgrade, and go again.

### Phase 2: Polish

- [ ] Final colors, light, mist and long shadows
- [ ] Sound and music
- [ ] Title screen, pause, and a short how-to-play
- [ ] Runs smoothly on the test phone
- [ ] Fixes from playtesting

### Phase 3: Google Play

- [ ] Google Play developer account
- [ ] App icon, screenshots, store text and privacy policy
- [ ] Signed release build (`.aab`) that meets Google's current target Android version
- [ ] Closed test. New personal accounts need [at least 12 testers for 14 days in a row](https://support.google.com/googleplay/android-developer/answer/14151465?hl=en), so find testers early.
- [ ] Release

## Look and feel

- 2.5D: stylized low-poly 3D world, fixed tilted high-angle camera, free movement in all directions.
- Flat colors, chunky trees, long shadows.
- Base colors: dark wet greens, red-brown bark, pale grey mist.
- Accents: deep barn red, faded forest green, bright mustard yellow.
- Warm golden light glowing from inside tents and the cave.
- Firewatch is inspiration for color and mood only. We never copy it.

## Open questions

These are Claude's suggestions. **None of them is decided yet.**

| Question | Suggestion |
| --- | --- |
| Controls | Landscape. A joystick appears under the left thumb: a small push sneaks, a full push runs. One right-hand button changes between steal, hide and enter. |
| Blur Meter | Moving keeps you blurry. Standing in a flashlight beam makes the photo sharper. Bushes hide you completely, but running makes noise. |
| Forest name | Gifford Pinecone Forest, a wink at Washington's real Gifford Pinchot National Forest |
| Test phone | Which Android phone does Daampie have to try builds on? |
| Sunrise | It is in the core loop but not in the MVP list. Suggestion: leave the time limit for later. |
| Chapter order | Danger fourth, before reward and cave |

## Decisions

| Date | Decision |
| --- | --- |
| 2026-12-31 | Godot 4.8 stable, Blender and GitHub |
| 2026-12-31 | 2.5D low-poly look with a fixed, tilted high-angle camera |
| 2026-12-31 | The MVP has one campground, one camper and one cave upgrade |

## Later (not in the MVP)

- Notabear Ranger Station: rangers, trail cameras, guard dog, confiscated snacks
- Disguises
- Fame
- More skills and den upgrades
- Better snacks, more tourists and smarter hunters each night
- More campgrounds

## Folder layout

Folders are added when their first file is made.

```text
Squatchie/
├── .gitignore
├── README.md
├── docs/
│   ├── PLAN.md          this checklist
│   └── chapters/        one file per chapter, made when it starts
├── blender/             raw .blend files, outside Godot's import folder
└── godot/               Godot project root
    └── assets/models/   exported .glb files
```
