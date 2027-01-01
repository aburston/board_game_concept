# Tasks

Closed on 1 January 2027, and not adopted. What is ticked was done, and the rule it built
was taken out of the game again when the change was closed: it is kept as
`readings/sight-as-built.patch`. What is not ticked was not done. The interface, the
campaign and the documents (5.1, 5.2, 5.5 to 5.7, 6 and 8) were for a sight that was
kept. Of the readings (7.2 and 7.3), those at the usual size were taken, from more sets
of seeds than the tasks name, and none at the long size: `matches/RESULTS-SIGHT.md` says
what was read in their place and why.

## 1. A type that sees

- [x] 1.1 Give `UnitType` in `domain/unit.py` a `sight` from 0 to 3, kept as `type_sight` and 0 where none is given; verify that 0 to 3 are accepted, that 4 and a sight below 0 are refused, and that a type made with none has none
- [x] 1.2 Add `SIGHT_PRICE = (0, 4, 12, 24)` and count it in `UnitType.cost`; verify the costs of the scenarios of `point-budget`, that a type with no sight costs what it cost, and that a deployment over budget by its sight alone is refused
- [x] 1.3 Take `sight` in `AddType` in `service/commands.py`, defaulted as compute is, and carry it wherever a type is made from a command, a draft, a player file or a level's file; verify that each of them read without a sight makes a type with none
- [x] 1.4 Keep `sight` with a type's definition and with a met design in both stores, written only where it is above 0; verify that a game with a type that sees reads the same from either store after loading, and that a game stored before this change opens and stores what it stored
- [x] 1.5 Verify, for each kind of type that sees, that it is created and is what `unit-sight` says: a scout, a wall and a turret that see, a watch post and a sentry

## 2. Seeing

- [x] 2.1 Have `ArmyMap.observe` in `domain/army_map.py` write, after what was met and what is stood on, every square within the sight of each standing friendly unit: an enemy standing there with this turn, and a square with none as known empty with any enemy remembered there dropped; verify the scenarios of "A Unit Sees The Squares Within Its Sight" and "What Is Seen Goes On The Army's Map", at the edge of the board and with a unit between
- [x] 2.2 Keep on the map the enemy types its army has met, for an army that fields a unit that sees, and write a sighting with its type's attack and health only where the type is among them; verify the scenarios of "Seeing Tells Where And Fighting Tells What", among them a type met and seen on the same turn
- [x] 2.3 Write what the map has met to its record only where there is some, and read a record with none; verify that the record of every turn of every shipped level's solution is, byte for byte, what it was before this change
- [x] 2.4 Verify that seeing costs no energy and no ticks, that a sleeper sees and is not woken by it, that a unit destroyed in a turn sees nothing in it, and that a watch post feeds the map and reads nothing
- [x] 2.5 Verify that nothing that is seen is in a unit's contacts, in a turn's contacts, in a seat's listed units or types, or in what the owner of the unit that was seen is given
- [x] 2.6 Leave out of `state_record` in `service/turn.py` the stamp of a known-empty square within a standing friendly unit's sight, and the turn of an enemy within it; verify that a game in which nothing moves, with a watch post that sees an enemy, is ended as having been here before on the turn the same game with no watch post is
- [x] 2.7 Extend `tests/test_determinism.py` with boards that hold units that see; verify one answer for every ordering of their units, and that nothing under `domain/` reaches for anything that varies between runs

## 3. The sentry

- [x] 3.1 In `Board._think` in `domain/board.py`, do not take a move from a unit whose type has sight, an attack and compute, and say in its trace that the order was dropped and why; verify that a sentry ordered to move is where it was, has paid for its thinking and no fare, and that its trace says so
- [x] 3.2 Verify that a sentry strikes back at what contests its square, says and hears messages, sleeps and rests, and that the same type with no sight moves as it is ordered
- [x] 3.3 Verify over a thousand resolved games with armies drawn at random that no unit of a type with sight landed a blow on a square it stepped onto
- [x] 3.4 In `domain/rule_program.py`, write each action that steps as one that cannot be carried out where the type is a sentry; verify that such a rule passes on to the one below, that an order on the same type is given, and that the C and the price of every type with no sight are what they were
- [x] 3.5 Say of each rule of a sentry whose action steps that it never acts on this type, where rules that never act are said; verify it for a sentry, and that nothing is said of the same list on a type that moves or of any shipped solution, given unit or stock doctrine

## 4. What reads the map

- [x] 4.1 Verify with a program in C that `map`, `enemy_at` and `nearest_enemy` answer for an enemy that was seen as the scenarios of `unit-sight` say, and that `enemy_at` answers -1 -1 for one of a type not met
- [x] 4.2 Verify with rule lists that an enemy within so many squares, the enemy near my flag, a step towards and away from the nearest enemy, and the order to meet the nearest each answer an enemy that was seen and never met
- [x] 4.3 Verify the alarm: a headquarters that sees two steps, with the card of Command 7 first, gives the order on the turn after an enemy that has met nothing ends two steps from it, and the same headquarters with no sight gives it only after a meeting

