# Proposal

**The depth meter was retired on 1 January 2027** (`retire-the-depth-meter`). Whatever
this names under `matches/` or `tests/`, and the `depth-meter` specification, is kept at
the same path under
`openspec/changes/archive/2027-01-01-retire-the-depth-meter/as-built/`.

## Why

The game is meant to be one a player can stay with: an army built, fought, studied and
refined, against the campaign and then against people. That needs a ladder of skill, as
chess has, where a better army reliably beats a worse one through many levels. A game
with counters and no ladder is rock, paper, scissors with more pieces. Nothing in the
repository can say which this is, and every rule change waiting to be proposed - sight,
armour, a series of games, harder levels - is a claim that the game gets deeper.

Two rough readings have been taken (see design.md). Both say the game is fair and wide.
On the ladder they disagree: bred one way, armies learnt to beat the last few they met
and nothing else; bred another, the later armies beat earlier ones they had never met
two times in three. How the armies were bred changed the answer. A meter kept in the
repository takes the reading one way, every time, so that a rule is judged by a number
and not by a feeling.

## What Changes

- **A league of armies, bred at equal points.** `python matches/depth.py` breeds armies
  in several separate runs. In each generation new armies - changed copies of recent
  champions, and fresh ones - fight champions old and new of their own run, and the best
  joins them. Then champions of every run fight each other, every pairing from both
  seats.
- **A reading of five figures**, with the counts they come from:

  | Figure | What it says |
  |---|---|
  | Fair | How many pairings change their winner with the seat |
  | Decided | How many fights end with a winner |
  | Tiers | How many times more breeding makes armies that beat the ones below twice as often as they lose, against armies they never met. This is the ladder |
  | Counters | How many threes of armies beat each other in a circle. This is the width |
  | Best all-rounder | The best single army's record, and the smallest mix of armies that no army beats |

- **The armies are kept.** Each champion is written as a file that can be read, fought
  with, and played through the real roles. An army given as a file is entered in the
  round robin and placed among the champions, so a person's own army can be measured.
- **The same seeds give the same reading.** The seed is the measuring's alone: nothing
  in a fight is left to chance, as now.
- **The meter is proven on games whose depth is known.** Three made-up games are measured
  by the tests: one where the higher number wins, which is all ladder; rock, paper,
  scissors, which is all counters; and one with both. The meter has to read each as it is.
- **A first reading is written up** as `matches/RESULTS-DEPTH.md`, under today's rules.
  It is what later changes are measured against.

### Choices made

- **Depth is counted in amounts of breeding.** A fight between two armies is certain, so
  "wins two times in three" means nothing of a pair. It does mean something of two
  amounts of breeding: the armies bred for longer, against armies of other runs bred
  for less.
- **Only armies made of cards are bred.** Cards can be changed a little at a time and
  still mean something. An army written in C can be entered by file.

### Not included

- Any change to a rule, a level, a card or a screen. The meter only reads.
- An opponent for a person to play. The league's armies are a by-product.
- A measure of a series of games between two people, which has no rules yet.

## Capabilities

### New Capabilities

- `depth-meter`: how the game's depth is measured - the league armies are bred in, the fights between them, the figures a reading gives, and what makes a reading one that can be trusted and compared

### Modified Capabilities

None.

## Impact

- `matches/depth.py`, new: the league, the figures and the report. `matches/RESULTS-DEPTH.md`,
  new: the first reading.
- `service/campaign.py`: a way to fight two armies against each other and keep nothing,
  beside `trial`, which fights an army against a level.
- `tests/test_depth_meter.py`, new, and one slow test that plays a bred army through the
  real roles.
- `README.md`, `MODULE_DESCRIPTION.md`, `SPEC_COVERAGE.md`.
- Nothing in `domain/`, `http/` or `storage/`. No rule, level, save or served answer
  changes. A full reading takes most of an hour on four cores; the tests take a small one.
