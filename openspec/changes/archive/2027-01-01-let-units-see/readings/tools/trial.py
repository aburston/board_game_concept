#!/usr/bin/env python3
"""Take a reading with a game's own meter, keeping every fight it fights.

    FIGHTS=<file> [REPLAY=1] python trial.py <game root> <what depth.py takes>

What is run is the `main` of `<game root>/matches/depth.py`, unchanged but
for one thing: each fight the meter asks for is written to FIGHTS with its
result, a line a fight.

Without REPLAY every fight is fought, as the meter alone would fight it,
and a fight met twice that did not end the same way twice is written to
`<FIGHTS>.differ`. With REPLAY a fight that FIGHTS already holds is not
fought again: its result is the one kept. A fight is two armies, each in
its seat, at a budget, and the game decides it with no chance in it, so
the reading is the one the meter alone would have taken. That is what lets
a reading be taken again with armies entered without breeding its champions
a second time, and lets one that was cut short go on from where it stopped.

It is kept beside the readings it was run on and is no part of the game.
"""

import hashlib
import json
import os
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None
if ROOT is not None:
    sys.path.insert(0, str(ROOT / 'matches'))
    import depth  # noqa: E402

STORE = os.environ.get('FIGHTS')
REPLAY = bool(os.environ.get('REPLAY'))
KNOWN = {}
COUNTS = {'asked': 0, 'fought': 0, 'replayed': 0, 'differ': 0}


def key_of(budget, pair):
    first, second = pair
    return hashlib.sha256(json.dumps(
        [budget, first, second], sort_keys=True,
        separators=(',', ':')).encode('utf-8')).hexdigest()


def load():
    if STORE and os.path.exists(STORE):
        with open(STORE, encoding='utf-8') as file:
            for line in file:
                line = line.strip()
                if not line:
                    continue
                try:
                    held = json.loads(line)
                except ValueError:
                    continue            # a line cut short when it stopped
                KNOWN[held['k']] = tuple(held['r'])


def keep(new):
    if STORE and new:
        with open(STORE, 'a', encoding='utf-8') as file:
            for key, result in new:
                file.write(json.dumps({'k': key, 'r': list(result)}) + '\n')
            file.flush()
            os.fsync(file.fileno())


def patched(original):
    def call(self, pairs):
        pairs = list(pairs)
        keys = [key_of(self.game.budget, pair) for pair in pairs]
        COUNTS['asked'] += len(pairs)
        if not REPLAY:
            results = [tuple(result) for result in original(self, pairs)]
            COUNTS['fought'] += len(pairs)
            new = []
            for key, result in zip(keys, results):
                if key in KNOWN:
                    if KNOWN[key] != result:
                        COUNTS['differ'] += 1
                        with open(STORE + '.differ', 'a',
                                  encoding='utf-8') as file:
                            file.write(json.dumps({
                                'k': key, 'was': list(KNOWN[key]),
                                'now': list(result)}) + '\n')
                else:
                    KNOWN[key] = result
                    new.append((key, result))
            keep(new)
            return results
        todo = {}
        for key, pair in zip(keys, pairs):
            if key not in KNOWN:
                todo.setdefault(key, pair)
        if todo:
            results = [tuple(result)
                       for result in original(self, list(todo.values()))]
            new = list(zip(todo, results))
            KNOWN.update(new)
            keep(new)
        COUNTS['fought'] += len(todo)
        COUNTS['replayed'] += len(pairs) - len(todo)
        # the meter counts the fights of a reading by what it asked for
        self.fought += len(pairs) - len(todo)
        return [KNOWN[key] for key in keys]
    return call


if __name__ == '__main__':
    if ROOT is None or not STORE:
        sys.exit(__doc__)
    load()
    held = len(KNOWN)
    depth.Fights.__call__ = patched(depth.Fights.__call__)
    code = depth.main(sys.argv[2:])
    print(f'trial: {"replay" if REPLAY else "record only"}; held at the '
          f'start {held}; asked {COUNTS["asked"]}, fought '
          f'{COUNTS["fought"]}, replayed {COUNTS["replayed"]}, differing '
          f'{COUNTS["differ"]}; held at the end {len(KNOWN)}',
          file=sys.stderr, flush=True)
    sys.exit(code)
