# Design

## Context

See `proposal.md` for why, and `specs/` for what is required. What shapes the
approach:

- The campaign's service (`service/campaign.py`) already does everything the
  game needs: it keeps the army and formations, fights a step and answers when
  the fight is over, keeps the first win and the latest fight, and serves every
  turn with what each rule did. Little is added to it.
- The interface is plain JavaScript modules with no build step and no code of
  other people's. `campaign.js` (1013 lines) is four pages; `rules.js` (435) is
  a list of sentences with menus. Every change of state redraws the page.
- `play.js` draws replays for both kinds of game. Its `showTurn` sets the
  screen from whichever answer arrives last, whatever was asked for last.
- A fight takes 0.04 to 0.13 seconds on SQLite and about 1.2 at worst on YAML.
- The rules stop a game after fifty quiet turns, when its state repeats, or at
  500 turns.

`art/screens.png` is a mock-up of the level being prepared, won and studied, the
map, and both on a phone. `art/icons.png` shows the 25 icons, large and at
the size of a card, and `art/icons.md` holds them as they will be written.

## Goals / Non-Goals

**Goals:**

- One turn of the loop - change something, fight, see why - needs no page
  change and as few presses as can be.
- Rules, scoring and refusals stay the server's. The page works nothing out
  that a refusal could then contradict.
- Multiplayer screens behave as they do now, but for the order of turns.

**Non-Goals:**

- Hiding the result from somebody who reads the network's answers.
- Animating a fight beyond what the board does now.
- Sharing the workshop with the multiplayer armoury.

## Decisions

### 1. One screen in three states, held in one place

`campaign.js` keeps the way in, the map and what is loaded. A new `level.js`
draws the level and holds its state: `building`, `showing`, `shown` or
`studying`. A new `workshop.js` draws the type; `rules.js` becomes the cards
and their tray. The board is built by one function whatever the state, in the
same box, which is what keeps it from moving.

*Instead of*: a route for each state, as now. The address would then say a
fight was on, a reload would have to answer what to show in the middle of a
first showing, and the back button would step through states that are not
places. The address names the level and nothing finer. Reloading during a
showing leaves the fight kept and the level ready to be built; its result can
be read by studying it.

### 2. Addresses

`#/` is where a player is sent on: the furthest open level, or the map once all
are won. The lobby moves to `#/lobby`, and every link to it with it, so that it
survives a reload. `#/campaign` is the map and `#/campaign/level/<key>` a level.
The old `/step/<key>`, `/step/<key>/fight/<which>` and `/army` are replaced in
the address, not pushed, so that the back button is not caught by them.

The observer and the administrator at `#/` are sent to `#/lobby`. Which level is
furthest comes from the campaign's overview, which is read there anyway.

### 3. Turns: one player, which asks ahead and answers only the last asked

The part of `play.js` that asks for and shows turns becomes `turns.js`:

- Every request for a turn takes a number, and an answer is shown only if its
  number is still the latest. This alone fixes the order, for both games.
- During a first showing it reads up to four turns ahead and holds them, so a
  half-second beat does not depend on a half-second answer. Beats are counted
  from when a turn was shown, so a late one waits and none is skipped.
- Leaving the level, or starting another fight, ends it.

*Instead of*: sending every turn with the answer to the fight. It would be
simpler to play, but a 62-turn stalemate at level 8 is a large answer to wait
for before the first turn moves, and the routes to read turns are already
there.

### 4. The server says where a showing stops

`shown_until` is worked out when a fight is resolved and kept with it: the final
turn of a decided fight; otherwise the last turn holding an event the rules
count as something happening, plus three, and never past the final turn. It is
read backwards from the end, so a quiet game costs at most fifty short reads,
once. A kept fight without it has it worked out when it is read.

*Instead of*: the page looking for the quiet itself. It would need turns it has
not reached, and would hold its own copy of what counts as something happening.

### 5. Nothing tells the result early

The answer to a fight is put in `level.js`'s own keeping, `withheld`, and
nothing that draws is given it until the last turn has been shown or skipped
to. What would tell it by accident is what matters, and a test looks for each:

- The turn count: shown as "Turn 4", never "4 of 11", with no slider.
- Stars, the map, new room and new icons: the campaign's overview, army and
  vocabulary are not read again until the result is out.
- The live region, the page's title and `aria-label`s, checked at every turn.

The level's stars in the heading stay as they were before the fight until then.

### 6. Keeping changes: one queue

Changes to the army and the formation go through one queue in `level.js`, in
order, one at a time. The screen shows a change at once and takes what the
server answers when it comes. A second change to the same statistic waiting in
the queue replaces the first, so holding `+` sends one request and not ten.
Fight joins the end of the queue. If anything before it is refused or not
answered, the fight is not asked for, the rest of the queue is dropped, and the
army and formation are read again, so the screen shows what is kept.

A formation nobody has arranged is proposed afresh by the server after a change,
as now: raising a statistic may mean fewer units, on the board at once. One that
has been arranged or fought is left alone and may then be over budget, which the
interface says and does not fight.

*Instead of*: a request for each press as it is made, in any order. Two answers
crossing would put an old army on the screen.

### 7. Statistics: what the page refuses and what it asks

Each statistic has `-`, its blocks and `+`. The page knows only each range and
two rules it can state before trying: a type with rules keeps at least 1
compute, because the service would otherwise take its rules with it; and
compute 0 hides the cards and says why. Every other refusal is the server's own
words, with the statistic put back.

### 8. A new type

