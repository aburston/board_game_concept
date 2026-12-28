# Design

## Context

See `proposal.md` for why. What shapes the approach:

- "Icons" is read as the sprites, the pictures a player chooses for a type. The other
  set, `ICONS` in `sprites.js`, has one for each entry of the rule language and a test
  that holds it to that.
- A sprite is 12 by 8 characters, twice, with a palette. Its name is in
  `domain/sprites.py`, which every definition is checked against, and a test holds the
  two lists to one another. The nearest two of the sixteen, `keep` and `wall`, are 12
  pixels apart.
- A theme is sixteen bars of text in `themes.js`: lead, chords and a rhythm. It is in
  four, at 120 beats to the minute, because the units move on the kick. `music.js`
  plays any theme it is handed.
- A level's theme is found by its number in its chapter: `themeOf(level.level)`, taken
  round again past eight. The browser tests know a theme by that number too, from the
  mark `music:theme:<number>`.
- `button(text, onClick, attributes)` in `app.js` makes nearly every button. Eight
  submit buttons are made by `element('button', …)`. Some buttons are given their words
  later: the page turner, the sound switch and the settings gear.
- A level on a phone of 360 by 640 may not scroll, and its bars are nearly full.

## Goals / Non-Goals

**Goals:**

- Sprites and themes stay text that can be read and corrected in review.
- A button without an icon cannot be added by forgetting one.

**Non-Goals:**

- Faithful arrangements. As now, each is a tune over a dance beat.
- Loading the notes or pictures piece by piece.

## Decisions

### The 48 sprites

| kind | names |
| --- | --- |
| creatures | spider, scorpion, snake, bat, bee, snail, jellyfish, mantis, shark, turtle, frog, owl, wolf, bull, unicorn, raven |
| machines | rocket, drone, mech, cannon, jeep, submarine, helicopter, satellite, crane, train, bomber, glider, digger, mortar, radar, robot |
| characters | knight, archer, wizard, ninja, viking, pirate, monk, giant, ogre, mummy, imp, golem, alien, astronaut, samurai, jester |

They go after the sixteen, in this order, so the sprites a player knows stay first. A
name is for good once a game may have been saved with it, so a drawing that does not
work is drawn again and not renamed after release. There is no skeleton: a skull on the
board is where a unit fell.

The least distance between two shapes is eight pixels of ninety-six, as the rule icons
already have of 144. All sixteen pass it.

*Instead of* recolouring the sixteen: the spec has them told apart without colour.

### Looking through 64

At 360 wide about five sprites stand in a row, which is some thirteen rows, or two to
three pages. The workshop's pages already do this. What is added is opening at the page
of the sprite a type has, by the `held.find` that `renderPages` takes. The armoury's
picker is radio buttons on a page that scrolls, and only grows.

No headings or search: three pages are quicker to turn than a filter is to use.

### Notes in `works.js`, chosen by a level's key

`themes.js` is 13 KB for eight, so 64 come to about 95 KB. The notes move to `works.js`,
which is data alone; the reader, the table and the shuffle stay in `themes.js`.

Each theme gains a `key`, such as `swan-lake`, in place of `level`. A table in
`themes.js` goes from a level's key (`basics-1`, `1`, `doctrine-advance`, `freeplay-9`)
to a theme's. `musicOf` in `app.js` hands over the level's key, which it has from the
address. The mark becomes `music:theme:<key>`.

A test holds the table to `campaign.levels()`: every level there is has a theme, and no
two the same. A key it does not know, from a server newer than the page, gets the
shuffle.

*Instead of* leaving levels with their eight and putting 56 in the shuffle: a player
spends their time on levels and would seldom hear the new ones.

### Which works, and how they are checked

All are in two or four, by composers dead more than seventy years, and published before
1930. A work with a stray triplet has it squared to the grid. The table in the proposal
is held to three rules: no composer twice in a chapter, Workshop unchanged, and works
that sound like machines in Hacker.

Notes come from public-domain scores where one can be reached, and from memory where
not. Each theme says in a comment which it was. No test can hear a wrong note, so the
user listens to them on `listen.html`, as was done for the first eight. A work that does not
survive is changed for another.

