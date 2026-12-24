"""The pictures and the blocks the web interface draws units with.

`sprites.js` and `blocks.js` are read through `node`, and what they answer is
held to the domain's names and to the arithmetic a player is asked to trust: a
block to a point.
"""

import json
import os
import re
import shutil
import subprocess

import pytest

from board_game_concept.domain.sprites import SPRITES

STATIC = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    'src', 'board_game_concept', 'http', 'static')
NODE = shutil.which('node')

pytestmark = pytest.mark.skipif(NODE is None, reason='node is not installed')


@pytest.fixture(name='run', scope='module')
def _run(tmp_path_factory):
    folder = tmp_path_factory.mktemp('js')
    for name in ('sprites.js', 'blocks.js'):
        shutil.copy(os.path.join(STATIC, name), folder / name)
    (folder / 'package.json').write_text('{"type": "module"}')

    def run(expression):
        """What an expression over both modules comes to."""
        (folder / 'ask.js').write_text(
            "import * as sprites from './sprites.js';\n"
            "import * as blocks from './blocks.js';\n"
            f"console.log(JSON.stringify({expression}));\n")
        done = subprocess.run([NODE, str(folder / 'ask.js')],
                              capture_output=True, text=True, check=False)
        assert done.returncode == 0, done.stderr
        return json.loads(done.stdout)
    return run


@pytest.fixture(name='pictures', scope='module')
def _pictures(run):
    return run('sprites.SPRITES')


def _players_colours():
    with open(os.path.join(STATIC, 'style.css'), encoding='utf-8') as file:
        return {colour.lower() for colour in re.findall(
            r'--(?:mine|theirs|third|fourth):\s*(#\w+)', file.read())}


# --- the sprites

def test_the_names_are_the_domains(pictures):
    assert set(pictures) == set(SPRITES)


def test_every_frame_is_twelve_by_eight_in_its_own_palette(pictures):
    for name, picture in pictures.items():
        assert len(picture['frames']) == 2, name
        for rows in picture['frames']:
            assert [len(row) for row in rows] == [12] * 8, name
            used = set(''.join(rows)) - {'.'}
            assert used <= set(picture['colours']), name
            assert len(used) >= 2, name
        assert picture['frames'][0] != picture['frames'][1], name


def test_no_two_are_the_same_shape(pictures):
    """In one colour, as somebody who cannot tell the colours sees them."""
    seen = {}
    for name, picture in pictures.items():
        for rows in picture['frames']:
            shape = tuple(re.sub(r'[^.]', '#', row) for row in rows)
            assert seen.setdefault(shape, name) == name, (
                f'{name} is the shape of {seen[shape]}')


def test_no_two_palettes_are_alike_or_use_a_players_colour(pictures):
    players = _players_colours()
    assert len(players) == 4
    palettes = set()
    for name, picture in pictures.items():
        colours = frozenset(colour.lower()
                            for colour in picture['colours'].values())
        assert not colours & players, name
        assert colours not in palettes, name
        palettes.add(colours)


def test_a_picture_is_one_path_a_colour_with_its_runs_joined(run):
    assert run("sprites.paths(['ab.', 'aaa'], 1, 2, 2)") == {
        'a': 'M1 2h2v2h-2zM1 4h6v2h-6z', 'b': 'M3 2h2v2h-2z'}


def test_every_digit_and_icon_is_whole(run):
    assert all([len(row) for row in rows] == [3] * 5
               for rows in run('sprites.DIGITS').values())
    icons = run('sprites.STATISTICS')
    assert list(icons) == ['attack', 'health', 'energy', 'compute']
    assert all([len(row) for row in icon['rows']] == [8] * 8
               for icon in icons.values())


# --- the letters

def test_a_heading_is_drawn_a_word_at_a_time(run):
    words = run("sprites.pixelWords('Game 2 — seat 1')")
    assert len(words) == 5
    assert all(word['d'] and word['width'] > 0 for word in words)


@pytest.mark.parametrize('text', ['Game żółw', '対局', ''])
def test_a_heading_with_no_letters_for_it_is_left_as_text(run, text):
    assert run(f'sprites.pixelWords({json.dumps(text)})') is None


# --- a block to a point

@pytest.mark.parametrize('value, options, expected', [
    (4, {}, {'tens': 0, 'lit': 4, 'empty': 0, 'none': False}),
    (7, {'full': 10}, {'tens': 0, 'lit': 7, 'empty': 3, 'none': False}),
    (10, {'full': 10}, {'tens': 0, 'lit': 10, 'empty': 0, 'none': False}),
    (0, {'full': 4}, {'tens': 0, 'lit': 0, 'empty': 4, 'none': False}),
    (0, {}, {'tens': 0, 'lit': 0, 'empty': 0, 'none': True}),
    (0, {'tens': True}, {'tens': 0, 'lit': 0, 'empty': 0, 'none': True}),
    (-1, {'tens': True}, {'tens': 0, 'lit': 0, 'empty': 0, 'none': True}),
    (9, {'tens': True}, {'tens': 0, 'lit': 9, 'empty': 0, 'none': False}),
    (10, {'tens': True}, {'tens': 1, 'lit': 0, 'empty': 0, 'none': False}),
    (34, {'tens': True}, {'tens': 3, 'lit': 4, 'empty': 0, 'none': False}),
    (100, {'tens': True}, {'tens': 10, 'lit': 0, 'empty': 0, 'none': False}),
])
def test_what_a_value_is_drawn_as(run, value, options, expected):
    assert run(f'blocks.blocksFor({value}, {json.dumps(options)})') == expected


def test_a_value_nobody_knows_is_not_drawn_as_nothing(run):
    assert run('[blocks.blocksFor(null), blocks.blocksFor(undefined), '
               "blocks.blocksFor(NaN)]") == [None, None, None]


@pytest.mark.parametrize('points, worth', [
    (1, 1), (32, 1), (33, 2), (320, 10), (321, 20), (1000, 50)])
def test_what_a_block_of_a_budget_is_worth(run, points, worth):
    assert run(f'blocks.budgetBlock({points})') == worth


def test_everything_on_the_board_stays_inside_its_frame(run):
    """Ten health, nine energy and ten tens: the most there can ever be."""
    place = run('blocks.ON_BOARD')
    right = place['left'] + 4 * place['across'] + place['width']
    foot = place['energy'] + place['down'] + place['height']
    tens = place['tens']
    assert place['left'] >= 4 and right <= 41 and foot <= 41
    assert tens['left'] + tens['across'] + tens['size'] <= 41.3
    assert tens['bottom'] - 4 * tens['up'] >= 2.5
    # nothing touches anything else: a gap between blocks, between health and
    # energy, and between the tens and the health beneath them
    assert place['across'] > place['width'] and place['down'] > place['height']
    assert place['health'] + place['down'] + place['height'] < place['energy']
    assert tens['bottom'] + tens['size'] < place['health']
    assert tens['across'] > tens['size'] and tens['up'] > tens['size']
