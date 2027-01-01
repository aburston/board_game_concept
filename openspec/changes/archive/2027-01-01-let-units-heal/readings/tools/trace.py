"""One fight, turn by turn: the board, and the health of each unit that is
not a wall.

    [REGEN=1 ...] python trace.py <checkout> <first army> <second army> \
        [turns]

The first army sits in the first seat and is drawn at the top in capitals,
with `#` where its flag is; the second is drawn in small letters, with `*`.
`struck` is how many blows landed that turn.

It is kept beside the readings it was run on and is no part of the game.
"""
import sys
import tempfile
from pathlib import Path

ROOT = sys.argv[1]
sys.path[:0] = [ROOT + '/matches', ROOT + '/src']
import depth  # noqa: E402
from board_game_concept.service import campaign  # noqa: E402

first, second = (depth.load_army(Path(path)) for path in sys.argv[2:4])
most = int(sys.argv[4]) if len(sys.argv) > 4 else 30
with tempfile.TemporaryDirectory() as tmp:
    game = depth.Cards(tmp)
    held = game._campaign()
    armies = {campaign.OPPONENT_SEAT: first, campaign.PLAYER_SEAT: second}
    setups = {seat: campaign.army_setup(armies[seat], seat)
              for seat in campaign.SEATS}
    with held._measuring('duel'):
        repository = held._resolve('duel', game.budget, setups)
        outcome = (repository.read_progress() or {}).get('outcome') or {}
        turns = [(number, repository.read_turn(number) or {})
                 for number in repository.turn_numbers()]


def health_of(units, seat):
    return ' '.join(
        f"{unit['name']}={'x' if unit['destroyed'] else unit['health']}"
        for unit in units
        if int(unit['player']) == seat and unit.get('type') != 'Wall')


print('outcome', outcome)
for number, turn in turns[:most]:
    units = turn.get('units') or []
    events = turn.get('events') or []
    board = [['.'] * 8 for _ in range(8)]
    for unit in units:
        if unit['destroyed'] or unit.get('x') is None:
            continue
        top = int(unit['player']) == campaign.OPPONENT_SEAT
        mark = unit['symbol'] if 'symbol' in unit else unit['type'][0]
        mark = mark.upper() if top else mark.lower()
        if unit.get('flag'):
            mark = '#' if top else '*'
        board[unit['y']][unit['x']] = mark
    struck = sum(1 for event in events if event['kind'] == 'attacked')
    print(f'turn {number}: struck {struck}')
    print(f'   second: {health_of(units, campaign.PLAYER_SEAT)}'[:230])
    print(f'   first:  {health_of(units, campaign.OPPONENT_SEAT)}'[:230])
    for row in board:
        print('   ' + ''.join(row))
