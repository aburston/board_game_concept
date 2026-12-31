# depth-meter Specification

## Purpose

How deep the game is, measured the same way every time: armies bred against each other
at equal points, the fights between them, the figures a reading gives, and what makes a
reading one that can be trusted and set beside another.

## Requirements

### Requirement: A Reading Is Taken By One Command On The Game's Defaults

A reading SHALL be taken by `python matches/depth.py`, on the board and with the budget
a new two-player game is given, the same budget for both armies of every fight. It SHALL
change no rule, level, save or file of the game.

#### Scenario: Taking one

- **WHEN** `python matches/depth.py` is run with no arguments
- **THEN** armies are bred and fought on the default board at the default budget a side, and a reading is printed

#### Scenario: The game is left as it was

- **WHEN** a reading has been taken
- **THEN** no file under `src/` has changed and no game or campaign has been added to any store of the game's

### Requirement: An Army Of A Reading Is One The Game Accepts

Every army bred or entered SHALL be one a player could field: within the budget, its
units in its own half, one of them carrying the flag, each type within the ranges the
game allows, and each program one the game accepts and that fits its type's compute. An
army the game refuses SHALL be fought by nobody.

#### Scenario: A change that costs too much

- **WHEN** a changed copy of an army would cost more than the budget
- **THEN** it is not fought as it is, and what is fought is within the budget

#### Scenario: An entrant the game refuses

- **WHEN** an army is entered whose flag is on no unit
- **THEN** the reading is not taken, and the refusal is the game's own

### Requirement: Breeding Reaches Every Kind Of Army The Cards Allow

The armies bred SHALL be made of cards. Between them they SHALL be able to differ in the
number of types, each type's statistics and cards, the number of units, the square each
stands on and which carries the flag. Every card of the vocabulary, a type that does not
think and a flag on a unit that fights SHALL each be within reach.

#### Scenario: Fresh armies

- **WHEN** a thousand fresh armies are drawn
- **THEN** among them are armies of one type and of several, with and without a headquarters, with a wall, and with the flag on a unit that gives no orders

#### Scenario: Changed armies

- **WHEN** one army is changed a thousand times over
- **THEN** every card of the vocabulary has been held by some type of it

### Requirement: A Fight Is The Game's

A fight between two armies SHALL be resolved by the game's own rules, by the calls a
campaign fight is resolved with. The meter SHALL decide no result. Any army of a reading
SHALL be able to be written out as a doctrine with its programs, and the same two armies
played through the real roles SHALL end as the reading says.

#### Scenario: Through the roles

- **WHEN** two bred armies are written out as doctrines and played by `matches/arena.py`
- **THEN** the game ends with the winner and on the turn the reading gave that fight

#### Scenario: A fight with no winner

- **WHEN** a fight is drawn, or stops undecided
- **THEN** it is counted as having no winner, and neither army is given it

### Requirement: Every Pairing Is Fought From Both Seats

Two armies SHALL meet twice, each once in either seat. A pairing SHALL be won by an army
that wins both fights, or wins one where the other has no winner, and SHALL otherwise
have no winner. The reading SHALL give, as Fair, how many pairings' two fights ended
differently, and as Decided, how many fights had a winner.

#### Scenario: The same from either seat

- **WHEN** one army wins both fights of a pairing
- **THEN** it has won the pairing, and the pairing is not counted as changing with the seat

#### Scenario: Each wins from one seat

- **WHEN** each army wins the fight it fought from the same seat
- **THEN** the pairing has no winner, and is counted as changing with the seat

### Requirement: Armies Are Bred In Runs That Never Meet

A reading SHALL breed its armies in at least two runs, each from its own seed. In each
generation of a run, new armies - changed copies of that run's recent champions, and
fresh ones - SHALL fight champions of that run both old and new, and the one that does
best SHALL become its next champion. Nothing of one run SHALL reach another before the
round robin.

#### Scenario: Old and new

- **WHEN** a run's twentieth generation is bred
- **THEN** its new armies fight the newest champions and some from the run's first half

#### Scenario: Runs apart

- **WHEN** one run of a reading is bred with another and again without it
- **THEN** its champions are the same

### Requirement: The Champions Fight A Round Robin

Champions of every run, taken evenly from every band, and every army entered SHALL each
fight every other. A band SHALL be the champions of generation 1, of 2 to 3, of 4 to 7,
and so on, each twice as long as the one before. The figures of a reading SHALL be drawn
from these pairings alone.

#### Scenario: Every band is there

- **WHEN** a reading of 63 generations is taken
- **THEN** champions of all six bands of every run are in the round robin

### Requirement: Depth Is Counted In Tiers Against Runs Never Met