## 5. What a player is shown

- [ ] 5.1 Give a turn's units `type_sight` where it is above 0, and a met design its sight in `service/turn.py` and `service/replay.py`; verify that a watch post just fought is disclosed with its sight and without its compute or program, and that a watch post never met is told of nowhere
- [ ] 5.2 Verify that the board as an army knew it, and each turn of a hardcore fight, hold a mark for an enemy seen and no unit, with its attack and health only where the type had been met; extend the test that reads every answer of a hardcore level so that it holds nothing that was neither met nor seen
- [x] 5.3 Take a sight after the compute in `add type` in `cli/grammar.py` and `cli/parser.py`, and list it with the cost that counts it in `cli/render.py`; verify the scenarios of `player-client`, and that every existing script of commands reads as it did
- [x] 5.4 Take and answer `sight` wherever `http/app.py` and `http/views.py` take and answer a type's statistics, and count it in the cost they give; verify over the served interface that a type with sight is made, listed and priced, and that a request with no sight makes a type with none
- [ ] 5.5 Add a row of blocks for sight to the workshop and the armoury in `workshop.js`, `armoury.js` and `blocks.js`, with its figure, its cost and a sentence saying what the type gives up; verify by a browser walk the scenarios of "Sight Is Set And Shown With The Statistics", from the keyboard and with what is read to a reader
- [ ] 5.6 Draw in `board.js` and `turns.js` the mark of an enemy seen, as an unknown unit where its design is not known, told apart by shape, and mark on the whole board the squares a chosen unit sees; add the sprite and its SVG under `art/`; verify by a browser walk the scenarios of "What An Army Sees Is Drawn", in a replay and in a hardcore fight
- [ ] 5.7 Show an opposing type's sight with its attack, health and energy in a briefing and for a chosen opposing unit in `level.js`; verify it in an ordinary save, and that a hardcore save is told nothing of it before it is met

## 6. The campaign

- [ ] 6.1 Have level 7 of Command bring sight in `service/campaign.py`, as an entry of its own kind among what the level brings, with words and an icon; verify that its briefing names it with the cards it brings
- [ ] 6.2 Refuse a campaign type given sight until its account may fight that level, saying which level brings it, and do not offer sight in the workshop until then; verify before the level, at it, and at an earlier level afterwards
- [ ] 6.3 Read a `sight` on an opposing type in a level's file; verify that no opposing type of a shipped level has one, and that every shipped solution wins its level in as many turns and ticks as it did
- [ ] 6.4 Add a sentence on sight to the lesson of `src/board_game_concept/campaign/command/7.yaml`, leaving its opponent, formation, targets and solution as they are; verify that the level is proven as it was
- [ ] 6.5 Run `matches/variety.py`, where `check-no-one-plan-wins` has been built, and verify that no figure of any level has changed

## 7. Whether it is kept

- [x] 7.1 Make the armies `matches/depth.py` breeds reach a scout that sees, a watch post and a sentry at every sight, and have a reading give the champions that see, the points they spent on sight and the share of the mix that sees; verify the scenarios of `depth-meter`
- [ ] 7.2 Take a Usual and a Long reading on this change, on the seeds of the first reading in `matches/RESULTS-DEPTH.md`
- [ ] 7.3 Take the same two readings on a branch with the sentry's dropped order taken out, and on one with every type read as seeing two steps for nothing; do not merge either
- [x] 7.4 If every army of the mix sees, or none does, take the readings of 7.2 again with the price at half and at double
- [x] 7.5 Write the readings side by side in `matches/RESULTS-SIGHT.md`: tiers, counters, the best all-rounder and what the mix holds, under each rule, with the commit of each; say which rule is kept by the table of the proposal, and if one of the plainer rules read deeper, say so beside it
- [x] 7.6 If sight is not kept, close this change with the readings kept and the branch not merged; if it is kept at another price, change `SIGHT_PRICE` and the scenarios of `point-budget` that name it, and verify the suite again

## 8. Documents

- [ ] 8.1 Say in `GAME_RULES.md` what sight is, what a type that sees gives up and what seeing tells, in R2, R6 and R9, and change the line that says nothing is sensed at a distance; verify each figure against the code
- [ ] 8.2 Say in `PROGRAMMING_GUIDE.md` and `RULE_LANGUAGE.md` that the map, its words and the cards about known enemies answer for what is seen, and that a step does nothing on a sentry; rewrite the head of `domain/army_map.py`
- [ ] 8.3 Add sight to `README.md` where a type's statistics and the commands that set them are described
- [ ] 8.4 Put notices at the head of `matches/RESULTS-DEPTH.md` and `matches/RESULTS-VARIETY.md`, where they exist, that they were taken before there was sight
- [ ] 8.5 Add the new and changed requirements to `SPEC_COVERAGE.md` with the test each names, and verify that each exists
- [ ] 8.6 Run the whole suite on both backends and verify that it passes