All of them were wired to their levels before being heard, since the user asked for the
change to be applied in one go. A level's work is one line of a table, so one that is
turned down is changed there.

The four-bar test of two works alike is on the lead's pitches and lengths. It would
catch one theme pasted over another.

### `button` takes an icon

```
button('fight', 'FIGHT', fight, { … })      an icon by name, then words
button(null, [spritePicture(…)], choose, { bare: 'choice' })
button('less', null, lower, { bare: 'step' })
submit('sign-in', 'Sign in')
linkButton('next', 'NEXT LEVEL', hash, { class: 'onward' })
```

`button` throws where the icon's name is unknown, and where there is none and no `bare`
saying why: `choice`, `step`, `value` or `settings`. `bare` is written on the node as
`data-bare`, which the walks read. `relabel(node, icon, words)` changes both together,
for the page turner, play and pause, and the sound switch, in place of `textContent`.

`linkButton` is for a link that is drawn as a button: the classes `onward`,
`primary-link`, `to-map`, `to-saves` and `to-lobby`. A link in a sentence or a table is
made by `link`, as it was.

*Instead of* a stylesheet that adds icons by class: the icon would be apart from the
action, and nothing would notice one missing.

### The icons are a table of their own

`BUTTONS` in `sprites.js` is rows of 12 by 12, one ink, drawn in `currentColor`. So an
icon has the contrast its button's words have, on a plain, primary, dangerous or
disabled button alike. The gear, lock, flag and speaker of `MARKS` are used by name
where they already are the picture.

Fifty-eight cover every button, one to an action and not one to a button:

| group | icons |
| --- | --- |
| going | next, map, lobby, saves, settings, close, confirm, page |
| playing | fight, play, pause, step back, step on, first, last, skip, again, study, latest, win, board, workshop |
| making | add, less, remove, clear, keep, edit, reset, take back, flag, push, up, down, open, shut, stock, bring |
| reading | hint, costs, C, machine code, traces, smaller text, larger text |
| account | sign in, sign out, register, password, seat, commit |
| sound | sound, sound off |
| map | Basics, Command, Freeplay, Hacker, a lock; Workshop has that of the workshop |

Two actions that are alike in the player's eyes share one: every kind of closing is
`close`, and `remove` and `take out` are one.

### Beside the words, or above them

The icon stands before the words, 16 pixels high. In the bars of a level and of a study
in a narrow window, and in the replay's row of controls, it stands above smaller words,
as the icons of the rule tray do. That makes `◀`, `▶` and `▶|` with a word no wider than
`TRY AGAIN` is now.

Where a button still does not fit, its words are shortened with the whole of them kept
as its name for a reader. An icon or a word is not dropped.

### Where it is checked

- Under Node: the shapes, palettes, sizes and distances of every table; the themes.
- In the browser walks: a helper looks at every visible button and dressed link of a
  screen for an icon and a word, or an allowed `data-bare`. Each existing walk calls it
  where it already stops, at both sizes. Walks that find a button by `▶ FIGHT` find it
  by its name.

## Risks / Trade-offs

- [56 themes from memory will have wrong notes, and a famous tune shows them at once]
  → Fifty are copied from scores. The six from memory say so, to be heard first.
- [48 sprites of 12 by 8 may not look like their names] → A sheet of all of them, at the
  size of the board and of the tray, for the user to look at before the names are fixed.
- [Bars on a phone overflow with icons and words] → Done early, with `campaign_fits`
  run on every level at 360 by 640.
- [Some works lean on chromatic notes, the Bumblebee most] → They are listed as strays,
  which the spec allows. If it clashes with the strikes it gives way to another.
- [Players who know Basics by its music hear other tunes] → Accepted: Workshop keeps
  its own.
- [The music tests go over every theme on nine beats, eight times the work now] →
  Measure; run the nine beats on a few themes with and without an upbeat, and one beat
  on the rest.
- [120 KB more to load] → It is text on a local server or inside the app.

## Migration Plan

Nothing stored changes. Going back after release would leave saved types naming sprites
the old version cannot read, so once released the names stay even if the rest is undone.
