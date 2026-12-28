# Design

## Context

See `proposal.md` for why. What there is to build on:

- `march` in `turns.js` shows each turn on its beat, and already waits, in `seen`, while
  settings are open.
- A turn of a kept fight, as `kept_turn` serves it, has both armies after the turn, its
  events, and the traces of the player's units: ticks, energy charged and the order. It
  has not the values before the turn, the meter, or what a step cost. The raw record
  the service reads has all but the last, and that is `UnitType.move_cost`.
- The replay has a speech bubble with a tail, in `play.js` and `style.css`.
- `campaign.js` says of the page: "Nothing here knows a rule of the game".

The level was fought from all 32 squares of the half. The first blow falls on turns 3
to 9, never on the last turn, and the Pawn always holds 2 energy before and after it.
What happens between differs:

| | Squares |
|---|---|
| It steps and strikes, and thinking is not charged (as the level opens) | 12 |
| It stands still and strikes, and thinking is not charged | 10 |
| It stands still and strikes, and thinking is charged 1 | 4 |
| It steps, thinking is charged 1, and nothing is left to strike with | 6 |

So a text written for the opening square would be false for 20 of the 32.

## Goals / Non-Goals

**Goals:**

- Every number in a bubble comes from the fight on the screen.
- What waits can wait on any turn, so that another level could explain something later.

**Non-Goals:**

- Explaining attacks of other levels, or in a multiplayer replay.
- Explaining while a fight is studied. The account is with the turn if that is wanted.
- Changing the level, so that its first attack is always the same one.

## Decisions

**The server does the sums, the page has the words.** `1.yaml` gets
`explains: first attack`. For such a level `kept_turn` finds the first turn with an
`attacked` event and, if that is the turn asked for, adds `account`: for compute the
`compute`, `ticks`, `cap`, the meter before and after and what was charged; for energy
what was held before, `thinking`, `step`, `strike`, `rest`, what is held after and the
most it can hold; for each of the two units its health before, the blows with whose they
were, and after. A step says its fare and whether it was ordered and paid, and a strike
its cost and whether it was paid, so that the page can say why nothing was taken. A level
is refused such an explanation unless it is one unit against one, as the account is of two. Working it out in the page would put the fare and the meter in a second place,
against what `campaign.js` says of itself, and needs numbers the page is not sent.

It is worked out when the turn is read and kept nowhere, so fights already kept have it
too.

**The first attack, whichever it is.** For 6 squares it is one the Pawn cannot strike
in. Waiting for the first in which both strike would stop the fight at the second blow,
with the player having watched one go by unexplained; and that thinking can cost a
strike is the best reason there is to care about compute.

**Five bubbles, in the order of the turn.** Compute is before energy because its charge
is the first line of the energy sum. Energy is two: spent, then got back. On one bubble
the sum is 2 = 2 and the point is lost, and its six lines are more than a phone has room
for. The words, for the level as it opens:

| | Lines | Beneath |
|---|---|---|
| **1 Compute** | Meter before 0 · Thinking +96 · Meter now 96 of 300 | Your Pawn reads its cards every turn, and that takes ticks. Compute 3 makes a meter of 3 × 100 = 300. Each time it fills, thinking costs 1 energy. |
| **2 Energy spent** | Held 2 · Thinking −0: the meter did not fill · Step −1: health 4 ÷ 4, rounded up · Strike −1: its attack is 1 · Left 0 | A unit that cannot pay for a step or a strike does not make it. |
| **3 Energy back** | Left 0 · End of the turn +2 · Now 2 of 2 | Every unit gets up to 2 back each turn, and never holds more than it was built with. |
| **4 Your health** | Had 4 · The Stray's strike −1: its attack is 1 · Now 3 of 4 | Health does not come back. |
| **5 Their health** | Had 2 · Your Pawn's strike −1: its attack is 1 · Now 1 of 2 | Both strike at the same moment. At 0 a unit is destroyed, and its flag falls. |

Each has its statistic's icon and colour, and the value after it as the blocks the board
draws, so that the bubble and the unit can be seen to say the same.

**`march` waits on what `show` answers.** `showThrough`'s `show` may return a promise,
and the next turn is not looked for until it is kept. The beat needs nothing more: a turn
that is late is already shown on the next beat there is. The music goes on, as it does
under settings. Going through a fake cover instead would stop the level's own keys and
have settings and the bubble undo each other.

The bubble comes a beat after its turn, when the units have arrived and the blow has
sounded. Whatever ends the showing - skip, leaving, another fight - keeps the promise and
takes the bubble with it, in one function, so that none is left waiting.

**Placed by measuring, away from the other unit.** It goes above or below its unit, or
beside it, on the first of the four sides that has room and is clear of the other unit.
Where none is - for the enemy's health in the middle of a phone's board - it covers the
other. It may
cover the empty rows under the board, which hold nothing while a fight is shown, but not
SKIP. The size is measured again when the window's is changed. The replay's bubble
is held to a part of the window and scrolls within itself beyond it, which nothing on a
level may, so its look is shared and its placing is not. It is a module of its own, `explain.js`, as `level.js` is long already.

**Every time, with a way out.** Remembering that it was read would need a place to keep
it and a way to ask for it again. Closing it is one press.

## Risks / Trade-offs

- [The five are more reading than a beginner wants after one press] → One value each, at
  most five short lines, and one press closes them all.
- [A bubble of five lines does not fit beside an attack in the middle of a phone's board]
  → Measured by the walk at 360 by 640 for the opening square, the top edge and both
  sides; the sentence beneath is what gives way in size first, and the lines never do.
- [Walks and the Android drive fight this level] → They press skip, which ends the
  explanation at once; a walk that watches it through is added.
- [Blocks show the end of the turn while the bubble says what was before] → Each bubble
  ends on the value the board shows.
