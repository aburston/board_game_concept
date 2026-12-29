"""The campaign, served.

Every route here is under `/campaign` and is answered for the account the
request's token proves: there is no game number in any of them, and no way
to name another account's campaign. The observer, which is shared between
people, has none and is refused.

Nothing is decided here. Each route asks `service.campaign` and answers what
it said; a refusal is `{'error': ...}` with the status the game routes give
the same kind of refusal - 401 for a request that proves no account, 403 for
the observer, 404 for a step or a kept fight that does not exist, 400 for
anything the campaign or the game refuses, 409 for a campaign somebody has
held too long.

An account has three saves and these are about the one being played. `?save=`
on any of them is the id of the one that is meant, and where that is not being
played any more the answer is 409 with `save_changed`.

A type's C and its machine code are answered only by the two routes that
name them. The army, the rule check and the briefing answer neither. The types
of a level of Hacker are answered with the C their player wrote.
"""

from flask import jsonify, request

from ..service import accounts
from ..service import campaign as campaign_service
from ..service.errors import GameError, NoSuchGame
from ..storage.campaign_store import make_campaign_store
from .auth import require_account, store


PREFIX = '/campaign'


def register_routes(app):
    """Mount the campaign's routes on this app."""

    def _campaign():
        """The campaign of whoever is asking, or a refusal."""
        return _of(_meant())

    def _of(save):
        account = require_account()
        accounts.require_usable(account)
        return campaign_service.for_account(
            make_campaign_store(app.config['BACKEND'],
                                app.config['BASE_PATH']),
            account, backend=app.config['BACKEND'], save=save)

    def _meant():
        """The id of the save the request says it is about, or None."""
        save = request.args.get('save')
        if save is None:
            return None
        if not save.isdecimal():
            raise GameError('a save is meant by its id, a whole number')
        return int(save)

    def _body():
        body = request.get_json(silent=True)
        if not isinstance(body, dict):
            raise GameError('the request needs a JSON object')
        return body

    def _rules(body):
        rules = body.get('rules')
        if rules is not None and not isinstance(rules, list):
            raise GameError('rules are a list')
        return rules

    # --- the saves

    @app.get(f'{PREFIX}/saves')
    def list_saves():
        """The three saves: which is being played, and of each whether it is
        empty, how far it has got and its stars. Nothing is begun by it."""
        return jsonify({'saves': _of(None).saves()})

    @app.post(f'{PREFIX}/saves/<int:number>/play')
    def play_save(number):
        """Play a save from now on, begun if it is empty: as a hardcore one
        where the body says `hardcore`."""
        hardcore = (_body() if request.data else {}).get('hardcore')
        if hardcore is not None and not isinstance(hardcore, bool):
            raise GameError('hardcore is true or false')
        return jsonify({'saves': _of(None).play(number, hardcore)})

    @app.delete(f'{PREFIX}/saves/<int:number>')
    def clear_save(number):
        """Empty a save for good. `?save=` is the id the caller saw in it."""
        return jsonify({'saves': _of(None).clear(number, _meant())})

    # --- the campaign

    @app.get(PREFIX)
    def read_campaign():
        """The ladder: every step won, open or not yet open, with what has
        been scored on it, and what the campaign has unlocked."""
        return jsonify({'campaign': _campaign().overview()})

    # --- the army

    @app.get(f'{PREFIX}/army')
    def read_army():
        """The army's types with their rules and what they cost, and how
        many types it may hold. `?step=` is the level whose formation the cards are
        priced for."""
        return jsonify({'army': _campaign().army_view(
            key=request.args.get('step'))})

    @app.post(f'{PREFIX}/army')
    def add_type():
        campaign = _campaign()
        body = _body()
        held = campaign.add_type(body, _rules(body))
        return jsonify({'type': held}), 201

    @app.put(f'{PREFIX}/army/<name>')
    def change_type(name):
        """Change a type's name, symbol, sprite, statistics or rules; what
        the body does not name is left as it was. `step` is the step it is
        changed on, which is given a version of its own where another uses
        the type; without it the type is changed for every step."""
        campaign = _campaign()
        body = _body()
        step = body.get('step')
        held = campaign.change_type(
            name, body, _rules(body), step=None if step is None else str(step),
            exact=body.get('exact') is True)
        return jsonify({'type': held})

    @app.post(f'{PREFIX}/army/<name>/everywhere')
    def put_everywhere(name):
        """Put a version's design into the one it was made from, for every
        step that uses either."""
        return jsonify({'type': _campaign().put_everywhere(name)})

    @app.delete(f'{PREFIX}/army/<name>')
    def remove_type(name):
        """Remove a type: from the step `?step=` names, or from every one."""
        left = _campaign().remove_type(name, step=request.args.get('step'))
        return jsonify({'removed': name, 'left': left})

    @app.get(f'{PREFIX}/army/<name>/c')
    def read_c(name):
        """The C a type's rules became, line by line with what each line
        costs and which lines each rule stands on. Only here. `?step=` is the
        level whose formation it is for."""
        view = _campaign().program(name, key=request.args.get('step'))
        view.pop('machine', None)
        return jsonify({'program': view})

    @app.get(f'{PREFIX}/army/<name>/machine')
    def read_machine(name):
        """The machine code a type's C compiled to. Only here."""
        view = _campaign().program(name, key=request.args.get('step'))
        return jsonify({'type': name, 'machine': view.get('machine')})

    @app.get(f'{PREFIX}/vocabulary')
    def read_vocabulary():
        """The conditions and actions this campaign has unlocked, and the
        stock doctrines it may start a rule list from."""
        return jsonify({'vocabulary': _campaign().vocabulary()})

    @app.post(f'{PREFIX}/rules/check')
    def check_rules():
        """What a rule list would cost a type of these statistics: each
        rule's sentence and price, the most a turn can cost and the cap.
        `step` is the level whose formation it is for. Nothing is kept."""
        campaign = _campaign()
        body = _body()
        design = body.get('design')
        if not isinstance(design, dict):
            raise GameError('the check needs a design')
        step = body.get('step')
        return jsonify({'price': campaign.check_rules(
            design, _rules(body), None if step is None else str(step))})

    # --- a step

    @app.get(f'{PREFIX}/steps/<key>')
    def read_briefing(key):
        return jsonify({'briefing': _campaign().briefing(key)})

    @app.post(f'{PREFIX}/steps/<key>/ready')
    def take_ready(key):
        """Add the types a level offers ready made, in its formation."""
        return jsonify({'types': _campaign().take_ready(key)}), 201

    # --- the types of a level of Hacker, which are its own

    def _program(body):
        program = body.get('program')
        if program is not None and not isinstance(program, str):
            raise GameError('a program is text')
        return program

    @app.get(f'{PREFIX}/steps/<key>/types')
    def read_own_types(key):
        """A level of Hacker's types with their programs, how many it may
        hold, and the types of the army that may be brought in."""
        return jsonify({'army': _campaign().own_types(key)})

    @app.post(f'{PREFIX}/steps/<key>/types')
    def add_own_type(key):
        """Add a type to a level of Hacker: a design and its `program`."""
        campaign = _campaign()
        body = _body()
        return jsonify({'type': campaign.add_own_type(
            key, body, _program(body))}), 201

    @app.post(f'{PREFIX}/steps/<key>/types/from/<name>')
    def bring_in_type(key, name):
        """Add a copy of a type of the army, with the C its cards become."""
        return jsonify({'type': _campaign().bring_in(key, name)}), 201

    @app.put(f'{PREFIX}/steps/<key>/types/<name>')
    def change_own_type(key, name):
        """Change a type of a level of Hacker; what the body does not name is
        left as it was. A program is kept whether or not it compiles."""
        campaign = _campaign()
        body = _body()
        return jsonify({'type': campaign.change_own_type(
            key, name, body, _program(body))})

    @app.delete(f'{PREFIX}/steps/<key>/types/<name>')
    def remove_own_type(key, name):
        """Take a type out of a level of Hacker, and its units with it."""
        _campaign().remove_own_type(key, name)
        return jsonify({'removed': name})

    @app.get(f'{PREFIX}/steps/<key>/formation')
    def read_formation(key):
        return jsonify({'formation': _campaign().formation(key)})

    @app.put(f'{PREFIX}/steps/<key>/formation')
    def arrange_formation(key):
        """Replace a step's formation whole."""
        campaign = _campaign()
        body = _body()
        units = body.get('units')
        if not isinstance(units, list) or not all(
                isinstance(unit, dict) and 'type' in unit
                for unit in units):
            raise GameError('a formation is a list of units, each with a '
                            'type and a square')
        return jsonify({'formation': campaign.arrange(
            key, [dict(unit, x=unit.get('x'), y=unit.get('y'))
                  for unit in units], body.get('flag'))})

    @app.delete(f'{PREFIX}/steps/<key>/formation')
    def propose_formation(key):
        """Put a step's formation back to what the campaign proposes."""
        return jsonify({'formation': _campaign().propose(key)})

    @app.post(f'{PREFIX}/steps/<key>/formation/units')
    def place_unit(key):
        campaign = _campaign()
        body = _body()
        return jsonify({'formation': campaign.place(
            key, str(body.get('type') or ''), body.get('x'),
            body.get('y'))}), 201

    @app.put(f'{PREFIX}/steps/<key>/formation/units/<unit>')
    def move_unit(key, unit):
        campaign = _campaign()
        body = _body()
        return jsonify({'formation': campaign.move(
            key, unit, body.get('x'), body.get('y'))})

    @app.delete(f'{PREFIX}/steps/<key>/formation/units/<unit>')
    def take_back_unit(key, unit):
        return jsonify({'formation': _campaign().take_back(key, unit)})

    @app.put(f'{PREFIX}/steps/<key>/formation/flag')
    def choose_flag(key):
        campaign = _campaign()
        body = _body()
        return jsonify({'formation': campaign.set_flag(
            key, str(body.get('unit') or ''))})

    # --- fighting, and watching what was fought

    @app.post(f'{PREFIX}/steps/<key>/fight')
    def fight_step(key):
        """Fight a step with its formation as it stands. Answered when the
        fight is over: how it ended, what it scored and what it opened."""
        return jsonify({'fight': _campaign().fight(key)})

    @app.get(f'{PREFIX}/steps/<key>/fights/<which>')
    def read_fight(key, which):
        return jsonify({'fight': _campaign().kept_fight(key, which)})

    @app.get(f'{PREFIX}/steps/<key>/fights/<which>/turns')
    def list_fight_turns(key, which):
        fight = _campaign().kept_fight(key, which)
        return jsonify({'turns': fight['turns']})

    @app.get(f'{PREFIX}/steps/<key>/fights/<which>/turns/<int:turn>')
    def read_fight_turn(key, which, turn):
        """One turn of a kept fight as its account may read it, each of its
        own units' traces saying what the turn did with every rule.
        `?known=1` draws the board from the army's own map instead."""
        known = request.args.get('known') in ('1', 'true', 'yes')
        return jsonify({'turn': _campaign().kept_turn(
            key, which, turn, known=known)})

    @app.get(f'{PREFIX}/steps/<key>/fights/<which>/programs/<type_name>')
    def read_fight_program(key, which, type_name):
        """A type's listing as a kept fight was fought with it: the
        account's own types, and no opposing type's."""
        campaign = _campaign()
        try:
            view = campaign.kept_program(key, which, type_name)
        except NoSuchGame:
            raise
        except GameError as error:
            # as a game's own route answers a type the seat does not hold
            return jsonify({'error': str(error)}), 404
        return jsonify({'program': view})
