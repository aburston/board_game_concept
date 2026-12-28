"""The sprite a type is drawn with, from the design to the page.

A sprite is decoration: it is kept, published where a symbol is, and read by
nothing that decides anything. These tests hold it to both halves of that.
"""

import json
import os
import sqlite3
import sys
import threading

import pytest

sys.path.insert(0, os.path.dirname(__file__))

from game_harness import DEFAULT_BACKEND                    # noqa: E402
from test_web_flow import (GAME, _administrator, _deploy,  # noqa: E402
                           _player, _set_up)
from board_game_concept import Game                         # noqa: E402
from board_game_concept.domain import Board, Player, UnitType, army  # noqa: E402
from board_game_concept.domain.sprites import (             # noqa: E402
    CATALOGUE_SPRITES, SPRITES, drawn_as, numbers_among_types, sprite_for)
from board_game_concept.http import views                   # noqa: E402
from board_game_concept.http.app import create_app          # noqa: E402
from board_game_concept.service.errors import UnreadableGame  # noqa: E402
from board_game_concept.service.turn import state_record    # noqa: E402
from board_game_concept.storage.sqlite_repository import (  # noqa: E402
    SqliteGameRepository)
from board_game_concept.storage.yaml_repository import (    # noqa: E402
    YamlGameRepository)


@pytest.fixture(name='app')
def _app(tmp_path):
    return create_app(base_path=str(tmp_path), backend=DEFAULT_BACKEND)


# --- the names, and the one a type is given

def test_there_are_at_least_sixteen_and_no_two_share_a_name():
    assert len(SPRITES) >= 64
    assert len(set(SPRITES)) == len(SPRITES)


@pytest.mark.parametrize('name, attack, energy, sprite', [
    ('Runner', 2, 10, 'runner'),
    ('Heavy', 0, 0, 'heavy'),       # a catalogue name, whatever its shape
    ('Bastion', 0, 0, 'wall'),
    ('Spy', 0, 12, 'scout'),
    ('Raider', 4, 12, 'fighter'),
])
def test_a_type_that_names_none_is_given_one(name, attack, energy, sprite):
    assert sprite_for(name, attack, energy) == sprite
    assert UnitType(name, 'R', attack, 3, energy).sprite == sprite


def test_the_given_sprite_says_nothing_of_compute():
    turret = UnitType('Raider', 'R', 4, 3, 12, 0)
    thinker = UnitType('Raider', 'R', 4, 3, 12, 9)
    assert turret.sprite == thinker.sprite


def test_a_named_sprite_is_kept_and_an_unknown_one_refused():
    assert UnitType('R', 'R', 1, 1, 5, sprite='squid').sprite == 'squid'
    with pytest.raises(AssertionError) as refusal:
        UnitType('R', 'R', 1, 1, 5, sprite='unicorn')
    assert 'unicorn' in str(refusal.value)
    assert all(name in str(refusal.value) for name in SPRITES)


def test_a_unit_has_its_types_sprite():
    board = Board(4, 4)
    ada = Player(1, 100)
    board.add(ada, 0, 0, 'u1', UnitType('R', 'R', 1, 1, 5, sprite='squid'))
    board.commit()
    assert board.findUnit('u1', ada).sprite == 'squid'


def test_the_catalogue_has_eight_different_ones():
    given = {name: record['sprite'] for name, record in army.types().items()}
    assert given == CATALOGUE_SPRITES
    assert len(set(given.values())) == 8
    assert all(record['obj'].sprite == record['sprite']
               for record in army.types().values())


def test_a_spent_scout_from_an_older_record_is_not_a_wall():
    assert drawn_as({'type': 'Spy', 'attack': 0, 'energy': 0,
                     'type_attack': 0, 'type_energy': 12}) == 'scout'


# --- over the contract

