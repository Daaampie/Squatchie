# Squatchie: master plan

You are Squatchie, a Sasquatch with enormous feet and a bottomless appetite. Sneak into camp, steal snacks, slip away before the cameras can focus on you, and carry the loot home to your cave in Gifford Pinecone Forest.

**Tech:** Godot 4.8 stable, Blender, GitHub. **Target:** Android phones, on Google Play.

**Next task:** Daampie reviews this plan and answers the open questions below.

## How the game works

**Core loop (MVP):**

1. Sneak from the cave into Blurry Creek Campground.
2. Steal snacks while avoiding the camper's flashlight and camera.
3. Carry the loot home to earn snacks.
4. Rest in the cave, buy the upgrade, and go again.

**Blur Meter (camera focus):**

- When the camper's flashlight finds you, a camera frame appears around Squatchie and slowly comes into focus.
- Running, breaking the line of sight or diving into a bush makes it blurry again.
- Running also makes noise, which can attract the camper.
- When the frame is fully sharp, the camera flashes and one sharp photo is taken.
- Three sharp photos end the night.

## What matters most

World, looks and controls. When we have to choose where to spend time, these come first.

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
- [ ] First test build opens on the Pixel 10a

### Phase 1: MVP

Danger comes fourth, because sneaking is only fun to test once something can catch you.

- [ ] **Chapter 1: Player movement.** Walk Squatchie around a plain test area with touch controls and the tilted camera.
- [ ] **Chapter 2: World and map.** Blurry Creek Campground, sketch first. Then one small, finished-looking corner of the campground to judge the look, before building the rest. Trees fade when they block the player.
- [ ] **Chapter 3: Stealing snacks.** Take snacks from tents and coolers, and carry them.
- [ ] **Chapter 4: Danger.** One camper with a flashlight and camera, hiding in bushes, and the Blur Meter (camera focus). Three sharp photos end the night.
- [ ] **Chapter 5: Reward.** Bring loot home to the cave, where it counts as snacks to spend.
- [ ] **Chapter 6: Cave.** Rest, buy one upgrade, save the game, and start the next night.

**The MVP is done when** you can play a full loop on a phone: leave the cave, steal, get home or get caught, buy the upgrade, and go again.

### Phase 2: Polish

- [ ] Final colors, light, mist and long shadows
- [ ] Sound and music
- [ ] Title screen, pause, and a short how-to-play
- [ ] Runs smoothly on the Pixel 10a
- [ ] Fixes from playtesting

### Phase 3: Google Play

- [ ] Google Play developer account
- [ ] Check that the name Squatchie is free to use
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

## Controls

- The phone is held sideways (landscape).
- **Joystick:** appears where the left thumb lands. A small push sneaks, a full push runs.
- **Grab/Enter:** a big button on the right.
- **Hide:** a smaller button on the right that lights up near a bush.

### What other games do

- [Among Us](https://www.ludo.guide/guide/among-us/introduction-to-among-us/1-4-understanding-the-ui-controls): joystick on the left, Use button on the right, and extra buttons that appear only when they can be used.
- [Brawl Stars](https://www.memuplay.com/blog/best-brawl-stars-control-and-sensitivity-settings.html): the right thumb handles every action button, with the main one where the thumb rests.
- [Call of Duty: Mobile](https://blog.activision.com/call-of-duty/2019-10/Getting-a-Grip-on-the-Call-of-Duty-Mobile-Controls): joystick on the left, and pushing it forward sprints.
- [Apple's game design guide](https://developer.apple.com/design/human-interface-guidelines/game-controls.md): show the joystick wherever the thumb lands, and combine walking and sprinting in one control.

## Open questions

These are Claude's suggestions. **None of them is decided yet.**

| Question | Suggestion |
| --- | --- |
| Standing out | [Sneaky Sasquatch](https://en.wikipedia.org/wiki/Sneaky_Sasquatch) (Apple Arcade, not on Android) is also about a Sasquatch who steals food from campers, hides from rangers and wears disguises. Suggestion: make staying blurry in photos the heart of the game, and keep our name, art and story clearly different. |

## Decisions

| Date | Decision |
| --- | --- |
| 2026-12-31 | Godot 4.8 stable, Blender and GitHub |
| 2026-12-31 | 2.5D low-poly look with a fixed, tilted high-angle camera |
| 2026-12-31 | Controls: joystick, Grab/Enter button and Hide button (see "Controls") |
| 2026-12-31 | Chapter order: danger comes fourth, before reward and cave. Daampie left the order to Claude. |
| 2026-12-31 | No sunrise time limit in the first version |
| 2026-12-31 | World, looks and controls matter most |
| 2026-12-31 | The MVP has one campground, one camper and one cave upgrade |
| 2026-12-31 | The forest is called Gifford Pinecone Forest |
| 2026-12-31 | Test phone: Google Pixel 10a |
| 2026-12-31 | The Blur Meter works as camera focus (see "How the game works") |

## Later (not in the MVP)

- Sunrise time limit: get home before the sun comes up
- Strike a pose: wiggle the joystick at the flash to ruin a photo, as a possible upgrade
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
