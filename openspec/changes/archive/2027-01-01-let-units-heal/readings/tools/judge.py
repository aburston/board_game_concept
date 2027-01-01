"""What the figures of readings say, each beside today's reading of the
same seeds with every fight stopped at turn 100, as the trial's were.

    python judge.py <reading folder> ...

Nothing is fought. Today's readings are the ones kept under `../today`.
The two marks the trial set are said of each: fights with a winner, at
least 80 in 100, and pairings that change with the seat, fewer than 1 in
100.

It is kept beside the readings it was run on and is no part of the game.
"""
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent.parent
TODAY = {'1-2-3-4': HERE / 'today' / 'usual-1-2-3-4-to-turn-100',
         '1-2': HERE / 'today' / 'usual-1-2-to-turn-100'}


def share(part, whole):
    return f'{100 * part / whole:.1f}' if whole else '-'


def read(folder):
    folder = Path(folder)
    told = yaml.safe_load(
        (folder / 'reading.yaml').read_text(encoding='utf-8'))
    tiers = told['tiers']
    rows = tiers['every band against every earlier']
    won = sum(row['won'] for row in rows)
    lost = sum(row['lost'] for row in rows)
    last = told['counters']['the last band']
    every = told['counters']['all champions']
    fair, decided = told['fair'], told['decided']
    plain = told['bench']['the last band']
    bench = plain['against the bench']
    held = plain['against the armies held back']
    best = told['best']
    return {
        'name': f'{folder.parent.name}/{folder.name}',
        'seeds': '-'.join(str(seed) for seed in told['seeds']),
        'armies': told['armies'],
        'decided': 100 * decided['had a winner'] / decided['fights'],
        'seat': 100 * fair['changed with the seat'] / fair['pairings'],
        'rows': [
            ('tiers found',
             f"{tiers['found']}, the ladder {tiers['ladder']}"),
            ('climb, later over earlier',
             f'{share(won, won + lost)} ({won}-{lost})'),
            ('counters, the last band',
             f"{share(last['circular'], last['threes'])} "
             f"({last['circular']} of {last['threes']})"),
            ('counters, all champions',
             share(every['circular'], every['threes'])),
            ('changed with the seat',
             f"{100 * fair['changed with the seat'] / fair['pairings']:.2f}"
             f" ({fair['changed with the seat']} of {fair['pairings']})"),
            ('fights with a winner',
             f"{share(decided['had a winner'], decided['fights'])} "
             f"({decided['had a winner']} of {decided['fights']})"),
            ('the mix',
             f"{told['mix']['holding two parts in a hundred']} armies, "
             f"the largest {100 * told['mix']['largest']:.1f}"),
            ('best', f"{best['name']} {best['won']}-{best['lost']} "
                     f"of {best['of']}"),
            ('the last band against the bench',
             f"{bench['won']}-{bench['lost']} of {bench['pairings']}"),
            ('against the armies held back',
             f"{held['won']}-{held['lost']} of {held['pairings']}"),
        ]}


def main(folders):
    for folder in folders:
        one = read(folder)
        today = read(TODAY[one['seeds']])
        print(f"== {one['name']}, {one['armies']} armies, beside today's "
              f"from seeds {one['seeds']}")
        for (label, mine), (_label, theirs) in zip(one['rows'],
                                                   today['rows']):
            print(f'   {label:<32} {mine:<34} today {theirs}')
        print('   the marks: fights with a winner '
              f"{'kept' if one['decided'] >= 80 else 'MISSED'}, the seat "
              f"{'kept' if one['seat'] < 1 else 'MISSED'}")


if __name__ == '__main__':
    main(sys.argv[1:])
