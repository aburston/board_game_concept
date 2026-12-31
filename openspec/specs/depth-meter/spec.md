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
fresh ones - SHALL fight champions of that run both old and new and every army of the
bench, and the one that does best over all of them SHALL become its next champion. No
bench army SHALL be a new army: those of a first generation SHALL all be fresh. Nothing
of one run SHALL reach another before the round robin.

#### Scenario: Old and new

- **WHEN** a run's twentieth generation is bred
- **THEN** its new armies fight the newest champions and some from the run's first half

#### Scenario: Runs apart

- **WHEN** one run of a reading is bred with another and again without it
- **THEN** its champions are the same

#### Scenario: The bench in every generation

- **WHEN** a run's twentieth generation is bred
- **THEN** each of its new armies fights every army of the bench, once from either seat

#### Scenario: Begun from fresh armies

- **WHEN** a run's first generation is bred
- **THEN** its new armies are all fresh, each fights every army of the bench, and no army of the bench is among them

#### Scenario: No bench

- **WHEN** armies are bred where no army of the bench takes part
- **THEN** the new armies of a run fight champions of that run alone

### Requirement: The Champions Fight A Round Robin

Champions of every run, taken evenly from every band, every army of the bench, every
army held back and every army entered SHALL each fight every other. A band SHALL be the
champions of generation 1, of 2 to 3, of 4 to 7, and so on, each twice as long as the
one before. The figures of a reading SHALL be drawn from these pairings alone.

#### Scenario: Every band is there

- **WHEN** a reading of 63 generations is taken
- **THEN** champions of all six bands of every run are in the round robin

#### Scenario: The bench and the armies held back are there

- **WHEN** a usual reading of the game is taken
- **THEN** its round robin is of its hundred champions, the armies of the bench and the armies held back, and each fights every other from both seats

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

A reading SHALL be decided by its seeds, its sizes, its bench, the armies held back and
the game it measures, and by nothing else: not the number of cores, the order work
finishes in, the clock or the machine. A seed SHALL choose which armies are tried and
nothing within a fight.

#### Scenario: Twice

- **WHEN** a reading is taken twice with the same seeds and sizes
- **THEN** the two readings are the same in every figure, every army and every result

#### Scenario: One core and four

- **WHEN** the same reading is taken on one core and on four
- **THEN** the two are the same

### Requirement: A Reading Says What It Was Taken Under

A reading SHALL state the commit of the game it measured, the board and budget, its
seeds and sizes, the breeding it used, the armies of its bench and those held back, each
by name, and how many fights it fought. One that is written up SHALL be kept with its
armies and results beside the write-up, each army of its bench and each held back among
them as it was fought. A write-up taken under rules that have since changed, or with a
bench or armies held back that have, SHALL say so at its head.

#### Scenario: Reading a write-up

- **WHEN** `matches/RESULTS-DEPTH.md` is opened
- **THEN** its head gives the commit, the board, the budget, the seeds, the sizes and the bench

#### Scenario: Checking a claim

- **WHEN** a write-up says which army was the best all-rounder
- **THEN** that army's file and its results are in the folder kept beside it

#### Scenario: Which bench

- **WHEN** a reading is taken
- **THEN** it names each army of the bench and each army held back that took part in it

#### Scenario: A bench changed since

- **WHEN** a file under `matches/bench/` no longer holds the army a written-up reading fought
- **THEN** the write-up says at its head that it was taken with another bench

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
circular; and a game with levels and styles, both tiers and circular threes. What the
league does with a bench and with armies held back SHALL be measured on the same games.

#### Scenario: All ladder

- **WHEN** the game in which the higher number wins is measured
- **THEN** the tiers found are the most that could be, no three is circular and the mix is one army

#### Scenario: All counters

- **WHEN** rock, paper, scissors is measured
- **THEN** no tier is found, and every three with a winner in each pairing is circular

#### Scenario: Both

- **WHEN** the game of levels and styles is measured
- **THEN** at least one tier is found and at least one three is circular

#### Scenario: A bench on the ladder

- **WHEN** the game in which the higher number wins is measured with a bench of one army that is higher than a fresh one
- **THEN** no run begins from it, the last band has won every pairing with it, and the tiers found are the most that could be

#### Scenario: Held back and out of reach

- **WHEN** the game in which the higher number wins is measured with an army held back that is higher than any that is bred
- **THEN** no run has fought it, the last band has lost every pairing with it, and the reading says that its champions are short of plain play

### Requirement: A Bench Of Plain Armies Is Kept

A bench SHALL be kept under `matches/bench/`: armies written by hand as files, each made
of cards and one the game accepts at the budget a new two-player game is given. Every
bench army the game accepts at the budget of a reading SHALL take part in it, and one it
refuses there SHALL take no part.

#### Scenario: The bench as it is kept

- **WHEN** each file under `matches/bench/` is asked of the game at its default budget
- **THEN** each is accepted, and none has a program written in C

#### Scenario: A budget the bench does not fit

- **WHEN** a reading is taken at 100 points a side
- **THEN** no bench army takes part, and the reading says that none did

### Requirement: The Doctrines The Game Ships Are Held Back

Every doctrine the game ships that is written as an army of its own SHALL fight the
round robin of a reading at whose budget the game accepts it. No run SHALL meet one: it
SHALL be fought by no army while armies are bred, and no run SHALL begin from it.

#### Scenario: In the round robin

- **WHEN** a reading of the game is taken at its default budget
- **THEN** every doctrine the game ships that has units of its own fights every champion, every army of the bench and every other such doctrine

#### Scenario: No run meets one

- **WHEN** the armies of a reading are bred
- **THEN** no fight of the breeding has a doctrine in it

### Requirement: The Bench And The Armies Held Back Stand In No Band

An army of the bench and an army held back SHALL each be listed with its record and its
place among the armies of the round robin. Each SHALL be in no band, and SHALL count
toward no tier and no counter.

#### Scenario: The tiers are the champions'

- **WHEN** the same champions fight a round robin with the bench and the armies held back, and again without them
- **THEN** Tiers and Counters are the same

#### Scenario: Listed

- **WHEN** a reading is printed
- **THEN** each army of the bench and each army held back is given with the pairings it won and lost and its place

### Requirement: A Reading Says How Its Last Band Stands Against Plain Play

The reading SHALL give Bench: the pairings the champions of its last band won and lost
against the armies of the bench, and against the armies held back, in all and for each
such army. Where the last band lost more pairings than it won against either, the
reading SHALL say at its head that its champions are short of plain play, and a write-up
of it SHALL say so at its head.

#### Scenario: Past the bench

- **WHEN** the last band has won 116 and lost 1 of its 120 pairings with the bench, and won 93 and lost 35 of its 144 with the armies held back
- **THEN** the reading gives both, and does not say that its champions are short

#### Scenario: Short of the bench

- **WHEN** the last band has won 38 and lost 64 of its 120 pairings with the bench
- **THEN** the reading says at its head that its champions are short of plain play

#### Scenario: Short of one alone

- **WHEN** the last band has won more pairings than it lost with the bench, and lost more than it won with the armies held back
- **THEN** the reading says at its head that its champions are short of plain play

#### Scenario: Nothing to set it against

- **WHEN** no army of the bench and no army held back took part in a reading
- **THEN** the reading says that there was nothing to set its last band against, and does not say that its champions are short