def _type(sprite=None, name='Raider', **more):
    command = {'kind': 'add_type', 'name': name, 'symbol': 'R', 'attack': 4,
               'health': 3, 'energy': 12, 'compute': 4, **more}
    if sprite is not None:
        command['sprite'] = sprite
    return command


def _view(page, number, subject):
    return page.read_view(GAME, number, subject).get_json()[subject]


def _seated(app):
    admin = _administrator(app)
    _set_up(admin)
    ada, bob = _player(app, 'ada'), _player(app, 'bob')
    ada.claim_seat(GAME, 1)
    bob.claim_seat(GAME, 2)
    return admin, ada, bob


def _sprite_of(page, number, name):
    return [entry['sprite'] for entry in _view(page, number, 'types')
            if entry['name'] == name and entry['player'] == number][0]


def test_a_sprite_is_accepted_kept_and_survives_a_program(app):
    _admin, ada, _bob = _seated(app)
    assert ada.perform(GAME, 1, _type('squid')).status_code == 204
    assert _sprite_of(ada, 1, 'Raider') == 'squid'
    done = ada.perform(GAME, 1, {
        'kind': 'set_program', 'type_name': 'Raider',
        'program': '#include <unit.h>\nint main(void) { sleep(5); }\n'})
    assert done.status_code == 204
    assert _sprite_of(ada, 1, 'Raider') == 'squid'


def test_one_left_out_is_given_and_an_unknown_one_changes_nothing(app):
    _admin, ada, _bob = _seated(app)
    assert ada.perform(GAME, 1, _type()).status_code == 204
    assert _sprite_of(ada, 1, 'Raider') == 'fighter'
    refused = ada.perform(GAME, 1, _type('unicorn'))
    assert refused.status_code == 400
    assert 'unicorn' in refused.get_json()['error']
    assert _sprite_of(ada, 1, 'Raider') == 'fighter'


def _played(app):
    """A resolved game whose first seat drew its one unit as a squid."""
    admin, ada, bob = _seated(app)
    ada.perform(GAME, 1, _type('squid'))
    for name in ('r2', 'r1'):
        ada.perform(GAME, 1, {'kind': 'add_unit', 'type_name': 'Raider',
                              'name': name, 'x': int(name[1]) - 1, 'y': 0})
    ada.perform(GAME, 1, {'kind': 'set_flag', 'unit': 'r1'})
    _deploy(bob, GAME, 2, 'O', (3, 3))
    units = _view(ada, 1, 'units')
    assert {unit['name']: (unit['sprite'], unit['number'])
            for unit in units} == {'r1': ('squid', 1), 'r2': ('squid', 2)}
    assert ada.commit(GAME, 1).status_code == 202
    pending = _view(ada, 1, 'pending')
    assert {entry['unit']: (entry['sprite'], entry['number'])
            for entry in pending} == {'r1': ('squid', 1), 'r2': ('squid', 2)}
    assert bob.commit(GAME, 2).status_code in (200, 202)
    return admin, ada, bob


def test_every_seat_reads_every_sprite_and_number_of_a_replayed_turn(app):
    _admin, _ada, bob = _played(app)
    path = f'/games/{GAME}/players/2/turns'
    for turn in bob.client.get(path).get_json()['turns'][1:]:
        units = bob.client.get(f'{path}/{turn}').get_json()['turn']['units']
        for unit in units:
            if unit['player'] == 1:
                assert unit['sprite'] == 'squid'
                assert unit['number'] == int(unit['name'][1])


# --- what a seat may not learn

def test_a_flag_whose_carrier_is_unmet_gives_no_sprite(app):
    _admin, ada, _bob = _played(app)
    for flag in _view(ada, 1, 'flags'):
        assert 'sprite' not in flag


