"""Make a checkout of the game with sight into the game in which every unit
sees two steps for nothing: no type buys sight, none gives anything up for
it, and the meter breeds as it does in a game with no sight.
usage: free.py <checkout>"""
import sys
from pathlib import Path

root = Path(sys.argv[1])


def edit(path, pairs):
    file = root / path
    text = file.read_text(encoding='utf-8')
    for old, new in pairs:
        assert text.count(old) == 1, (path, text.count(old), old)
        text = text.replace(old, new)
    file.write_text(text, encoding='utf-8')


edit('src/board_game_concept/domain/army_map.py', [
    ('        sees = any(unit.type_sight > 0 for unit in mine)\n',
     '        sees = True\n'),
    ('            if unit.type_sight <= 0:\n                continue\n', ''),
    ('            for square in within(unit.x, unit.y, unit.type_sight,\n',
     '            for square in within(unit.x, unit.y, 2,\n'),
])
edit('src/board_game_concept/service/turn.py', [
    ('            if unit.type_sight > 0:\n'
     '                watched.setdefault(number, set()).update(within(\n'
     '                    unit.x, unit.y, unit.type_sight,\n',
     '            if True:\n'
     '                watched.setdefault(number, set()).update(within(\n'
     '                    unit.x, unit.y, 2,\n'),
])
edit('src/board_game_concept/service/campaign.py', [
    ('SIGHTS = tuple(range(1, len(SIGHT_PRICE)))\n', 'SIGHTS = ()\n'),
])
