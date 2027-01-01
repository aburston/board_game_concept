"""Records what the Python game answers, for the Blood one to be held to.

    python blood/record.py fights 40 > blood/testdata/fights.jsonl

It goes when the Python does; what it recorded stays.
"""

import glob
import json
import pathlib
import random
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 'tests')]

from board_game_concept.domain import Board, Player, UnitType, army  # noqa: E402
from board_game_concept.domain.program import ProgramError  # noqa: E402
from board_game_concept.service import turn_feed  # noqa: E402
from board_game_concept.service.turn import contacts_on  # noqa: E402
from board_game_concept.storage.serialise import units_document  # noqa: E402
import program_maker  # noqa: E402


def written(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':'))


def programs():
    """The C the game itself has."""
    found = [pathlib.Path(name).read_text(encoding='utf-8') for name in sorted(
        glob.glob(str(ROOT / 'src/board_game_concept/campaign/*/programs/*.c')))]
    return found + [each['program'] for each in army.types().values()
                    if each.get('program')]


RADIO = '''#include <unit.h>
int heard;
int main(void) {{
    struct msg m = recv();
    if (m.ok) heard = heard + m.a;
    say("{to}", me(), turn(), heard);
    if (turn() % {every} == 0) sleep({nap});
    move({way});
}}
'''


def design(draw, name, stock):
    """A type made up, with a program of the game's, a made-up one or none."""
    while True:
        kind = draw.random()
        if kind < .6:
            source = draw.choice(stock)
        elif kind < .75:
            source = program_maker.valid(draw.randrange(10 ** 6))
        elif kind < .9:
            source = RADIO.format(to=draw.choice(('all', 'u1', 'u2', 'nobody')),
                                  every=draw.randint(2, 5), nap=draw.randint(1, 9),
                                  way=draw.choice(('1 + turn() % 4', 'NORTH', 'SOUTH',
                                                   '1 + (me() + turn()) % 4')))
        else:
            source = None
        energy = draw.choice((3, 5, 10, 20, 100)) if source else draw.choice((0, 6))
        made = {'name': name, 'symbol': draw.choice('PSW#é'),
                'attack': draw.randint(0, 5) if energy else 0,
                'health': draw.randint(1, 10), 'energy': energy,
                'compute': draw.choice((1, 2, 5, 10, 20)) if source else 0}
        if draw.random() < .3:
            made['sprite'] = draw.choice(('crab', 'wall', 'jester'))
        if source:
            made['program'] = source
        try:
            return made, UnitType(made['name'], made['symbol'], made['attack'],
                                  made['health'], made['energy'],
                                  made['compute'], made.get('program'),
                                  sprite=made.get('sprite'))
        except (AssertionError, ProgramError):
            continue


def fight(seed, stock):
    draw = random.Random(f'fight {seed}')
    x, y = draw.choice(((4, 4), (5, 7), (8, 8), (16, 16), (3, 9)))
    board = Board(x, y)
    players = [1, 2] if draw.random() < .8 else [1, 2, 10]
    types = [design(draw, f'T{i}', stock) for i in range(draw.randint(2, 5))]
    squares = [(a, b) for a in range(x) for b in range(y)]
    draw.shuffle(squares)
    units = []
    for number in players:
        player = Player(number)
        for place in range(draw.randint(1, max(1, min(12, len(squares) // 3)))):
            at = squares.pop()
            index = draw.randrange(len(types))
            name = f'u{place}'
            board.add(player, *at, name, types[index][1])
            unit = board.findUnit(name, player)
            unit.flag = place == 0
            units.append({'player': number, 'type': index, 'name': name,
                          'x': at[0], 'y': at[1], 'flag': unit.flag})
    print(written({'x': x, 'y': y, 'types': [each[0] for each in types],
                   'units': units}))
    for turn in range(1, draw.choice((6, 12, 30)) + 1):
        events = board.commit(turn=turn)
        one = next(u.player for u in board.units if u.player.number == 1)
        print(written({
            'events': turn_feed.entries(events),
            'units': units_document(board)['units'],
            'seen': units_document(board, one)['units'],
            'maps': {str(number): known.record()
                     for number, known in sorted(board.maps.items())},
            'traces': board.traces,
            'contacts': contacts_on(board),
        }))


def main():
    kind, *rest = sys.argv[1:]
    if kind == 'fights':
        stock = programs()
        for seed in range(*map(int, rest)):
            fight(seed, stock)


main()
