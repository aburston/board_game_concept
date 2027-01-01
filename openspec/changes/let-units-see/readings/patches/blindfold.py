"""Make a checkout of the game with sight into one that can blindfold a
seat: with BLINDFOLD set to a player's number, or to both as 12, the units
of each player named see nothing, and are in every other way what they were - what they cost, and
a sentry is still never moved. It is for asking what seeing was worth to
an army, and is no rule anybody proposes.
usage: blindfold.py <checkout>"""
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
    ('from .program import MAP_EMPTY, MAP_ENEMY, MAP_UNKNOWN\n',
     'import os\n\nfrom .program import MAP_EMPTY, MAP_ENEMY, MAP_UNKNOWN\n'),
    ('        enemies_on = {}\n',
     "        if str(player_number) in os.environ.get('BLINDFOLD', ''):\n"
     '            return\n'
     '        enemies_on = {}\n'),
])
edit('src/board_game_concept/service/turn.py', [
    ('            if unit.type_sight > 0:\n'
     '                watched.setdefault(number, set()).update(within(\n',
     "            if (unit.type_sight > 0\n"
     "                    and str(number) not in os.environ.get(\n"
     "                        'BLINDFOLD', '')):\n"
     '                watched.setdefault(number, set()).update(within(\n'),
])
text = (root / 'src/board_game_concept/service/turn.py').read_text(encoding='utf-8')
if '\nimport os\n' not in text:
    first = text.index('\nimport ') if '\nimport ' in text else text.index('\nfrom ')
    text = text[:first] + '\nimport os' + text[first:]
    (root / 'src/board_game_concept/service/turn.py').write_text(text, encoding='utf-8')
