"""Records what the Python game answers, for the Blood one to be held to.

    python blood/record.py fights 40 > blood/testdata/fights.jsonl

It goes when the Python does; what it recorded stays.
"""

import glob
import json
import os
import pathlib
import random
import shutil
import sqlite3
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 'tests')]

from board_game_concept.domain import Board, Player, UnitType, army  # noqa: E402
from board_game_concept.domain import rule_program  # noqa: E402
from board_game_concept.domain.program import ProgramError  # noqa: E402
from board_game_concept.service import campaign, commands, games  # noqa: E402
from board_game_concept.service import replay, turn, turn_feed  # noqa: E402
from board_game_concept.service.errors import GameError  # noqa: E402
from board_game_concept.service.game import Game  # noqa: E402
from board_game_concept.service.turn import contacts_on  # noqa: E402
from board_game_concept.storage.serialise import units_document  # noqa: E402
from board_game_concept.storage.sqlite_repository import (  # noqa: E402
    SqliteGameRepository)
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


SQUADS = ('Hunter', 'Guard', 'Scout')


def part(draw, side, broken):
    """One side of a rule, right or, now and then, wrong in some way."""
    entry = draw.choice([each for each in rule_program.EVERY
                         if each.kind == side])
    made = {'id': entry.id}
    asks = entry.argument
    if asks and asks.kind == 'signal':
        made['value'] = draw.choice(rule_program.SIGNALS)
    elif asks and asks.kind == 'order':
        order = draw.choice(list(rule_program.ORDERS.values()))
        made['value'] = order.id
        if order.place:
            place = [draw.randint(*each) for each in order.place]
            made['place'] = place if len(place) > 1 else place[0]
    elif asks:
        made['value'] = draw.randint(asks.low, asks.high)
        if asks.kind == 'amount' and draw.random() < .5:
            made['value'] = draw.choice(('step', 'step_and_strike'))
    if entry.squad:
        made['squad'] = draw.choice(SQUADS + ('Nobody',) + (
            ('everyone',) if side == 'action' else ()))
    if list(made) == ['id'] and draw.random() < .2:
        return entry.id
    if broken and draw.random() < .2:
        made[draw.choice(('id', 'value', 'squad', 'place'))] = draw.choice((
            None, 0, 1, 7, 17, 101, -1, 1.5, 2.0, True, 'step', 'alarm', 'flag',
            'line', 'everyone', '', 'never', [], [1], [1, 2], [0, 20],
            [1, True], {}))
        if draw.random() < .1:
            return draw.choice((None, 3, [], {}))
    return made


def rule_list(draw, broken=False, most=8):
    made = [{'when': part(draw, 'condition', broken),
             'do': part(draw, 'action', broken)}
            for _ in range(draw.randint(0, most))]
    if broken and draw.random() < .05:
        return draw.choice((None, 3, 'x', {}, made * 20, [3], [[]], [{}]))
    return made


