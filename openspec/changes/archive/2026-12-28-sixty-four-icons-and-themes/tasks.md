# Tasks

The three parts, 1–2, 3–4 and 5–7, do not depend on one another and can be released apart.

## 1. The sprites

- [x] 1.1 Raise the tests to at least 64 names and to eight pixels between any two shapes, and verify that the sixteen there are pass the second and fail only the first
- [x] 1.2 Draw the 16 creatures with two frames and a palette each, with their names in `domain/sprites.py`, and verify with `test_sprite_pictures.py`, the 3 to 1 contrast included
- [x] 1.3 Draw the 16 machines, and verify the same way
- [x] 1.4 Draw the 16 characters, and verify the same way and that there are 64
- [x] 1.5 Give the user a sheet of all 64 at the sizes of the board and the tray, redraw what they cannot recognise, and verify that they accept the names, which are then fixed
- [x] 1.6 Say 64 in place of sixteen in `README.md` (`GAME_RULES.md` gives no number), and verify that a definition naming no such sprite is refused with all 64 named, on both backends

## 2. Choosing among them

- [x] 2.1 Open the looks of a type at the page its sprite is on, and verify in `campaign_workshop.cjs` with the last sprite of the set, at 360 by 640 and 1280 by 720
- [x] 2.2 Verify in a browser that every sprite can be reached by keyboard and by finger in the workshop and the armoury, and that a level does not scroll while the choice is open

## 3. Themes by key

- [x] 3.1 Move the notes of the eight to `works.js` with a `key` each, and serve and list it in `test_static_serving.py` and `MODULE_DESCRIPTION.md`; verify that the notes of all eight are the same as before
- [x] 3.2 Choose a level's theme by the level's key from a table, with the eight on Workshop and every other level on the eight for now, and change the mark to the key; verify in `test_music.py` and `music.cjs`
- [x] 3.3 Take the number eight out of the shuffle's tests and `listen.html`, and measure the tests with 64 stand-in themes; verify that `test_music.py` stays under a minute

## 4. The 56 themes

Each batch is written from a public-domain score where one can be reached, with a comment
saying so or not. It is verified by `test_music.py`, for bars, key, strays, held and high
notes, and four bars alike. Hearing them is a task of its own, 4.11.

- [x] 4.1 Basics, levels 1 to 8
- [x] 4.2 Command, levels 1 to 8
- [x] 4.3 Freeplay, levels 1 to 8
- [x] 4.4 Freeplay, levels 9 to 16
- [x] 4.5 Hacker, levels 1 to 8
- [x] 4.6 The first eight that are only in the shuffle
- [x] 4.7 The last eight that are only in the shuffle
- [x] 4.8 Hold the table to `campaign.levels()`: verify that every level has a theme, no two the same, and no composer is twice in a chapter
- [x] 4.9 Verify in `music.cjs` that a level of each chapter plays its own theme, a doctrine included, and that the turns keep to the beat
- [x] 4.10 Put the 64 in `README.md`, and verify with a test that its tables name the works the game has
- [x] 4.11 Have the user listen to the 56 on `listen.html`, the six from memory first, change what they turn down, and verify that they accept the rest

## 5. The icons of buttons

- [x] 5.1 Draw the `BUTTONS` table and verify in `test_sprite_pictures.py` that each is 12 by 12 in one ink and that any two are eight pixels apart
- [x] 5.2 Give `button` and `link` their icon, add `submit` and `relabel`, and style the icon beside and above the words; verify under Node that a button with no icon and no `bare` is refused
- [x] 5.3 Write the walks' helper that looks at every button of a screen, and verify that it fails on a screen not yet done

## 6. The campaign's buttons

- [x] 6.1 Dress the bars and top of a level and of a study, and verify with `campaign_fits.cjs` that nothing scrolls or is cut off on any level at 360 by 640, 1280 by 720 and 1366 by 600
- [x] 6.2 Dress the workshop, its cards, its trays and what opens over it, the page turner included, and verify with the helper in `campaign_workshop.cjs`, `campaign_command.cjs` and `campaign_hacker.cjs`
- [x] 6.3 Dress the map, the result of a fight and the saves, and verify with the helper in `campaign_levels.cjs` and `campaign_saves.cjs`
- [x] 6.4 Dress settings and the sound switch, with the word beside the gear from 900 wide, and verify that its name to a reader is as it was

## 7. The other buttons

- [x] 7.1 Dress sign-in, registering, the password and the lobby, and verify with the helper in `walk.cjs`
- [x] 7.2 Dress the armoury and the administrator's setup, and verify the same way
- [x] 7.3 Dress the replay's controls, traces and bubbles, and verify in a browser that play and pause change icon and word together, and that the controls fit at 360 wide
- [x] 7.4 Verify that no button holds a typed sign such as `▶`, `⚑` or `✕`, that every icon is hidden from a reader, and that a disabled button's icon is dimmed

## 8. Together

- [x] 8.1 Add the changed requirements to `SPEC_COVERAGE.md` with the tests that hold them, and verify that each test exists
- [x] 8.2 Run the whole suite on both backends, browser walks included, and verify that it passes
- [x] 8.3 Build the Android app and drive it, and verify that a new sprite, a new theme and the dressed buttons are in it
