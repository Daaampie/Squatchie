# Squatchie: master plan

You are on vacation in Gifford Pinecone Forest, and you are sure Bigfoot is out there. You arrive in a crappy car, set up your tent, and live the camp life while you search. Squatchie is shy, cheeky and always one step ahead of you.

**Tech:** Godot 4.8 stable, Blender, GitHub. **Target:** Android phones, on Google Play.

**Next task:** Daampie reviews this plan and answers the open questions below.

Anything marked *(proposed)* is Claude's idea and is not decided yet.

## How the game works

**A day in the game:**

1. **Morning:** find new clues around camp, such as footprints, fur or your missing sandwich.
2. **Day:** gather wood and food, and follow the clues into the forest.
3. **Evening:** light the campfire and put out a snack as bait.
4. **Night:** hear a rustle, grab your camera, and try to get Squatchie in focus before he runs.
5. **Next day:** your photo is pinned up at camp. The first ones are hilariously blurry, but each one gets you closer to a sharp photo.

**Places:**

- **Campground:** your home base, with the parked car (it does not drive), the tent and the campfire.
- **Store:** a small roadside shop. *(Proposed: the owner buys your blurry photos for the tourist wall, and you spend the money on food, bait and a better camera.)*
- **Cave:** where Squatchie maybe lives. You have to find that out yourself. *(Proposed: each clue narrows down where the cave is.)*

**Taking a photo** *(proposed)*:

- Raising the camera shows a frame over the normal game view. It starts blurry.
- Keep Squatchie inside the frame and it slowly comes into focus.
- Getting closer makes the photo better, but running makes noise and scares him off.
- You choose when to snap. Wait for a sharper photo, and he may be gone.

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
- [x] Plan rewritten for the new concept
- [ ] Daampie approves the plan and the open questions are answered
- [ ] Empty Godot 4.8 project in `godot/`, set up for phones
- [ ] First test build opens on the Pixel 10a

### Phase 1: MVP *(proposed)*

The first version stays small: one campground, one tree to chop, one kind of food, one clue trail to the cave, one photo chance each night, and a simple store with one upgrade.

The night photo comes third, because it is the heart of the game and we should find out early if it is fun.

- [ ] **Chapter 1: Player movement.** Walk around a plain test area with touch controls and the tilted camera.
- [ ] **Chapter 2: World and map.** Map sketch first, with the campground, store, cave and forest between them. Then one small, finished-looking corner of the campground to judge the look, before building the rest. Trees fade when they block the player.
- [ ] **Chapter 3: Night photo.** Squatchie shows up, you raise the camera, and you try to get him in focus before he runs.
- [ ] **Chapter 4: Camp life.** Set up the tent, chop a tree for wood, find food, light the campfire, put out bait, and sleep until the next day.
- [ ] **Chapter 5: Clues.** Footprints, fur and missing snacks that lead into the forest.
- [ ] **Chapter 6: Store.** Earn a little money and buy one upgrade: a better camera.
- [ ] **Chapter 7: Cave.** Follow the trail to the cave, reach the ending, and save the game.

**The MVP is done when** you can play on a phone from arriving at camp to finding the cave, over a few in-game days.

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
- Warm golden light glowing from the tent, the campfire and the store.
- Firewatch is inspiration for color and mood only. We never copy it.

## Controls

**Decided:** the phone is held sideways (landscape), and a joystick appears where the left thumb lands. A small push walks quietly, a full push runs.

**Proposed for the new game:**

- **Action:** a big button on the right that changes with what is near you: chop, pick up, light fire, talk or enter.
- **Camera:** a smaller button on the right. Tap it to raise or lower the camera. While it is up, the joystick moves the frame and the big button takes the photo.

### What other games do

- [Among Us](https://www.ludo.guide/guide/among-us/introduction-to-among-us/1-4-understanding-the-ui-controls): joystick on the left, Use button on the right, and extra buttons that appear only when they can be used.
- [Brawl Stars](https://www.memuplay.com/blog/best-brawl-stars-control-and-sensitivity-settings.html): the right thumb handles every action button, with the main one where the thumb rests.
- [Call of Duty: Mobile](https://blog.activision.com/call-of-duty/2019-10/Getting-a-Grip-on-the-Call-of-Duty-Mobile-Controls): joystick on the left, and pushing it forward sprints.
- [Apple's game design guide](https://developer.apple.com/design/human-interface-guidelines/game-controls.md): show the joystick wherever the thumb lands, and combine walking and sprinting in one control.

## Similar games

We checked these so that ours stays its own game. Bigfoot and photo games are a shared idea, so what counts is that our name, art, characters, story and text are all our own.

| Game | What it is | How ours differs |
| --- | --- | --- |
| [Sneaky Sasquatch](https://en.wikipedia.org/wiki/Sneaky_Sasquatch) | You play the Sasquatch and steal food (Apple Arcade) | You are the person searching |
| [CryptidCam](https://store.steampowered.com/app/3772620) | Cozy, funny first-person photo game with eight creatures (PC and Mac) | One Squatchie with a personality, seen from above, with camp life |
| [Bigfoot Quest](https://store.steampowered.com/app/2798250) | Point-and-click puzzles in the Pacific Northwest, with clues that lead to Bigfoot's den (PC and mobile) | Free movement, a day and night at camp, and no puzzle screens |
| [Bigfoot Photo Hunter](https://hauntedwindow.itch.io/bigfoot-photo-hunter) | Quiet first-person walk with a camera (PC, Mac and Linux) | Funny, with clues, a store and a story |

## Open questions

These are Claude's suggestions. **None of them is decided yet.**

| Question | Suggestion |
| --- | --- |
| Ending | You become friends with Squatchie. The other option is one perfect photo. |
| Store | The owner buys your blurry photos, and you spend the money on food, bait and a better camera. |
| Buttons | One changing action button, plus a camera button |
| First version | The small MVP and the chapter order above |
| Hunger | Food is for cooking and bait. You can't starve in the first version. |

## Decisions

| Date | Decision |
| --- | --- |
| 2026-12-31 | New concept: you search for Bigfoot on vacation. This replaces the snack-stealing game, which was too close to Sneaky Sasquatch. |
| 2026-12-31 | Mood: cozy and funny, with only very slightly spooky nights |
| 2026-12-31 | Three places: campground, store and cave |
| 2026-12-31 | The day runs from morning clues to a night photo, as described above |
| 2026-12-31 | Godot 4.8 stable, Blender and GitHub |
| 2026-12-31 | 2.5D low-poly look with a fixed, tilted high-angle camera |
| 2026-12-31 | Landscape, with a joystick under the left thumb |
| 2026-12-31 | World, looks and controls matter most |
| 2026-12-31 | The forest is called Gifford Pinecone Forest |
| 2026-12-31 | Test phone: Google Pixel 10a |

## Later (not in the MVP)

- More upgrades, food, bait and tools
- More clue trails and new places in the forest
- Decorating the camp
- Fishing and cooking recipes
- Weather
- Other campers and more people to talk to
- Squatchie strikes a pose or plays pranks on you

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
