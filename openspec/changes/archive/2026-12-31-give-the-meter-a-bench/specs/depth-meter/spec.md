# Spec Delta

## ADDED Requirements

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

## MODIFIED Requirements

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
