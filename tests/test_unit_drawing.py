"""How a unit is drawn on the board.

`renderBoard` is run through `node` over a stand-in for the page's elements,
and what it made is measured: where every shape falls, and what each says.
Whether two things overlap is a question reading the source cannot answer.
"""

import json
import os
import re
import shutil
import subprocess

import pytest

STATIC = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    'src', 'board_game_concept', 'http', 'static')
NODE = shutil.which('node')

pytestmark = pytest.mark.skipif(NODE is None, reason='node is not installed')

SQUARE, PAD = 44, 6

# enough of a page for the board to be drawn on: elements that keep what they
# were given
PAGE = """
class Made {
  constructor(tag) {
    this.tag = tag; this.attributes = {}; this.children = [];
    this.dataset = {}; this.style = {}; this.heard = [];
    this.classList = { add: (name) => {
      this.attributes.class = `${this.attributes.class || ''} ${name}`; } };
  }
  setAttribute(name, value) { this.attributes[name] = value; }
  append(...held) { this.children.push(...held); }
  addEventListener(name) { this.heard.push(name); }
}
globalThis.document = { createElementNS: (space, tag) => new Made(tag),
                        createElement: (tag) => new Made(tag),
                        addEventListener() {} };
globalThis.window = { matchMedia: () => ({ matches: STILL }) };
"""


@pytest.fixture(name='draw', scope='module')
def _draw(tmp_path_factory):
    folder = tmp_path_factory.mktemp('js')
    for name in ('sprites.js', 'blocks.js', 'board.js', 'beat.js',
                 'sound.js', 'sounds.js', 'voices.js'):
        shutil.copy(os.path.join(STATIC, name), folder / name)
    (folder / 'package.json').write_text('{"type": "module"}')

    def draw(units=(), still=False, call=None, **options):
        """The board as nested elements, or what `call` comes to."""
        marks = json.dumps([[f"{mark['x']},{mark['y']}", mark]
                            for mark in options.pop('marks', [])])
        rows = [[' '] * 3 for _ in range(3)]
        board = {'size_x': 3, 'size_y': 3, 'rows': rows, 'empty': ' '}
        expression = call or (
            f'board.renderBoard({json.dumps(board)}, '
            f'{json.dumps(list(units))}, {{...{json.dumps(options)}, '
            f'marks: new Map({marks}), onSquare() {{}}, onUnit() {{}}, '
            'onDrop() {}})')
        (folder / 'ask.js').write_text(
            PAGE.replace('STILL', json.dumps(still))
            + "const board = await import('./board.js');\n"
            + "const blocks = await import('./blocks.js');\n"
            + f'console.log(JSON.stringify({expression}));\n')
        done = subprocess.run([NODE, str(folder / 'ask.js')],
                              capture_output=True, text=True, check=False)
        assert done.returncode == 0, done.stderr
        return json.loads(done.stdout)
    return draw


def _unit(**more):
    return {'player': 1, 'name': 'r1', 'type': 'Runner', 'sprite': 'runner',
            'number': 1, 'attack': 2, 'health': 7, 'energy': 34,
            'type_health': 10, 'type_energy': 40, 'x': 1, 'y': 1,
            'flag': False, **more}


def _all(node):
    yield node
    for child in node['children']:
        if isinstance(child, dict):
            yield from _all(child)


def _classed(root, name):
    return [node for node in _all(root)
            if name in str(node.get('className')
                           or node['attributes'].get('class', '')).split()]


def _box(node):
    """The corners of a rect or a path of joined rectangles."""
    said = node['attributes']
    if node['tag'] == 'rect':
        edge = (float(said.get('stroke-width', 0)) / 2
                if said.get('class') in ('frame', 'empty') else 0)
        x, y = float(said['x']), float(said['y'])
        return (x - edge, y - edge, x + float(said['width']) + edge,
                y + float(said['height']) + edge)
    found = [tuple(map(float, part)) for part in re.findall(
        r'M([\d.-]+) ([\d.-]+)h([\d.-]+)v([\d.-]+)h-[\d.]+z', said['d'])]
    return (min(x for x, _, _, _ in found), min(y for _, y, _, _ in found),
            max(x + w for x, _, w, _ in found),
            max(y + h for _, y, _, h in found))


def _boxes(node):
    return [_box(each) for each in _all(node) if each['tag'] == 'rect'
            or (each['tag'] == 'path'
                and each['attributes'].get('class') != 'selected')]


