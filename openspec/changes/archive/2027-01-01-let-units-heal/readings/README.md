# What is kept of the trial of health that comes back

**The depth meter was retired on 1 January 2027** (`retire-the-depth-meter`). Whatever
this names under `matches/` or `tests/`, and the `depth-meter` specification, is kept at
the same path under
`openspec/changes/archive/2027-01-01-retire-the-depth-meter/as-built/`.

The trial was taken in a checkout of commit `bc8aa06` with `regeneration-trial.patch` on
it. No game with the rule is committed, and the checkout was thrown away. `../proposal.md`
says what was tried and what was found. This says what is kept and how each part of it
was taken.

## The patch

It changes four files of the checkout: the board, the unit, the turn and the meter. What
it adds is read from the environment when the game is loaded, and with none of these set
the game is today's.

| Set | What it does |
|---|---|
| `REGEN=n` | A unit below the health of its type gets n of it back at the end of a turn, when `REGEN_WHEN` allows |
| `REGEN_WHEN=rest` | The default. The unit planned no step that turn and was in no exchange of blows, as the one that struck or the one struck |
| `REGEN_WHEN=calm` | The unit was in no exchange of blows that turn. It may have stepped |
| `REGEN_WALLS=0` | A unit of a type with no energy, as a wall is, gets nothing back. It does by default |
| `ATTACK_CAP=n` | The most attack a type may have, where today's is 10. The meter draws attack no higher, and an army of the bench or of the doctrines has its attack cut to it |
| `TURN_CAP=n` | The most turns a fight is resolved for, where today's is 500 |

Every fight of the trial was fought with `TURN_CAP=100`, with the rule and without it.
`../proposal.md` says why and what it costs. Run with none of them set, the patched
checkout writes the same small reading as the game of the repository, file for file but
for the two lines that name the commit.

## What is kept

| Here | What it is |
|---|---|
| `regeneration-trial.patch` | What the trial changed of commit `bc8aa06` |
| `bred/regeneration/usual-1-2` | Armies bred with `REGEN=1`: two runs of the usual length, from seeds 1 and 2, as the meter wrote them |
| `bred/attack-5/usual-1-2` | Armies bred with `ATTACK_CAP=5` and no regeneration, from the same seeds |
| `bred/attack-5-and-regeneration/usual-1-2` | Armies bred with `ATTACK_CAP=5` and `REGEN=1`, from the same seeds |
| `fought-again/today-1-2-3-4-with-regeneration` | The round robin of today's kept reading of seeds 1 to 4, `matches/depth/usual-1-2-3-4`, fought again by the same armies with `REGEN=1` |
| `fought-again/regeneration-without-it` | The round robin of the armies bred with regeneration, fought again without it |
| `fought-again/attack-5-with-regeneration` | The round robin of the armies bred with attack capped at 5, fought again with `REGEN=1` |
| `fought-again/attack-5-and-regeneration-without-it` | The round robin of the armies bred with both, fought again with the cap alone |
| `today/usual-1-2-3-4-to-turn-100` | Today's kept reading of seeds 1 to 4 with every fight read as stopped at turn 100. Only the `reading.yaml` is kept: the armies and fights are those of `matches/depth/usual-1-2-3-4` |
| `today/usual-1-2-to-turn-100` | The part of that reading that is runs 1 and 2, with the bench and the armies held back, as a reading of its own |
| `today/pairs` | The same for each pair of runs of today's three kept readings, of seeds 1 to 4, 5 to 8 and 9 to 12. Only the `reading.yaml` of each is kept |
| `armies` | The armies written by hand, and their programs |
| `tools` | What took the readings and read them |
| `said` | What the tools printed |

A folder under `fought-again` holds the `reading.yaml` and the `results.csv` of the round
robin. Its armies are those of the reading that was fought again. Every `reading.yaml`
names commit `bc8aa06` and says that there were changes that are not committed. None says
which rule it was taken under: the folder it is in does.

The third kept reading of today's game, of seeds 9 to 12, is under
`openspec/changes/archive/2027-01-01-let-units-see/readings/today`.

### The armies written by hand

They come in pairs that differ in one thing, so that what the one thing is worth can be
read off: the chargers and the raiders, and the standing guards and the relief.

| Army | What it is |
|---|---|
| `chargers.yaml` | A Keep 1/5/5/2 that holds the flag behind three walls, and eight Raiders 5/10/14/4 across the front row. A Raider walks at the enemy flag and rests only for the energy of a step and a blow. It never leaves a fight. 307 points |
| `raiders.yaml` | The same army. A Raider whose health is below 6 leaves: it steps away from an enemy within two squares, rests until it is whole, and comes again. It does not leave an enemy its next blow destroys |
| `grid/raider-H-W.yaml` | The raiders with other numbers: they leave below H health and come again at W. `raider-6-10` is `raiders.yaml` |
| `grid/pauser-H-W.yaml` | The same, but they do not step away: below H they stop pressing and rest where they stand until they have W |
| `standing.yaml` | A Keep that orders five Lances 5/8/14/7 to the enemy flag, and three Guards 5/8/14/3 in front of it that hold the squares they began on. 293 points |
| `relief.yaml` | The same army. A Guard whose health is below 5 steps back a square when the square is free, rests there until it has 8, and steps forward again |