def test_an_enemys_number_is_withheld_from_a_seat():
    board = Board(4, 4)
    ada, bob = Player(1, 100), Player(2, 100)
    board.add(ada, 0, 0, 'a1', UnitType('A', 'A', 1, 1, 5))
    board.add(bob, 3, 3, 'b1', UnitType('B', 'B', 1, 1, 5))
    board.commit()
    seen = {unit['name']: unit['number']
            for unit in views.units_view(board, seat=1)}
    assert seen == {'a1': 1, 'b1': None}
    whole = {unit['name']: unit['number'] for unit in views.units_view(board)}
    assert whole == {'a1': 1, 'b1': 1}


def test_a_design_met_is_given_with_its_sprite():
    entry = {'owner': 2, 'name': 'Raider', 'symbol': 'R', 'attack': 4,
             'health': 3, 'energy': 12}
    assert views.types_seen_view([entry])[0]['sprite'] == 'fighter'
    entry['sprite'] = 'moth'
    assert views.types_seen_view([entry])[0]['sprite'] == 'moth'


def test_a_number_is_me_plus_one_and_outlives_the_fallen():
    board = Board(10, 4)
    ada = Player(1, 1000)
    kind = UnitType('L', 'L', 1, 1, 5)
    for x, name in enumerate(('l10', 'l2', 'l1', 'x')):
        board.add(ada, x, 0, name, kind)
    board.commit()
    for _ in range(2):
        numbers = numbers_among_types(
            (unit.player.number, unit.type_name, unit.name)
            for unit in board.units)
        for unit in board.units:
            assert (numbers[(1, unit.name)]
                    == board._numberAmongType(unit) + 1)
        board.findUnit('l1', ada).destroyed = True
        assert numbers[(1, 'l10')] == 2


# --- and it decides nothing

def _game(tmp_path, sprite):
    """Two armies of two hunters, drawn as `sprite`, played to an end."""
    app = create_app(base_path=str(tmp_path), backend=DEFAULT_BACKEND)
    _admin, *pages = _seated(app)
    program = army.types()['Runner']['program']
    for number, page in enumerate(pages, start=1):
        page.perform(GAME, number, _type(sprite, energy=20, compute=10))
        done = page.perform(GAME, number, {
            'kind': 'set_program', 'type_name': 'Raider', 'program': program})
        assert done.status_code == 204, done.get_json()
        for x in range(2):
            done = page.perform(GAME, number, {
                'kind': 'add_unit', 'type_name': 'Raider', 'name': f'r{x}',
                'x': x, 'y': 0 if number == 1 else 3})
            assert done.status_code == 204, done.get_json()
        page.perform(GAME, number, {'kind': 'set_flag', 'unit': 'r1'})
    spent = _view(pages[0], 1, 'players')[0]['spent']
    for number, page in enumerate(pages, start=1):
        assert page.commit(GAME, number).status_code in (200, 202)
    path = f'/games/{GAME}/players/1/turns'
    turns = []
    for turn in pages[0].client.get(path).get_json()['turns']:
        record = pages[0].client.get(f'{path}/{turn}').get_json()['turn']
        for unit in record['units']:
            assert unit.pop('sprite') == (sprite or 'fighter')
        turns.append(record)
    return spent, turns


def test_the_same_game_is_played_whatever_it_is_drawn_as(tmp_path):
    plain = _game(tmp_path / 'plain', None)
    ghosts = _game(tmp_path / 'ghosts', 'ghost')
    assert len(plain[1]) > 3
    assert plain == ghosts


def test_a_sprite_is_no_part_of_the_state_of_the_game(tmp_path, app):
    _played(app)
    kinds = {'yaml': YamlGameRepository, 'sqlite': SqliteGameRepository}
    game = Game(kinds[DEFAULT_BACKEND](GAME, base_path=str(tmp_path)), 0)
    game.load()
    units = state_record(game)['units']
    assert units and all('sprite' not in unit for unit in units)


# --- games from before there were any

