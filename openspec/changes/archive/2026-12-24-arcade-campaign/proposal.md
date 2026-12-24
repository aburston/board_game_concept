# Proposal

## Why

The campaign holds a whole single-player game - eight levels, an army that
grows, programs built from rules - and plays like paperwork. The first level
is a page of about 340 words two and a half screens tall, its units are
designed on a different page, and a fight opens on its last turn with the
result already told, waiting for somebody to press play.

Designing a unit, programming it and finding out what it does **is** the
game. That loop should be one screen, and going round it again should take
one press.

This follows `arcade-look`, whose sprites and blocks it is drawn with, and
`campaign-mode`, whose levels, rules and fights it keeps. It takes the place,
for the campaign, of the two changes `arcade-look` said would follow: quieter
screens, and programs built from icons.

## What Changes

**The way in**

- A player who signs in arrives in the campaign, at the furthest level open
  to them. Multiplayer games are behind a small link. The observer, who has
  no campaign, and the administrator, who is there to run games, still arrive
  in the lobby, where the administrator is offered the campaign as now. An
  address that names a screen still opens that screen.
- The ladder of cards becomes a **map of eight levels** in order, each with
  its number and stars, or a lock. What the interface called a step it calls
  a level. After the last, the doctrines follow.

**One screen for a level**

- A level is **one screen: the board, the workshop beside it, and Fight**.
  The board stays where it is while units are designed, while they fight and
  after. At 1280 by 800 none of these needs scrolling to. On a phone the
  board and Fight stay in view and the workshop scrolls beneath them.
- **The workshop is one unit type at a time**: its sprite, its four
  statistics as blocks that are pressed to raise and lower, and its rules.
  Tabs of sprites change which type is shown. The budget is blocks that go
  out as the army grows.
- **A new type begins with choosing a sprite.** It is given a name and a
  symbol, which can be changed but need not be thought about.
- **The opponent is read off the board.** Choosing an enemy unit shows its
  blocks in the workshop's place, instead of a table of every type.
- **One short line says what the level asks.** The longer lesson is behind a
  hint button, and nothing else is explained until it is asked for.
- **Changes are kept as they are made.** There is no button to save a type,
  and Fight always fights what is on the screen.

**Rules as icon cards**

- A rule is a card of **two icons, when and do**, with its number or signal
  where it has one. Icons are chosen from a tray of those unlocked. Cards are
  put in order by dragging, or from the keyboard.
- There are **25 pictures**: twelve conditions and thirteen actions. The nine
  moves that go even onto a unit's own side are their move's picture with a
  **push mark**, turned on and off on the card, not nine pictures more.
- The rule under the pointer or the keyboard is said as a sentence, and a
  reader is told every rule as one. No icon is the only way to know a rule.
- One meter shows how much of a type's thinking its rules may use, and says
  when they can use too much. Each rule's price, the C and the machine code
  are behind a button.
- What a level unlocks is shown as **new icons** when the level is opened.

**The fight**

- **Fight plays at once, on the same board, at one set pace** of about two
  turns a second, with nothing to press but skip. Every army that ships as
  proof a level can be won wins within 21 turns, so such a fight is over in
  about ten seconds.
- **The result is not told before it is seen**: not in a heading, the page's
  title or anything said to a screen reader. It arrives when the last turn
  does - YOU WIN, YOU LOSE, DRAW or STALEMATE - with the reason in a few words.
- **A stalemate is cut short.** The rules wait fifty turns in which nothing
  happens before they stop a game. The showing stops shortly after the last
  thing that happens and says STALEMATE. The game's rules and its record do
  not change.
- **What comes next is one press.** After a win it is the next level; after
  anything else it is try again, which returns to the workshop with
  everything as it was left. Retries are free and there are no lives.
- **Studying a fight is offered afterwards**, never during its first showing:
  the turns can then be stepped through, and choosing one of your units shows
  its cards with the one it acted on lit.
- **Turns are always shown in order.** A turn that is read slowly can now
  arrive after a later one and replace it on the screen. That is fixed, for
  multiplayer replays too.

**Stars**

- Each level has **three stars**: one for winning within a number of points,
  one within a number of turns and one within an amount of thinking. Each
  level publishes its three targets, and the army that proves a level can be
  won earns all three. The army that proves level 5 spends its whole budget
  today, which would make a star of any win; it gives up one unit it turns
  out not to need.
- A star is earned on its own, by any win, and is kept. They are worked out
  from the bests already recorded, so an existing campaign has its stars from
  the start. As with those bests, nothing is unlocked by a star.

**BREAKING**: the campaign's separate army, briefing and fight pages are
gone. Their addresses lead to the level.

Not in this change:

- **Harder levels.** Levels 4, 6, 7 and 8 can be won by the army that won the
  level before, without redesigning it. That is the next change, best made
  once the new game has been played.
- Lives, a clock, a running score, a table of players, or sound.
- Playing without an account.
- Rebuilding the multiplayer screens. They gain the replay fix and nothing
  else.
- Any change to the rules of the game, to what a rule means, or to the
  command-line roles.

## Capabilities

### New Capabilities

None. The game is there; this changes how it is presented and scored.

### Modified Capabilities

- `web-interface`: where a player arrives; the campaign's map, its single
  level screen, rules as cards, the first showing of a fight and the study of
  it afterwards take the place of the ladder, briefing, army, formation and
  fight screens; a replay shows turns in the order asked for.
- `campaign-ladder`: a level publishes its star targets and one short line
  saying what it asks; its proof of being winnable earns every star.
- `campaign-progress`: stars, earned from the bests a campaign already keeps.
- `campaign-army`: a type has a sprite its player chooses, and is given a
  name and a symbol where none is offered.

## Impact

- **Web interface**: most of the work. `campaign.js` is largely rewritten,
  and `rules.js` with it; `sprites.js` gains 25 rule icons and a push mark;
  `play.js` gives up its player of turns to be shared, and is otherwise left
  alone; `app.js` changes where sign-in leads.
- **Service layer and levels**: each level's file gains three targets and a
  short line. A campaign's answers gain stars, targets and sprites.
- **HTTP API**: fields are added to the campaign's answers and none is
  removed, so another client goes on working. Whether a client tells a result
  early is its own affair: the answer to a fight still carries it.
- **Storage**: a campaign type gains a sprite. One kept without is given the
  sprite it is drawn with today, on both backends.
- **Tests**: the campaign's browser walks are rewritten for the new screen.
  New ones hold that no result is told early, that a stalemate is cut short,
  that turns appear in order when they arrive out of it, and that a level can
  be played from the keyboard alone and at 360 pixels wide.
- **Documents**: `README.md`, `RULE_LANGUAGE.md`, which gains the icons, and
  `MODULE_DESCRIPTION.md`.
