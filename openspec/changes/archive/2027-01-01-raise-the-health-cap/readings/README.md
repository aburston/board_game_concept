# The readings the health cap is judged on

**The depth meter was retired on 1 January 2027** (`retire-the-depth-meter`). Whatever
this names under `matches/` or `tests/`, and the `depth-meter` specification, is kept at
the same path under
`openspec/changes/archive/2027-01-01-retire-the-depth-meter/as-built/`.

Four readings of the game with health running from 1 to 20, each as the depth meter
wrote it. No game with that rule is committed. What was read is commit `44960a9` with the
three lines of `health-to-20.patch` changed and nothing else: the most health a type may
have, the largest number the card `my health is below` takes, and the range breeding
draws health from. Each `reading.yaml` names that commit and says that there were
changes that are not committed.

| Folder | What it is |
|---|---|
| `usual-1-2-3-4` | The usual size from seeds 1 to 4 |
| `usual-5-6-7-8` | The usual size from seeds 5 to 8 |
| `usual-1-2-3-4-with-7-entered` | Seeds 1 to 4 again, with the seven armies under `../armies` entered |
| `usual-5-6-7-8-with-7-entered` | Seeds 5 to 8 again, with the same seven entered |

Each is set beside the reading of today's rules from the same seeds, which are kept under
`matches/depth/usual-1-2-3-4` and `matches/depth/usual-5-6-7-8`. The bench, the armies
held back, the breeding and the size are the same under both rules. `../proposal.md` says
what the readings found.

## Taking one again

The patch goes on a checkout of the commit, and the meter is run there:

    git worktree add ../health-to-20 44960a9
    git -C ../health-to-20 apply "$PWD/openspec/changes/archive/2027-01-01-raise-the-health-cap/readings/health-to-20.patch"
    cd ../health-to-20
    python matches/depth.py --seeds 1 2 3 4 --out ../reading
    python matches/depth.py --seeds 1 2 3 4 --out ../reading-with-7-entered \
        --enter openspec/changes/raise-the-health-cap/armies/*.yaml

The armies entered are read from the checkout of that commit, where this change had not
been archived, so their path is the one it had then. A reading takes about an hour on
four cores. The same seeds give the same folder. Every fight of the first two readings
was fought again afterwards, to see how it was won, and each had the winner and the turn
its reading gives.

## How the two with armies entered were taken

They were not bred a second time. The same seeds breed the same champions, so a fight
the first reading of those seeds had fought was given the result it had there, and only
the fights of the seven armies were fought: 1,351 and 1,363 of 114,158. Their hundred
champions are the first reading's file for file, and every fight of the first is in the
second with the same result.

One of the seven, `lances-and-post`, is the army the bench keeps as `lances`, so it
stands in those two readings twice, as `bench-lances` and under its own name.
