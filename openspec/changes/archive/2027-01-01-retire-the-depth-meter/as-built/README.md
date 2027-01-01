# The depth meter as it was built

Everything here is at the path it had in the tree when the meter was retired, at commit
`8d9c76d`: put `as-built/` in front of a path an older record names and that is the file.

| Here | What it is |
|---|---|
| `matches/depth.py` | The meter |
| `matches/bench/` | The five plain armies a reading is set against |
| `matches/depth/` | The two readings the write-up is of, and those the bench was judged on |
| `matches/RESULTS-DEPTH.md`, `RESULTS-BENCH.md`, `RESULTS-SIGHT.md` | What the readings found |
| `tests/` | The meter's tests, and the made-up games it is proven on |
| `openspec/specs/depth-meter/spec.md` | Its specification |
| `what-it-changed.patch` | What the meter changed in five files outside these, the game's `service/campaign.py` among them |

These are for reading. Nothing here is run from where it lies, and no test of the game
reads it. `../proposal.md` says why the meter was retired and how to run it again.