Choosing a sprite sends the sprite and the starting statistics: attack 1, health
2, energy 4, compute 1, which is 8 points, lawful, and within level 1's budget.
With no rules it stands still, so at level 1 it draws no win: checked, the fight
is undecided. The server gives the name from the sprite (`Crab`, then `Crab2`)
and the symbol from the sprite's letters, then any free letter. The name and the
symbol are given by the service and not the page, so any client may leave them
out.

### 9. A sprite kept with the type

A campaign type gains `sprite`, held to `domain/sprites.py`'s list. It is passed
to the fight's setup as any type's is, and to the kept copy of what fought. One
kept without it is given, when it is read, what `sprite_for` gives it, which is
what it is drawn as today; nothing is written until it is changed. A campaign's
document is one piece of data on both backends, so no table changes.

### 10. Renaming

A program reads its unit's number from the order of names among its type, so
renaming a type's units would renumber them past nine. Renaming therefore
changes the type and leaves its units' names alone. A unit placed later takes
the stem its type's units already have in that formation, and the type's own
name only when there are none. Units' names are not shown in the campaign: the
sprite and number are.

### 11. Icons

The 25 pictures are twelve by twelve and live in `sprites.js` beside the
statistics', as rows of characters, drawn as one path a colour. They are drawn
at 34 pixels on a card and larger in the tray.

- **Own is solid and enemy hollow**, for flags, beside the two colours, so the
  only pair that differs by owner (`to_my_flag`, `to_enemy_flag`) is not told by
  colour alone. This is the one use of owners' colours outside a frame, and it
  means what it means there.
- **A family shares its shape**: a small arrow under a picture is going towards
  it, a down arrow beside a statistic is that it is low, corner marks are that
  something is near, a cross is that there is none.
- **The push** is a word in a box, `PUSH`, not a picture.

A test holds the icons to the vocabulary, so an entry added without a picture
fails, and checks that no two are the same shape once every colour is made one.

### 12. Cards: dragging, the tray and the keyboard

Cards are dragged with pointer events, which work alike for a mouse and a
finger; the browser's own drag and drop does not work by touch. Only the handle
starts a drag, so a finger elsewhere on a card still scrolls the workshop.

Choosing either half of a card opens the tray beneath it, holding that half's
icons with their words. Choosing one closes it. A number is a `-`/`+` pair and a
signal is four choices; both keep the range the vocabulary gives. From the
keyboard a card is one stop: Enter opens it, Alt with an arrow moves it, Delete
takes it out, and buttons in the open card do the same for whoever does not know
that.

### 13. Layout

Two columns from 900 pixels up: the board fills the height that is left, the
workshop is 27rem and scrolls inside itself. The page itself does not scroll.
Eight types, ten cards and the budget do not all fit at 800 high; what must is
the board, Fight, the tabs and the statistics, and the cards scroll below them.

Below 900 the board is a square as wide as the window, and it and Fight are held
at the top. At 360 by 740 that leaves about 250 pixels of workshop, seen in the
mock-up; it is why the workshop shows one type and the lesson is put away.

### 14. Targets

Measured from each reference army's own win. Points are what it cost, turns two
more than it took, and thinking a tenth more, rounded up to the next hundred.

| Level | Budget | Points | Turns | Thinking |
|---|---|---|---|---|
| 1 | 20 | 17 | 12 | 700 |
| 2 | 45 | 37 | 11 | 1100 |
| 3 | 75 | 67 | 23 | 2800 |
| 4 | 110 | 100 | 12 | 2500 |
| 5 | 160 | 133 | 13 | 2800 |
| 6 | 210 | 165 | 18 | 7200 |
| 7 | 265 | 249 | 13 | 9100 |
| 8 | 320 | 313 | 17 | 14000 |

Level 5's reference army cost its whole budget, 160, so any win would have had
the star. Without the Lance named first it still wins, on turn 11, for 133 points
and 2526 ticks; that becomes the reference.

Points have no slack because they are chosen and not suffered: a player sees them
before the fight. The three may pull against each other, and need not be met by
one win.

### 15. The one line

| | |
|---|---|
| 1 | Walk up to their flag and destroy it. |
| 2 | One blow empties this Keep. Send two. |
| 3 | The flag is off to one side. Go and find it. |
| 4 | They want your flag. Do not walk it into them. |
| 5 | One program, several jobs. |
| 6 | You cannot see what guards the flag. Look first. |
| 7 | Tell the others what you know. |
| 8 | A full army. Use everything you have. |

A doctrine's is made from its name. Whether each line is true of its level is
checked against its lesson when it is written into the level's file.

## Risks / Trade-offs

- **Icons nobody can guess** → every icon has its words in the tray and its
  sentence on the card, and new ones are introduced a few at a time by the
  levels that unlock them.
- **Stars look like chores** → they unlock nothing, and the
  first thing offered after a win is the next level and not the same one again.
- **A fight whose state repeats while its units move can be long to watch** →
  skip is always there. It is not cut short, because something is happening.
- **Queued changes lost when a tab is closed at once** → the queue is short,
  since a request takes milliseconds; the browser is asked to warn while
  anything is waiting.
- **Rewriting the browser walks could lose what they hold** → each old walk's
  checks are listed and matched to a new one before it is removed.
- **A player bookmarked `#/` for the lobby** → they arrive in the campaign, with
  the lobby one press away.

## Migration Plan

Nothing is converted. An existing campaign's stars come from its bests, its
sprites from what it is drawn with, and its kept fights' `shown_until` from
their records. The interface may be put back without the service: every field is
added. Putting the service back too leaves `sprite` in campaigns' documents,
which must be ignored by the version before; this is tested, not assumed.