def _apart(one, other):
    return (one[2] <= other[0] or other[2] <= one[0]
            or one[3] <= other[1] or other[3] <= one[1])


def _title(node):
    return [child for child in node['children']
            if child['tag'] == 'title'][-1]['textContent']


# --- a unit in its square

FULLEST = {'health': 10, 'energy': 100, 'type_energy': 100, 'flag': True}


@pytest.mark.parametrize('more', [{}, FULLEST, {'energy': 99},
                                  {'health': 1, 'energy': 0}])
@pytest.mark.parametrize('sprite', ['wall', 'keep', 'runner'])
def test_nothing_of_a_unit_leaves_its_square(draw, more, sprite):
    unit, = _classed(draw([_unit(sprite=sprite, **more)], mine=1), 'unit')
    boxes = [_box(node) for node in _all(unit)
             if node['tag'] in ('rect', 'path')
             and node['attributes'].get('class') != 'hit']
    for left, top, right, bottom in boxes:
        assert left >= 1.39 and top >= 1.39
        assert right <= SQUARE - 1.39 and bottom <= SQUARE - 1.39


def test_no_block_touches_another_or_anything_else(draw):
    unit, = _classed(draw([_unit(**FULLEST)], mine=1), 'unit')
    blocks = [box for group in _classed(unit, 'blocks')
              for box in _boxes(group)]
    assert len(blocks) == 20
    others = [box for name in ('sprite', 'number', 'standard')
              for group in _classed(unit, name) for box in _boxes(group)]
    for index, block in enumerate(blocks):
        for other in blocks[index + 1:] + others:
            assert _apart(block, other), (block, other)


def test_health_is_above_energy_and_counts_what_was_lost(draw):
    unit, = _classed(draw([_unit()], mine=1), 'unit')
    health, energy = _classed(unit, 'blocks')
    assert 'health' in health['attributes']['class']
    kinds = [node['attributes']['class'] for node in health['children']]
    assert kinds == ['lit'] * 7 + ['empty'] * 3
    kinds = [node['attributes']['class'] for node in energy['children']]
    assert sorted(kinds) == ['lit'] * 4 + ['ten'] * 3
    ones = [_box(node) for node in energy['children']
            if node['attributes']['class'] == 'lit']
    assert max(_box(node)[3] for node in health['children']) < ones[0][1]


def test_no_energy_is_not_unknown_energy(draw):
    spent, unknown = _classed(
        draw([_unit(energy=0), _unit(name='r2', x=2, energy=None)], mine=1),
        'energy')
    assert [node['attributes']['class']
            for node in spent['children']] == ['nothing']
    assert unknown['children'] == []


def test_the_whole_square_is_what_is_aimed_at(draw):
    unit, = _classed(draw([_unit()], mine=1), 'unit')
    hit, = _classed(unit, 'hit')
    assert _box(hit) == (0, 0, SQUARE, SQUARE)
    assert {'click', 'pointerdown', 'pointerup'} <= set(unit['heard'])


# --- whose it is

def test_the_sprite_is_the_same_whoever_holds_it(draw):
    units = [_unit(), _unit(player=2, name='o1', x=2)]
    one, other = _classed(draw(units, mine=1), 'sprite')
    assert one == other
    root = draw(units, mine=1)
    assert [node['attributes']['class'].split()[1]
            for node in _classed(root, 'unit')] == ['mine', 'theirs']


def test_a_frame_is_broken_for_an_enemy_and_whole_for_a_watcher():
    with open(os.path.join(STATIC, 'style.css'), encoding='utf-8') as file:
        sheet = file.read()
    assert re.search(r'\.unit\.theirs \.frame \{ stroke-dasharray: \d', sheet)
    own, = re.findall(r'\.board \.unit \.frame \{([^}]*)\}', sheet)
    assert 'dasharray' not in own
    assert re.search(r'watching \.unit \.frame \{ stroke-dasharray: none',
                     sheet)
    for gone in ('--level', '.ring', 'health-left'):
        assert gone not in sheet, gone


def test_a_player_is_numbered_only_where_a_colour_is_not_enough(draw):
    unit = _unit(player=3, sprite='wall')
    assert not _classed(draw([unit], mine=1), 'player-number')
    root = draw([unit], mine=1, showPlayers=True)
    plate, = _classed(root, 'player-number')
    number, = _classed(root, 'number')
    assert all(_apart(one, other)
               for one in _boxes(plate) for other in _boxes(number))