def _strip_yaml(root):
    """Take every sprite back out of a YAML game's files."""
    import re
    for folder, _dirs, names in os.walk(root):
        for name in names:
            path = os.path.join(folder, name)
            with open(path, encoding='utf-8') as file:
                text = file.read()
            # the ones chosen for drafted commands, kept beside them
            stripped = re.sub(r'(?m)^sprites:\n(?:[- ].*\n)*', '', text)
            stripped = re.sub(r'sprite: "\w+", ', '', stripped)
            stripped = re.sub(r'"sprite": ?"\w+", ?', '', stripped)
            stripped = re.sub(r'(?m)^\s*sprite: \w+\n', '', stripped)
            with open(path, 'w', encoding='utf-8') as file:
                file.write(stripped)
            assert 'sprite' not in stripped, path


def _strip_sqlite(root):
    """Make a database what the schema before sprites would have written."""
    path = os.path.join(root, 'game.sqlite3')
    connection = sqlite3.connect(path)
    connection.execute('ALTER TABLE drafts DROP COLUMN sprites')
    for table in ('unit_types', 'units', 'orders', 'known_types'):
        connection.execute(f'ALTER TABLE {table} DROP COLUMN sprite')
    for turn, record in connection.execute(
            'SELECT turn_no, record FROM turns').fetchall():
        record = json.loads(record)
        for unit in record['units']:
            unit.pop('sprite', None)
        connection.execute('UPDATE turns SET record=? WHERE turn_no=?',
                           (json.dumps(record), turn))
    connection.commit()
    connection.close()
    return path


def _strip(tmp_path):
    root = os.path.join(str(tmp_path), 'games', f'_{GAME}')
    return (_strip_yaml if DEFAULT_BACKEND == 'yaml' else _strip_sqlite)(root)


def test_an_older_game_in_setup_goes_on(tmp_path, app):
    _admin, ada, bob = _seated(app)
    ada.perform(GAME, 1, _type('squid'))
    ada.commit(GAME, 1)     # refused for want of a flag; the draft is kept
    _strip(tmp_path)
    assert _view(ada, 1, 'types')
    assert ada.perform(GAME, 1, _type('moth', name='Other')).status_code == 204
    assert _sprite_of(ada, 1, 'Other') == 'moth'
    assert _sprite_of(ada, 1, 'Heavy') == 'heavy'
    _deploy(ada, GAME, 1, 'X', (0, 0))
    _deploy(bob, GAME, 2, 'O', (3, 3))
    assert ada.commit(GAME, 1).status_code in (200, 202)
    assert bob.commit(GAME, 2).status_code in (200, 202)


def test_an_older_resolved_game_replays_with_sprites(tmp_path, app):
    _admin, ada, _bob = _played(app)
    _strip(tmp_path)
    path = f'/games/{GAME}/players/1/turns'
    turns = ada.client.get(path).get_json()['turns']
    assert len(turns) > 1
    for turn in turns:
        units = ada.client.get(f'{path}/{turn}').get_json()['turn']['units']
        assert all(unit['sprite'] == 'fighter' for unit in units)
    assert all(unit['sprite'] in SPRITES for unit in _view(ada, 1, 'units'))


@pytest.mark.backend('sqlite')
def test_two_sessions_may_open_one_older_game_at_once(tmp_path, app):
    _played(app)
    _strip(tmp_path)
    ready, failures = threading.Barrier(6), []

    def open_it():
        try:
            ready.wait()
            repository = SqliteGameRepository(GAME, base_path=str(tmp_path))
            assert repository.read_units()
            repository._connection.close()
        except Exception as error:      # pylint: disable=broad-except
            failures.append(error)
    threads = [threading.Thread(target=open_it) for _ in range(6)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert not failures


@pytest.mark.backend('sqlite')
def test_a_database_with_no_compute_is_still_refused(tmp_path, app):
    _played(app)
    path = _strip(tmp_path)
    connection = sqlite3.connect(path)
    connection.execute('ALTER TABLE unit_types DROP COLUMN compute')
    connection.commit()
    connection.close()
    with pytest.raises(UnreadableGame):
        SqliteGameRepository(GAME, base_path=str(tmp_path)).read_player(1)