The reading SHALL give Tiers. Counting from the first band, the next tier SHALL be the
first later band whose armies win at least twice as often as they lose against the
armies of the tier below, counting only pairings between different runs, and only where
at least twenty such pairings have a winner. The reading SHALL give the tiers found, the
most it could have found, and the pairings won and lost for every pair of bands.

#### Scenario: A game that climbs

- **WHEN** the armies of each band beat those of the band before in nine pairings of ten
- **THEN** every band after the first is a tier

#### Scenario: A slope too gentle for a doubling

- **WHEN** each band wins 58 in 100 against the band before and 70 in 100 against the one before that
- **THEN** every second band is a tier

#### Scenario: Too few to say

- **WHEN** a band has won all of its nine decided pairings against the tier below
- **THEN** it is not a tier, and the reading says there were too few

#### Scenario: Its own run does not count

- **WHEN** a band beats the earlier champions of its own run and loses to those of the others
- **THEN** it is not a tier

### Requirement: Counters Are Counted

The reading SHALL give Counters: of the threes of armies in which every pairing has a
winner, how many beat each other in a circle. It SHALL give this for all the champions
and again for those of the last band alone.

#### Scenario: Rock, paper, scissors

- **WHEN** three armies each beat one of the others and lose to the other
- **THEN** that three is circular

#### Scenario: A three with a pairing nobody won

- **WHEN** two of three armies have no winner between them
- **THEN** that three is not counted either way

### Requirement: The Best All-Rounder And The Mix Are Given

The reading SHALL name the army with the best record of the round robin, with the
pairings it won and lost. It SHALL give a mix of armies, each with a share, that no army
of the round robin wins against more often than it loses, and say how many armies hold
at least two parts in a hundred of it and the largest share.

#### Scenario: One army beats all

- **WHEN** one army wins every pairing
- **THEN** it is the best all-rounder, and the mix is that army alone

#### Scenario: Three that beat each other

- **WHEN** the round robin is three armies in a circle
- **THEN** the mix holds all three, about a third each

### Requirement: The Same Seeds Give The Same Reading

A reading SHALL be decided by its seeds, its sizes and the game it measures, and by
nothing else: not the number of cores, the order work finishes in, the clock or the
machine. A seed SHALL choose which armies are tried and nothing within a fight.

#### Scenario: Twice

- **WHEN** a reading is taken twice with the same seeds and sizes
- **THEN** the two readings are the same in every figure, every army and every result

#### Scenario: One core and four

- **WHEN** the same reading is taken on one core and on four
- **THEN** the two are the same

### Requirement: A Reading Says What It Was Taken Under

A reading SHALL state the commit of the game it measured, the board and budget, its
seeds and sizes, the breeding it used, and how many fights it fought. One that is
written up SHALL be kept with its armies and results beside the write-up, and a write-up
taken under rules that have since changed SHALL say so at its head.

#### Scenario: Reading a write-up

- **WHEN** `matches/RESULTS-DEPTH.md` is opened
- **THEN** its head gives the commit, the board, the budget, the seeds and the sizes

#### Scenario: Checking a claim

- **WHEN** a write-up says which army was the best all-rounder
- **THEN** that army's file and its results are in the folder kept beside it

### Requirement: Armies Are Written As Files And May Be Entered

Every champion of the round robin SHALL be written as a file in the form a level's
reference army is written in. An army given to the command as such a file, in cards or
with programs in C, SHALL be entered in the round robin and listed with its record and
its place among the champions. An army entered SHALL be in no band and count toward no
tier.

#### Scenario: Entering a champion again

- **WHEN** a champion's file from one reading is entered in another
- **THEN** it fights as it did, and is listed with its record

#### Scenario: A person's army

- **WHEN** an army with programs written in C is entered
- **THEN** it is placed among the champions, and the tiers are what they would be without it

### Requirement: The Meter Is Proven On Games Whose Depth Is Known

The league and its figures SHALL be measured by the system's own tests on made-up games
of known depth, and SHALL read each as it is: where the higher number wins, a tier at
every band and no circular three; rock, paper, scissors, no tier and every decided three
circular; and a game with levels and styles, both tiers and circular threes.

#### Scenario: All ladder

- **WHEN** the game in which the higher number wins is measured
- **THEN** the tiers found are the most that could be, no three is circular and the mix is one army

#### Scenario: All counters

- **WHEN** rock, paper, scissors is measured
- **THEN** no tier is found, and every three with a winner in each pairing is circular

#### Scenario: Both

- **WHEN** the game of levels and styles is measured
- **THEN** at least one tier is found and at least one three is circular