A type is given as its attack, health, energy and compute.

### What the tools printed

| In `said` | What it is |
|---|---|
| `check.txt` | `check.py` under four settings: the health of four units turn by turn, which shows the patch doing what it says |
| `sample-to-turn-500.txt` | 400 fights of today's champions resolved for 500 turns, without regeneration and with it, and how many had a winner after turn 100 |
| `judge.txt` | The figures of the three readings that were bred and the four that were fought again, each beside today's from the same seeds, and the two marks |
| `about.txt` | Each round robin that was fought again beside the one it was: fights that ended otherwise, and who gained |
| `by-attack.txt` | Today's champions under regeneration, by how hard the army strikes |
| `units.txt` | What the last band of each bred reading is made of, beside today's |
| `retreats.txt` | Which armies of each bred reading carry a card that reads health |
| `turns.txt` | How long the fights of each round robin are |
| `climbs.txt` | The climb of each pair of runs of today's game, and of the three bred readings |
| `cross.txt` | Last bands against each other, each pair under both rules |
| `strip.txt` | The armies with a card that reads health, fought again with the card taken out |
| `against-todays-field.txt` | The armies written by hand against the 111 armies of `matches/depth/usual-1-2-3-4`, without regeneration, with it, and with regeneration that a step does not stop |
| `against-the-field-bred-with-regeneration.txt` | The four first written against the 61 armies of `bred/regeneration/usual-1-2` |
| `against-the-fields-bred-with-attack-5.txt` | The armies written by hand against the 61 armies of each reading bred with attack capped at 5, without regeneration and with it |

## Taking one again

The patch goes on a checkout of the commit, and everything is run there. A tool takes
the checkout as its first argument, and the rule from the environment.

    git worktree add ../heal bc8aa06
    H="$PWD/openspec/changes/archive/2027-01-01-let-units-heal/readings"
    A="$PWD/openspec/changes/archive"
    D="$A/2027-01-01-retire-the-depth-meter/as-built/matches/depth"
    git -C ../heal apply "$H/regeneration-trial.patch"
    cd ../heal
    export TURN_CAP=100

The three readings that were bred. Each takes about 25 minutes on four cores, and the
same seeds give the same folder:

    REGEN=1 python matches/depth.py --seeds 1 2 --out ../regeneration
    ATTACK_CAP=5 python matches/depth.py --seeds 1 2 --out ../attack-5
    ATTACK_CAP=5 REGEN=1 python matches/depth.py --seeds 1 2 \
        --out ../attack-5-and-regeneration

They were taken through `tools/trial.py`, which runs the meter unchanged and keeps every
fight it fights beside the reading.

A round robin fought again by the same armies under another rule, and what changed:

    REGEN=1 python $H/tools/robin.py . $D/usual-1-2-3-4 ../today-with-regeneration
    CAP=100 python $H/tools/about.py $D/usual-1-2-3-4 ../today-with-regeneration
    CAP=100 python $H/tools/by_attack.py $D/usual-1-2-3-4 ../today-with-regeneration
    ATTACK_CAP=5 python $H/tools/robin.py . \
        $H/bred/attack-5-and-regeneration/usual-1-2 ../without-it

Last bands against each other, the cards that read health taken out, and armies that
were in no reading against every army of one:

    REGEN=1 python $H/tools/cross.py . $H/bred/regeneration/usual-1-2 $D/usual-1-2-3-4
    REGEN=1 ONLY=all python $H/tools/strip.py . $H/bred/regeneration/usual-1-2
    REGEN=1 python $H/tools/versus.py . $D/usual-1-2-3-4 \
        $H/armies/chargers.yaml $H/armies/grid/*.yaml

A fight under the cap is asked for with `ATTACK_CAP=5` as well, and one without
regeneration with `REGEN` left out.

What reads the folders and fights nothing: `judge.py`, `units.py`, `retreats.py`,
`turns.py` and `climbs.py`, each given the folders of readings. Today's readings as they
stand at turn 100 are written by `subset.py`, from the fights the kept readings hold:

    CAP=100 python $H/tools/subset.py . $D/usual-1-2-3-4 ../today-1-2 1 2

Given every run of a reading it writes the whole of it, and given two it writes those
two as a reading of their own, with the bench and the armies held back.

`check.py` shows the patch at work, `trace.py` one fight turn by turn, `refusals.py`
whether an army is fielded, and `sample.py` some fights of a round robin fought again.
`sample.py` was run with `TURN_CAP` left out, so that a fight was resolved for 500 turns.
None of the tools is part of the game.