def test_a_number_that_was_not_given_is_not_drawn(draw):
    assert not _classed(draw([_unit(number=None)], mine=1), 'number')


# --- everything on the board that is not a unit

def test_a_flag_whose_carrier_is_unseen_is_a_flag_and_no_more(draw):
    flags = [{'player': 2, 'x': 0, 'y': 0, 'standing': True},
             {'player': 1, 'x': 1, 'y': 1, 'standing': True}]
    root = draw([_unit()], mine=1, flags=flags)
    unmet, = _classed(root, 'flag')
    assert 'theirs' in unmet['attributes']['class']
    assert not _classed(unmet, 'sprite') and not _classed(unmet, 'frame')
    # and one whose carrier is here is drawn on the carrier
    assert len(_classed(_classed(root, 'unit')[0], 'standard')) == 1


def test_a_remembered_enemy_is_not_a_sprite(draw):
    root = draw([], mine=1,
                known={'visited': [], 'enemies': [[2, 0, 3, 1, 4]]})
    memory, = _classed(root, 'remembered-enemy')
    assert not _classed(root, 'sprite') and not _classed(root, 'frame')
    assert 't3' in [node.get('textContent') for node in _all(memory)]


def _mark(taken=0, dealt=0, fallen=(), lost=(), x=1, y=1):
    return {'x': x, 'y': y, 'taken': taken, 'dealt': dealt,
            'fallen': list(fallen), 'lost': list(lost)}


@pytest.mark.parametrize('fallen', [[], ['o1']])
@pytest.mark.parametrize('taken', [0, 3, 12])
def test_a_fight_covers_none_of_a_survivors_blocks(draw, fallen, taken):
    mark = _mark(taken=taken, fallen=fallen, lost=fallen)
    root = draw([_unit(**FULLEST)], mine=1, marks=[mark])
    clash, = _classed(root, 'clash')
    unit, = _classed(root, 'unit')
    blocks = [box for group in _classed(unit, 'blocks')
              for box in _boxes(group)]
    # drawn on a plate, so what is under it does not show through
    assert _classed(clash, 'plate')
    for box in _boxes(clash):
        assert all(_apart(box, block) for block in blocks), box
    assert len(_classed(clash, 'skull')) == len(fallen)
    if taken:
        assert f'{taken} health lost here' in _title(unit)


def test_a_fight_on_an_empty_square_shows_the_loss(draw):
    mark = _mark(dealt=12, fallen=['o1'], x=0, y=2)
    clash, = _classed(draw([], mine=1, marks=[mark]), 'clash')
    assert _classed(clash, 'skull') and _classed(clash, 'damage')
    for left, top, right, bottom in _boxes(clash):
        assert left >= 1.4 and top >= 1.4
        assert right <= SQUARE - 1.4 and bottom <= SQUARE - 1.4


# what was lost on each side and who fell, and then the picture, whether it is
# in this seat's colour, and the figure beside it
SIDES = [
    (_mark(taken=3, fallen=['r1'], lost=['r1']), 'skull', True, 3),
    (_mark(taken=2, dealt=5, fallen=['o1']), 'skull', False, 5),
    (_mark(taken=3, dealt=5, fallen=['r1', 'o1'], lost=['r1']),
     'skull', True, 3),
    (_mark(taken=2, dealt=5), 'blades', True, 2),
    (_mark(dealt=5), 'blades', False, 5),
    (_mark(taken=2, fallen=['o1']), 'skull', False, None),
]


@pytest.mark.parametrize('held', [True, False])
@pytest.mark.parametrize('mark, picture, own, figure', SIDES)
def test_the_picture_and_the_figure_are_of_one_side(
        draw, held, mark, picture, own, figure):
    def drawn(one):
        clash, = _classed(draw([_unit()] if held else [], mine=1,
                               marks=[one]), 'clash')
        return clash

    def is_mine(node):
        return 'mine' in node['attributes']['class'].split()

    clash = drawn(mark)
    shown, = _classed(clash, picture)
    assert not _classed(clash, {'skull': 'blades', 'blades': 'skull'}[picture])
    if picture == 'skull':
        assert is_mine(shown) == own
    figures = _classed(clash, 'damage')
    if figure is None:
        assert not figures
        return
    assert is_mine(figures[0]) == own
    # the digits are shapes, so they are read by drawing that figure alone
    alone = drawn(_mark(taken=figure, fallen=mark['fallen'],
                        lost=mark['fallen']))
    assert _boxes(figures[0]) == _boxes(_classed(alone, 'damage')[0])