def answered(asked):
    """What the Python says of a rule list, in the words of `cards_tests`."""
    step = asked['step']
    unlocked = None if step is None else rule_program.unlocked_by(step)
    try:
        rules = rule_program.normalise(asked['rules'], unlocked)
    except rule_program.RuleError as error:
        return {'fault': str(error), 'rule': error.rule,
                'card': error.entry and error.entry.id}
    types, units = asked['types'], asked['units']
    design = {'name': 'Mine', 'made_from': None, 'rules': rules,
              **asked['design']}
    field = (campaign.field_for('Mine', [design] + types, units)
             if units else rule_program.NOBODY)
    made = rule_program.generate(design, rules, field)
    count = len(made.source.split('\n'))
    draw = random.Random(made.source)
    ran = sorted(draw.sample(range(1, count), min(count - 1, 30)))
    halted = draw.choice((None, made.end, count // 2, draw.randint(1, count)))
    squads = campaign.squads_for([design] + types, units)
    return {
        'rules': rules,
        'source': made.source,
        'price': dict(rule_program.price(design, rules, field),
                      warnings=rule_program.warnings(rules, squads)),
        'ran': ran, 'halted': halted,
        'did': rule_program.statuses(made.lines, made.end, ran, halted),
    }


def cards(seed):
    draw = random.Random(f'cards {seed}')
    types = [{'name': name, 'rules': rule_program.normalise(rule_list(draw))}
             for name in SQUADS]
    units = [{'name': f'{held["name"].lower()}{number}', 'type': held['name']}
             for held in types + [{'name': 'Mine'}]
             for number in range(draw.randint(0, 2))]
    asked = {
        'rules': rule_list(draw, broken=draw.random() < .5),
        'step': draw.choice((None, None, 3, 8, 12, 16)),
        'design': {'attack': draw.randint(0, 10), 'health': draw.randint(1, 10),
                   'compute': draw.randint(0, 20)},
        'types': types, 'units': units if draw.random() < .8 else [],
    }
    print(written(asked))
    print(written(answered(asked)))


def setup(draw, stock, number, players, size, campaign_):
    """What one player does to set up, some of it refused."""
    def made():
        each, _obj = design(draw, draw.choice(('T1', 'T2', 'T3', 'Wall')), stock)
        return commands.AddType(**{'sprite': None, 'program': None, **each})

    yield from (made() for _ in range(draw.randint(1, 4)))
    yield commands.AddType(name='Base', symbol='B', attack=1, health=4, energy=9,
                           compute=5, program=stock[0], sprite=None)
    kinds = ['T1', 'T2', 'T3', 'Base'] + ([] if campaign_ else ['Pawn', 'Keep'])
    for place in range(draw.randint(2, 12)):
        yield commands.AddUnit(type_name=draw.choice(kinds), name=f'u{place}',
                               x=draw.randrange(size[0]), y=draw.randrange(size[1]))
        if draw.random() < .2:
            yield draw.choice((
                commands.RemoveUnit(name=f'u{draw.randrange(12)}'),
                commands.SetFlag(unit=f'u{draw.randrange(12)}'),
                commands.SetProgram(type_name=draw.choice(kinds),
                                    program=draw.choice(stock + ['int main(void) { x(); }'])),
                made(), commands.SetBoard(size_x=5, size_y=5),
                commands.AddUnit(type_name='Base', name='far', x=size[0], y=3)))
    # one of them stands for certain, so that there is a flag to carry
    for x in range(size[0]):
        yield commands.AddUnit(type_name='Base', name=f'carrier{x}', x=x,
                               y=0 if number == players[0] else size[1] - 1)
    for x in range(1, size[0]):
        yield commands.RemoveUnit(name=f'carrier{x}')
    yield commands.SetFlag(unit='u1' if draw.random() < .5 else 'u0')


TABLES = {
    'games': 'id', 'eliminated': 'player_number', 'memberships': 'player_number',
    'unit_types': 'player_number, name', 'units': 'id', 'orders': 'player_number, id',
    'commits': 'player_number', 'drafts': 'player_number', 'rejections': 'rowid',
    'sightings': 'viewer, seen_unit_id', 'turn_events': 'turn_no, seq',
    'flags': 'player_number', 'known_types': 'player_number, owner, name',
    'turns': 'turn_no', 'player_events': 'player_number, turn_no, seq'}


def tables_of(home):
    """Everything in a game's file, with what is written in JSON read."""
    held = {}
    with sqlite3.connect(os.path.join(home, 'games', '_1', 'game.sqlite3')) as file:
        file.row_factory = sqlite3.Row
        for table, order in TABLES.items():
            held[table] = [
                {key: json.loads(value) if value and key in
                 ('outcome', 'machine', 'controller', 'commands', 'sprites',
                  'payload', 'record') else value for key, value in dict(row).items()}
                for row in file.execute(f'SELECT * FROM {table} ORDER BY {order}')]
    return held


def match(seed, stock, tables=False):
    """A game from its first command to its end, as storage was given it."""
    draw = random.Random(f'match {seed}')
    home = tempfile.mkdtemp()
    try:
        campaign_ = draw.random() < .5
        size = draw.choice(((4, 4), (5, 7), (8, 8), (3, 9), (16, 16)))
        players = draw.choice(([1, 2], [1, 2], [1, 2], [3, 1, 7], [5]))
        repository = SqliteGameRepository('1', home)
        repository.ensure()
        repository.write_board(16, 16)
        if campaign_:
            repository.mark_campaign()
        done = []

        def perform(game, command):
            said = None
            try:
                games.perform(game, command)
            except GameError as error:
                said = error.message
            done.append({'seat': game.player_number, 'said': said,
                         'command': commands.as_record(command)})

        server = Game(repository, 0)
        server.load()
        perform(server, commands.SetBoard(size_x=size[0], size_y=size[1]))
        for number in players + [players[0], 1000]:
            perform(server, commands.AddPlayer(
                number=number, budget=draw.choice((None, 90, 320, 1000, 0))))
        for number in players:
            if number not in server.players:
                perform(server, commands.AddPlayer(number=number, budget=None))
        if draw.random() < .2:
            perform(server, commands.RemovePlayer(number=players[-1]))
            perform(server, commands.AddPlayer(number=players[-1], budget=200))
        perform(server, commands.SetBoard(size_x=99, size_y=4))
        turn.resolve(server)
        for number in players:
            seat = Game(repository, number)
            seat.load()
            if seat.draft:      # the army the game sets up, which has its own test
                for _type, name, _x, _y in army.placements(
                        number, players, *size):
                    perform(seat, commands.RemoveUnit(name=name))
            for command in setup(draw, stock, number, sorted(players), size, campaign_):
                perform(seat, command)
            if seat.board.flagOf(number) is None:
                for x in range(size[0]):
                    perform(seat, commands.SetFlag(unit=f'carrier{x}'))
            try:
                seat.clientSave()
                done.append({'seat': number, 'commit': None})
            except GameError as error:
                done.append({'seat': number, 'commit': error.message})
                return      # nobody can go on without it
        turns = []
        write = SqliteGameRepository.write_turn

        def kept(self, number, record):
            row = {'record': json.loads(json.dumps(record)),
                   'rejected': {str(n): self.read_rejections(n) for n in players},
                   'events': {str(n): [
                       {key: value for key, value in each.items() if key != 'turn'}
                       for each in self.read_events(n, number)] for n in players},
                   'known': {str(n): self.read_known_types(n) for n in players}}
            if turns and turns[-1]['record']['turn'] == number:
                turns.pop()
            turns.append(row)
            return write(self, number, record)

        SqliteGameRepository.write_turn = kept
        try:
            server = Game(repository, 0)
            turn.resolve_when_ready(server)
        finally:
            SqliteGameRepository.write_turn = write
        print(written({'campaign': campaign_, 'done': done,
                       **({'tables': tables_of(home)} if tables else {})}))
        for row in [] if tables else turns:
            print(written(row))
    finally:
        shutil.rmtree(home)


def views(path, every):
    """What the record of a game shows each seat, of turns in `path`."""
    with open(path, encoding='utf-8') as file:
        rows = [json.loads(line) for line in file]
    game = []
    for line, row in enumerate(rows + [{'done': []}]):
        if 'done' in row:
            if game:
                records = [rows[at]['record'] for at in game]
                for player in (1, 2):
                    print(written({'kind': 'enemies', 'lines': game, 'viewer': player,
                                   'answer': replay.enemies_met(records, player)}))
            game = []
            continue
        game.append(line)
        if len(game) % every:
            continue
        for viewer, everything, known, seat in (
                (0, True, False, None), (0, True, True, 2), (0, True, True, None),
                (1, False, False, None), (2, False, True, None)):
            print(written({'kind': 'turn', 'line': line, 'viewer': viewer,
                           'all': everything, 'known': known, 'seat': seat,
                           'answer': replay.turn_view(
                               row['record'], viewer, everything, known=known, seat=seat)}))
        for viewer in (1, 2):
            print(written({'kind': 'seat', 'line': line, 'viewer': viewer,
                           'answer': replay.seat_view(row['record'], viewer)}))


def prices():
    """What a check of each program answers, and the table of costs."""
    from board_game_concept.http.app import create_app
    home = tempfile.mkdtemp()
    client = create_app(base_path=home).test_client()
    print(written({'kind': 'costs', 'answer': client.get('/_/program').get_json()}))
    wrong = ['', 'int main(void) {\n  x();\n}', 'int main(void) {\r\n  hold();\r\n}\r\n',
             'int main(void) {\n  return 1\n}\n', '\n\n', 'int main(void) { hold(); }\u2028\x0c// é\x85']
    for place, program in enumerate(programs() + wrong):
        asked = {'program': program, 'compute': place % 7}
        print(written({'kind': 'check', **asked,
                       'answer': client.post('/_/program/check', json=asked).get_json()}))
        try:
            said = replay.program_view({'name': 'T', **asked})
        except GameError as error:
            said = str(error)
        print(written({'kind': 'program', **asked, 'answer': said}))
    shutil.rmtree(home)


def listings():
    """The cards and doctrines each step unlocks."""
    for step in range(1, 17):
        unlocked = rule_program.unlocked_by(step)
        print(written({**campaign._entries(unlocked), 'doctrines': [
            dict(offered, sentences=[rule_program.sentence(rule)
                                     for rule in offered['rules']])
            for offered in rule_program.doctrines(unlocked)]}))


class Asking:
    """A client of the Python server that keeps what it asked and was told."""

    def __init__(self, home, test, **house):
        from board_game_concept.http.app import create_app
        self.client = create_app(base_path=home, **house).test_client()
        self.house = [house.get('multiplayer', True), house.get('one_player', False)]
        self.test, self.token, self.rows = test, '', []

    def ask(self, method, path, body=None):
        answer = self.client.open(
            path, method=method, **({} if body is None else {'json': body}),
            headers={'Authorization': f'Bearer {self.token}'})
        told = answer.get_json(silent=True)
        path, _, query = path.partition('?')
        self.rows.append({'house': self.house, 'method': method, 'path': path,
                          'query': query, 'body': '' if body is None else json.dumps(body),
                          'token': self.token, 'status': answer.status_code, 'answer': told})
        return told

    def sign_in(self, name):
        who = {'username': name, 'password': 'a long password'}
        self.ask('POST', '/accounts', who)
        self.token = self.ask('POST', '/sessions', who)['token']

    def written(self):
        return written({'test': self.test, 'rows': self.rows})


def win(a, level):
    """Fights a level with its reference army."""
    setup, at = campaign.reference_setup(level), f'/campaign/steps/{level.key}'
    if not level.reference:
        pass        # fought with the army there is, as it is proposed
    elif level.in_code:
        for held in (a.ask('GET', f'{at}/types').get('army') or {}).get('types', []):
            a.ask('DELETE', f"{at}/types/{held['name']}")
        for each in setup['types']:
            a.ask('POST', f'{at}/types', each)
    elif level.given is None:
        held = {each['name'] for each in a.ask('GET', '/campaign/army')['army']['types']}
        wanted = {each['name'] for each in setup['types']}
        for name in sorted(held - wanted):
            a.ask('DELETE', f'/campaign/army/{name}')
        for each in setup['types']:
            if each['name'] in held:
                a.ask('PUT', f"/campaign/army/{each['name']}", each)
            else:
                a.ask('POST', '/campaign/army', each)
    if level.reference:
        a.ask('PUT', f'{at}/formation', {'units': setup['units'], 'flag': setup['flag']})
    fought = a.ask('POST', f'{at}/fight').get('fight') or {'result': a.rows[-6:]}
    return fought


def walk(first, last):
    """The campaign won from its first level, each level looked at from all sides; what is asked
    before level `first` is asked too, but only what winning it takes."""
    home = tempfile.mkdtemp()
    a = Asking(home, f'levels {first} to {last}')
    a.sign_in('ada')
    for place, level in enumerate((list(campaign.played_in_order()) + [
            level for level in campaign.levels() if level not in campaign.played_in_order()])[:last], 1):
        looks, at = place >= first, f'/campaign/steps/{level.key}'
        setup = campaign.reference_setup(level)
        if looks:
            for path in (at, f'{at}/formation', f'/campaign/army?step={level.key}', '/campaign/army'):
                a.ask('GET', path)
            a.ask('POST', f'{at}/fight')
        fought = win(a, level)
        if not level.reference:
            continue
        assert fought['result'] == 'won', (level.key, fought['result'])
        if looks:
            a.ask('GET', f'{at}/fights/latest')
            turns = a.ask('GET', f'{at}/fights/first_win/turns')['turns']
            for turn_ in turns[::max(1, len(turns) // (30 if place < 9 else 5))]:
                a.ask('GET', f'{at}/fights/latest/turns/{turn_}' + ('?known=1' if turn_ % 2 else ''))
            for each in setup['types'][:2]:
                a.ask('GET', f"{at}/fights/latest/programs/{each['name']}")
                a.ask('GET', f"/campaign/army/{each['name']}/c?step={level.key}")
            a.ask('GET', at)
            a.ask('GET', '/campaign')
    a.ask('GET', '/campaign/saves')
    print(a.written())
    shutil.rmtree(home)


NAMES = ['Pawn', 'Lance', 'Keep', 'Scout', 'Érable', 'Runner', 'a b', '', 'None', 'Wall', 'x' * 40]


def muddle(seed):
    """Somebody trying everything on the campaign's pages, right and wrong."""
    draw = random.Random(f'muddle {seed}')
    home = tempfile.mkdtemp()
    a = Asking(home, f'muddle {seed}', one_player=draw.random() < .2, multiplayer=draw.random() < .8)
    a.sign_in('ada')
    order = campaign.played_in_order()
    won = draw.choice((0, 3, 8, 8, 12, 17, 24))
    stock = programs()
    if draw.random() < .3:
        a.ask('POST', f'/campaign/saves/{draw.randint(0, 4)}/play', {'hardcore': draw.random() < .6})
    for level in order[:won]:
        win(a, level)
    levels = [each.key for each in order[:won + 2]] + ['doctrine-advance', '99', 'hacker-1', 'hacker-2', 'basics-3', '1', '2']

    def rules():
        made = []
        for _ in range(draw.randint(0, 4)):
            whens, dos = ([each.id for each in rule_program.VOCABULARY if each.kind == kind]
                          for kind in (rule_program.CONDITION, rule_program.ACTION))
            made.append({'when': some(draw.choice(whens)), 'do': some(draw.choice(dos))})
        return made

    def some(card):
        card = card if isinstance(card, str) else card.id
        return {'id': card, **({'value': draw.choice((1, 2, 3, 0, 99, 'step_and_strike', 'north', 'Pawn', None))}
                               if draw.random() < .6 else {})}

    def made_up():
        body = {'name': draw.choice(NAMES), 'symbol': draw.choice('plk!#éxyz') if draw.random() < .9 else draw.choice(('', 'ab', ' ', '.')),
                'attack': draw.choice((1, 2, 5, 9, 0, 40, -1, 'x', 200)), 'health': draw.choice((1, 3, 6, 20, 0)),
                'energy': draw.choice((0, 10, 14, 30, 1000)), 'compute': draw.choice((0, 1, 2, 4, 11))}
        if draw.random() < .8:
            body['rules'] = rules() if draw.random() < .7 else 'none'
        for key in list(body):
            if draw.random() < .05:
                del body[key]
        if draw.random() < .3:
            body['sprite'] = draw.choice(('wall', 'pawn', 'nothing', 3))
        if draw.random() < .3:
            body['step'] = draw.choice(levels)
        if draw.random() < .3:
            body['exact'] = draw.random() < .7
        return body

    def coded():
        body = dict(made_up(), program=draw.choice(stock + ['int main(void) { hold(); }', 'int main(', '', 7]))
        body.pop('rules', None)
        return body

    for _ in range(70):
        level, name = draw.choice(levels), draw.choice(NAMES[:6])
        at = f'/campaign/steps/{level}'
        about = draw.choice(('', '', f'?step={level}'))
        formation = (a.ask('GET', f'{at}/formation') or {}).get('formation') or {}
        units = formation.get('units') or []
        held = [each['name'] for each in units] + ['pawn1', 'nobody']
        x, y = draw.choice((0, 3, 7, 8, 15, 16, 'a', None)), draw.choice((8, 9, 12, 14, 15, 3, -1))
        kinds = [each['name'] for each in (a.ask('GET', f'/campaign/army?step={level}').get('army') or {}).get('types', [])] + NAMES[:2]
        what = draw.choice((
            lambda: a.ask('GET', '/campaign'), lambda: a.ask('GET', at),
            lambda: a.ask('GET', '/campaign/vocabulary'),
            lambda: a.ask('POST', '/campaign/army', made_up()),
            lambda: a.ask('POST', '/campaign/army', made_up()),
            lambda: a.ask('PUT', f'/campaign/army/{draw.choice(kinds)}', made_up()),
            lambda: a.ask('PUT', f'/campaign/army/{draw.choice(kinds)}', made_up()),
            lambda: a.ask('DELETE', f'/campaign/army/{draw.choice(kinds)}{about}'),
            lambda: a.ask('POST', f'/campaign/army/{draw.choice(kinds)}/everywhere'),
            lambda: a.ask('GET', f'/campaign/army/{draw.choice(kinds)}/c{about}'),
            lambda: a.ask('GET', f'/campaign/army/{draw.choice(kinds)}/machine{about}'),
            lambda: a.ask('POST', '/campaign/rules/check', {'design': made_up(), 'rules': rules(), **({'step': level} if about else {})}),
            lambda: a.ask('POST', f'{at}/ready'),
            lambda: a.ask('POST', f'{at}/formation/units', {'type': draw.choice(kinds), 'x': x, 'y': y}),
            lambda: a.ask('POST', f'{at}/formation/units', {'type': draw.choice(kinds), 'x': draw.randint(0, 15), 'y': draw.randint(8, 15)}),
            lambda: a.ask('PUT', f'{at}/formation/units/{draw.choice(held)}', {'x': x, 'y': y}),
            lambda: a.ask('DELETE', f'{at}/formation/units/{draw.choice(held)}'),
            lambda: a.ask('PUT', f'{at}/formation/flag', {'unit': draw.choice(held)}),
            lambda: a.ask('DELETE', f'{at}/formation'),
            lambda: a.ask('PUT', f'{at}/formation', {'units': [{'type': draw.choice(kinds), 'x': draw.randint(0, 15), 'y': draw.randint(7, 15), 'name': f'u{i}'} for i in range(draw.randint(0, 5))], 'flag': draw.choice(('u0', 'u1', None))}),
            lambda: a.ask('POST', f'{at}/fight'), lambda: a.ask('POST', f'{at}/fight'),
            lambda: a.ask('GET', f"{at}/fights/{draw.choice(('latest', 'first_win', 'other'))}"),
            lambda: a.ask('GET', f"{at}/fights/latest/turns/{draw.choice((0, 1, 5, 900))}"),
            lambda: a.ask('GET', f'{at}/fights/latest/programs/{draw.choice(kinds)}'),
            lambda: a.ask('GET', f'{at}/types'), lambda: a.ask('POST', f'{at}/types', coded()),
            lambda: a.ask('PUT', f'{at}/types/{name}', coded()),
            lambda: a.ask('DELETE', f'{at}/types/{name}'),
            lambda: a.ask('POST', f'{at}/types/from/{name}'),
            lambda: a.ask('GET', '/campaign/saves'),
            lambda: a.ask('GET', f"/campaign?save={draw.choice((1, 2, 'x', -1))}"),
            lambda: a.ask('POST', f'/campaign/saves/{draw.randint(0, 4)}/play', draw.choice((None, {'hardcore': True}, {}, {'hardcore': 3}, [])))
            if draw.random() < .2 else None,
            lambda: a.ask('DELETE', f'/campaign/saves/{draw.randint(0, 4)}' + draw.choice(('', '?save=2')))
            if draw.random() < .2 else None,
        ))
        what()
    print(a.written())
    shutil.rmtree(home)


def main():
    kind, *rest = sys.argv[1:]
    if kind == 'fights':
        stock = programs()
        for seed in range(*map(int, rest)):
            fight(seed, stock)
    elif kind == 'cards':
        for seed in range(*map(int, rest)):
            cards(seed)
    elif kind == 'matches':
        stock = programs()
        for seed in range(*map(int, rest)):
            match(seed, stock)
    elif kind == 'stores':
        stock = programs()
        for seed in range(*map(int, rest)):
            match(seed, stock, tables=True)
    elif kind == 'views':
        views(rest[0], int(rest[1]))
    elif kind == 'prices':
        prices()
    elif kind == 'listings':
        listings()
    elif kind == 'walk':
        walk(*map(int, rest))
    elif kind == 'muddles':
        for seed in range(*map(int, rest)):
            muddle(seed)


if __name__ == '__main__':
    main()
