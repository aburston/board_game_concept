# Design

## Context

See `proposal.md` for why, and `specs/` for what is required. In the specs a
*step* is a level of Workshop. What shapes the approach:

- `service/campaign.py` knows a `Challenge` by `number`, with None meaning a
  doctrine. The number decides what is open, how many types there is room for,
  what is unlocked, what a proposal is copied from and what a win opens.
- `won` in a campaign's document is a list of step numbers. Everything else is
  kept by the challenge's key: `'1'` to `'8'`, and `doctrine-<name>`.
- Fights are deterministic and take 0.04 to 0.13 seconds on SQLite, so a
  formation can be proven by fighting it.
- A studied fight already draws cards that can be read and not changed, from
  types served with their rules and sentences.
- `campaign-type-versions` decides whether an edit makes a version by which
  formations use a type.

## Goals / Non-Goals

**Goals:**

- A formation of given units is arranged, fought, scored and kept by the code
  that does so for any other.
- No kept campaign is converted, and none loses anything.

**Non-Goals:**

- A general system of chapters read from files. There are three, and they
  differ in kind.
- Making Basics hard for somebody who has played before.
- Balancing Freeplay, or changing how hard a Workshop level is.

## Decisions

### 1. A challenge has a chapter

`Challenge` gains `chapter`, one of `basics`, `workshop` and `freeplay`, and
every challenge a `number` from 1 to 8 within it. Code that asks whether
`number` is None, or compares it, is changed to ask the chapter first. There are
about thirty such lines, and each is a place where Basics 3 could be taken for
step 3, so all are looked at and none is left to a default.

*Instead of*: numbering all levels 1 to 24. Steps would need new keys, which
kept campaigns and addresses use, and the vocabulary's step numbers would shift.

### 2. Keys, and what is won

Basics levels have keys `basics-1` to `basics-8`. A Basics level is won when its
tally counts a win, so `won` stays a list of steps, readable by the version
before.

### 3. Whether Workshop is open

Open when `basics-8` is won, or when the document has `workshop: true`. That
field is written the first time a campaign from before is read that holds a type,
has fought a step or has won one. It is kept, and not worked out each time,
because removing the only type would otherwise shut the chapter.

A campaign that was opened before and never used is a new one: it has nothing to
lose by beginning at Basics.

### 4. A Basics level's file

`campaign/basics/<n>.yaml` has a step's `name`, `asks`, `lesson`, `targets` and
`opponent`, and:

- `new`: the stock type this level adds to those of the level before, and its
  rules;
- `opens_with`: the units and flag the level opens with;
- `reference`: the units and flag that win every star;
- `budget`, for a level with a roster. A level without one has an exact set:
  the units of `opens_with`, and its budget is what they cost.

Loading refuses a file whose reference uses other units than its exact set, or
whose targets do not suit its kind.

### 5. Where a formation's types come from

One function answers the types a challenge is fought with: those given for Basics,
the army for the rest. Arranging, pricing, refusing, fighting and describing a
formation all ask it instead of reading `document['types']`. Refusing an
addition or a removal on an exact set is the one new rule in arranging.

The first proposal of a Basics level is `opens_with`, not the level before.
Neither do Basics formations count as using a type when a version is decided on,
nor feed the first step's proposal, though names may match.

### 6. Given cards that are still locked

Given types are served in the briefing, with rules and sentences, in the shape a
kept fight serves its types. The workshop draws them with the code that draws a
studied unit's cards. The fight does not check them against the vocabulary; a
test does check that they are lawful and within their compute.

### 7. What the eight levels teach

One idea each, in an order that begins with watching:

| | Level | New type | Units | At most | Idea |
|---|---|---|---|---|---|
| 1 | Press Fight | Pawn | one, exact | 20 | a fight plays itself; destroy the flag |
| 2 | Line up | Runner | exact | 45 | where a unit starts decides what it meets |
| 3 | Two together | Line | exact | 75 | the first takes the blow, the second lands one |
| 4 | Guard the flag | Keep | exact | 110 | who carries it, and what stands before it |
| 5 | Hold the way | Wall | roster | 160 | a unit that never moves still shuts a column |
| 6 | Find the way | Scout | roster | 210 | scouting before striking |
| 7 | Out of breath | Lance | roster | 265 | a blow costs energy: strike hard, then rest |
| 8 | Full army | Heavy | roster | 320 | all eight, sixteen units, everything at once |

The points are those of the Workshop steps, so both chapters climb alike. One of
each type comes to 168, and each level's types fit its points with room for more
than one of some. Level 8 opens with sixteen units, as the default deployment
does, against an army of about the same cost.

The types have the statistics of `domain/army.CATALOGUE`, read from there and
not written again. The catalogue's programs are C; the cards given are the stock
doctrines the rule language already offers as rule lists - hunter, explorer,
vanguard and warden - with each type's own numbers. A test holds the two to the
same orders in the fights of this chapter, or records where they differ.

The ideas are settled; the units and squares are found by trying. The chapter is
for beginners, so a level is good when its idea can be seen in the fight, the
opening formation loses for want of that idea, and applying it wins.

Difficulty is measured, so that "harder" is not a matter of opinion. A script
beside `matches/arena.py` fights each level with the same number of formations,
drawn from what the level allows by a fixed seed, and gives the share that win.
The share falls from level to level. As a guide it goes from most of them on
level 1, through about half on level 2, to about one in ten on level 8. Two
hundred formations a level take under half a minute on SQLite at the times
above. The shares are kept beside the levels and the test suite takes them again.

The seed belongs to the measuring. Nothing in a fight is left to chance.

*Instead of*: judging by the opponent's cost alone. A dear army standing in the
wrong place is easy to beat.

### 8. Freeplay's order

A fixed list of names, not the directory's. Screen is left out of it and stays
in `doctrines/`, where `matches/` and its tests use it. Its kept fights stay on
disk, reachable by nothing.

The order begins as Garrison, Advance, Runners, Heavies, Bulwark, Lancers,
Executioner, Fugitive. The reference army of step 8 beats the first five and
loses to the last three; within each group the order is a guess. It is checked
by fighting each with several armies before it is settled.

### 9. What is served

`GET /campaign` keeps `steps`, `doctrines`, `furthest` and `finished` with their
meanings and gains `basics`, in the shape of `steps`; `chapters`, each with its
name, whether it is open and what opens it; and `arrive`, the key of the level a
player is sent to, or null for the map. A fight's answer keeps `opened` and
gains `next`, the key of the level a win leads to. The page uses only the new
ones to go anywhere, so it never adds one to a number.

### 10. The map and the music

Each chapter is a page of the map, with three named buttons above it. A chapter
too tall for its window turns pages within itself, as the map does now. Themes
are chosen by a level's number in its chapter, so `musicOf` asks the campaign
for it instead of reading it out of the address.

## Risks / Trade-offs

- [A beginner is stuck on a level they cannot skip] → the opening formation is
  one idea away from winning, the line and the lesson say which, and a fight can
  be tried again at once and as often as wanted.
- [No eight levels can be found that fall in order] → the levels may change
  places, but for the first, and a level's budget or its opponent can be moved a
  little either way.
- [Step and level numbers are confused] → decision 1, and a test that wins each
  Basics level and finds Workshop as it was.
- [Eight levels before designing anything is long for some] → the first four
  have few units and ask for a move or two each. Whether to let a new account skip can be decided
  after people have played it.
- [A change to the rules makes a level unwinnable, or its opening win] → the
  tests of both fight every level.
- [Somebody had a best on Screen] → it is no longer shown. Nothing is deleted.

## Migration Plan

Nothing is converted. `workshop: true` is added to campaigns begun before, when
first read.

To roll back, install the version before. It ignores the field and Basics'
tallies. An account that never finished Basics finds step 1 open, as it always
was there. A task checks this.