def test_the_words_for_a_fight_give_both_sides(draw):
    root = draw([_unit()], mine=1,
                marks=[_mark(taken=2, dealt=5, fallen=['o1'])])
    said = _title(_classed(root, 'unit')[0])
    assert '2 health lost here this turn' in said
    assert '5 health lost by others' in said
    assert 'o1 destroyed here' in said


def test_the_cursor_is_outside_the_frame_and_the_choice_in_its_corners(draw):
    root = draw([_unit()], mine=1, cursor={'x': 1, 'y': 1},
                selected=['1/r1'])
    cursor, = _classed(root, 'cursor')
    assert _box(cursor) == (PAD + SQUARE, PAD + SQUARE,
                            PAD + 2 * SQUARE, PAD + 2 * SQUARE)
    # stroked at 3 from the square's edge, it ends where the frame begins
    frame, = _classed(root, 'frame')
    assert _box(frame)[0] == pytest.approx(1.4)
    assert root['children'][-1] == cursor, 'nothing is drawn over it'
    assert len(_classed(root, 'selected')) == 1
    assert not _classed(draw([_unit()], mine=1), 'selected')


# --- the two frames

def test_the_frame_is_the_turns_parity(draw):
    def drawn(turn, still=False):
        root = draw([_unit()], mine=1, turn=turn, still=still)
        return _classed(root, 'sprite')[0]
    assert drawn(4) == drawn(6) == drawn(0)
    assert drawn(5) == drawn(7) != drawn(4)
    assert drawn(5, still=True) == drawn(4, still=True) == drawn(4)


# --- in words

def _said(draw, unit, own=True):
    return draw(call=f'board.describeUnit({json.dumps(unit)}, '
                     f'{json.dumps(own)}, false)')


def test_a_unit_says_what_is_left_of_what_it_was_built_with(draw):
    said = _said(draw, _unit(energy=7, type_energy=10))
    assert 'r1 (Runner) — yours' in said
    assert 'health 7 of 10' in said and 'energy 7 of 10' in said


def test_a_unit_whose_design_is_not_known_says_only_what_is_left(draw):
    unit = _unit(player=2, energy=7)
    del unit['type_energy'], unit['type_health']
    said = _said(draw, unit, own=False)
    assert "player 2's" in said
    assert said.endswith('health 7, energy 7')


# --- the same blocks in a list

def _rows(draw, thing, built=None):
    return draw(call=f'blocks.statisticRows({json.dumps(thing)}, '
                     f'{json.dumps(built)})')


def _words(node):
    return ''.join(each.get('textContent', '') for each in _all(node))


def test_a_design_has_a_row_for_each_statistic(draw):
    rows = _rows(draw, {'attack': 2, 'health': 4, 'energy': 34, 'compute': 0})
    said = [_words(row) for row in rows['children']]
    assert said == ['Attack 2', 'Health 4', 'Energy 34', 'Compute 0']
    counted = [len(_classed(row, 'lit')) + len(_classed(row, 'ten'))
               for row in rows['children']]
    assert counted == [2, 4, 7, 0]
    assert len(_classed(rows['children'][3], 'nothing')) == 1
    assert all(len(_classed(row, 'icon')) == 1 for row in rows['children'])


def test_nothing_is_said_of_a_compute_that_is_not_known(draw):
    rows = _rows(draw, {'attack': 2, 'health': 4, 'energy': 3})
    assert 'Compute' not in _words(rows) and not _classed(rows, 'compute')


def test_a_unit_in_a_list_is_measured_against_its_design(draw):
    rows = _rows(draw, {'attack': 2, 'health': 1, 'energy': 7},
                 {'health': 4, 'energy': 10})
    assert [_words(row) for row in rows['children']] == [
        'Attack 2', 'Health 1 of 4', 'Energy 7 of 10']
    assert len(_classed(rows['children'][1], 'empty')) == 3


@pytest.mark.parametrize('points, left, blocks, lit', [
    (320, 12, 32, 1), (320, 9, 32, 0), (320, 320, 32, 32), (1, 1, 1, 1),
    (1000, 999, 20, 19), (30, 0, 30, 0)])
def test_a_block_of_the_budget_is_lit_only_if_all_of_it_is_left(
        draw, points, left, blocks, lit):
    row = draw(call=f'blocks.budgetBlocks({points}, {left})')
    assert len(row['children']) == blocks
    assert len(_classed(row, 'lit')) == lit
