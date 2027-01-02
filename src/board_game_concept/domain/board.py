import copy

from .square import Empty
from .events import Event, owners
from .unit import (UnitType, resolveCollision, resolveContest)
from .army_map import ArmyMap
from . import placement
from . import program as controller


def squares_apart(one, other):
    """How many squares lie between two units, a diagonal counting as one."""
    return max(abs(one.x - other.x), abs(one.y - other.y))


class _Grid:
    """What each square of the board holds, addressed as grid[x, y].

    A unit is handed this object when it is placed and moves itself between
    squares through it, so it stays a plain mapping with no behaviour of its
    own.
    """

    def __init__(self, size_x, size_y):
        self.size_x = size_x
        self.size_y = size_y
        self._squares = {}

    def __getitem__(self, key):
        return self._squares.get(key, Empty())

    def __setitem__(self, key, value):
        self._squares[key] = value


# the smallest and the largest a board may be, either way
MIN_SIZE = 2
MAX_SIZE = 16

# a flag heals the hurt units of its army that end a turn within HEAL_REACH
# squares of it, diagonals counting as one: one health each, at one of its
# supply each. An enemy within HEAL_BLOCK squares of it stops it
HEAL_REACH = 2
HEAL_BLOCK = 2

# what a flag has to heal with as play begins and the most it ever has, and
# how many turns it takes to get one back once it is short of that. Small and
# slow on purpose: where the supply was large or refilled quickly, staying at
# home and waiting beat everything else
SUPPLY = 9
REFILL = 16


# Board
#   size_x: board size x
#   size_y: board size y


class Board:
    def __init__(self, size_x, size_y):
        self.size_x = size_x
        assert isinstance(size_x, int), "size_x must be an integer value"
        assert (
            MIN_SIZE <= size_x <= MAX_SIZE
        ), f"size_x must be a value from {MIN_SIZE} to {MAX_SIZE}"

        self.size_y = size_y
        assert isinstance(size_y, int), "size_x must be an integer value"
        assert (
            MIN_SIZE <= size_y <= MAX_SIZE
        ), f"size_y must be a value from {MIN_SIZE} to {MAX_SIZE}"

        self.board = _Grid(size_x, size_y)
        for x in range(0, size_x):
            for y in range(0, size_y):
                self.board[x, y] = Empty()

        self.units = []
        self.unit_dict = {}
        self.types = {}
        # what each army knows of the board, by player number: kept here
        # because it is updated by the resolution and read by the controllers
        # the resolution runs, and nowhere else
        self.maps = {}
        # the number of the last turn resolved on this board; the next
        # `commit` resolves the one after unless told otherwise
        self.turn = 0
        # what every controller did on the last turn resolved, as plain
        # records, for whoever keeps the record of the game
        self.traces = []
        # whose flag had fallen when the turn now being resolved began, read
        # once at the top of `commit`. Empty between resolutions, so a board
        # that has never been committed answers "nobody is out" rather than
        # answering nothing at all
        self.out = set()
        # whether an enemy flag has to be found. Fixed when a game is made
        # and the same for everybody in it
        self.flags_hidden = False
        # what each flag has left to heal with, by player number, as
        # [supply, turns since it was last full or last refilled]. A full
        # supply counts no turns, so a board at rest is one that repeats
        self.supplies = {}

    def add(
            self,
            player,
            x,
            y,
            name,
            unit_type,
            health=None,
            energy=None,
            destroyed=False,
            on_board=True,
            restoring=False):
        """Put a unit on the board, either as a deployment or as a restore.

        Everything that can refuse the placement is checked before anything is
        registered, so a refused placement leaves the board exactly as it was.
        It used to append the unit and then check its name, which left a unit
        nothing could reach behind every refusal - and the next turn deployed
        it.
        """
        assert (
            x >= 0 and x < self.size_x and y >= 0 and y < self.size_y
        ), f"coordinates ({x}, {y}) are out of bounds for this board"
        # a brand new unit may only be deployed onto a free square. Restoring a
        # saved game is not a deployment: it puts back whatever was there,
        # including a square more than one unit ended up sharing
        assert (
            restoring or self.squareIsFree(x, y)
        ), f"can't deploy {name} at ({x}, {y}), that square is occupied"
        existing = self.findUnit(name, player)
        assert (
            restoring or existing is None
        ), f"unit {name} already exists for player {player.number}"

        # restoring a unit the board already holds for this player is not a
        # second unit: a player can be told about the same unit more than once,
        # so put the saved state back into the unit that is already there
        # rather than refusing the whole load
        if restoring and existing is not None:
            self.types.setdefault(player.number, {})[unit_type.name] = unit_type
            existing.vacate()
            if health is not None:
                existing.setHealth(health)
            if energy is not None:
                existing.setEnergy(energy)
            existing.setDestroyed(destroyed)
            existing.setOnBoard(on_board)
            self._settle(existing, x, y)
            return self.units.index(existing) + 1

        # nothing below here can refuse the placement
        self.types.setdefault(player.number, {})[unit_type.name] = unit_type
        # make a shallow copy of the unit type to create a new unit instance
        unit = copy.copy(unit_type)
        unit.setName(name)
        unit.setPlayer(player)
        # a ref to the board into the unit, plus the size
        unit.setBoard(self.board, self.size_x, self.size_y)
        if health is not None:
            unit.setHealth(health)
        if energy is not None:
            unit.setEnergy(energy)
        # needed when loading ongoing games
        unit.setDestroyed(destroyed)
        unit.setOnBoard(on_board)
        # a unit is a copy of a type, and a type's state is INITIAL, which means
        # "waiting to be deployed". A deployment is exactly that and is placed
        # when the turn resolves; a restore is not, and is put back here and now
        unit.state = UnitType.NOP if restoring else UnitType.INITIAL
        unit.direction = UnitType.NONE
        unit.seen_by = []
        unit.sighted_by = []
        unit.moved_from = None
        # a controller's state of its own: the copy above would share the
        # type's memory and inbox with every other unit of the type
        unit.resetController()
        self._settle(unit, x, y)
        self.units.append(unit)
        self.unit_dict.setdefault(name, []).append(unit)
        # return the unit id
        return len(self.units)

    def _settle(self, unit, x, y):
        """Give a unit its coordinates, and the square if it is standing on it.

        A deployment is not settled onto the board here: it takes its square
        when the turn resolves. A restored unit already holds its square, and a
        destroyed one holds none.
        """
        unit.setCoords(x, y)
        if unit.state == UnitType.INITIAL or unit.destroyed or not unit.on_board:
            return
        occupant = self.board[x, y]
        if type(occupant) is Empty:
            self.board[x, y] = unit
        elif type(occupant) is list:
            if unit not in occupant:
                occupant.append(unit)
        elif occupant is not unit:
            self.board[x, y] = [occupant, unit]

    def rows(self):
        """The squares of the board, row by row, as whatever occupies them.

        A square holds an Empty, a unit, or - while a contest is unresolved -
        a list of the units on it. Deciding what any of those should look like
        belongs to whoever is displaying the board, not here.
        """
        return [[self.board[x, y] for x in range(self.size_x)]
                for y in range(self.size_y)]

    def getUnitByName(self, name, player=None):
        if player is None:
            assert name in self.unit_dict, f"Unit {name} does not exist"
            return self.unit_dict[name]
        else:
            assert name in self.unit_dict, f"Unit {name} does not exist"
            for unit in self.unit_dict[name]:
                if unit.player == player:
                    return [unit]
            assert False, (
                f"unit {name} does not exist for player {player.number}"
            )

    def flagOf(self, player_number):
        """The unit carrying this player's flag, or None if none does.

        Read off the board rather than from a list a player record keeps: a
        record naming a unit the board does not hold has to be reconciled by
        somebody, and the reconciliation is where the bug lives. Here, a game
        restored from storage cannot contradict itself.
        """
        for unit in self.units:
            if unit.flag and unit.player is not None \
                    and unit.player.number == player_number:
                return unit
        return None

    def flagFallen(self, player_number):
        """Whether this player designated a carrier and it has been destroyed.

        False for a player who has designated nobody, which during setup is
        every player: a setup is refused until one of their units carries it,
        so by the time a turn is resolved there is one to lose.
        """
        carrier = self.flagOf(player_number)
        return carrier is not None and carrier.destroyed

    def flagBearers(self):
        """Every flag on the board, by the number of the player it belongs to.

        Sorted by player number so that what is published from it is in a
        settled order rather than in whichever order the units happen to be
        held in.
        """
        found = {}
        for unit in self.units:
            if unit.flag and unit.player is not None:
                found.setdefault(unit.player.number, unit)
        return dict(sorted(found.items()))

    # the unit this player holds by this name, or None if it holds no such
    # unit. Unlike getUnitByName this answers rather than asserting, so callers
    # can ask whether a unit is already known
    def findUnit(self, name, player):
        for unit in self.unit_dict.get(name, []):
            if unit.player == player:
                return unit
        return None

    def getUnitById(self, index):
        assert (
            isinstance(index, int)
            and index >= 0
            and index < len(self.units)
        ), f"Unit {index} does not exist"
        return self.units[index]

    def getUnitByCoords(self, x, y):
        return self.board[x, y]

    # a square is free when nothing holds it and nothing is waiting to deploy
    # onto it, which matters because deployments are only placed on the board
    # when the turn is resolved
    def take_back(self, unit):
        """Take a unit that has never been played off the board entirely.

        Taking one back leaves no trace of it, which is what lets a player
        change their mind during setup: `add unit` and then this is the same
        as never having typed either. The square it stood on falls free and
        its name can be used again.

        **When** this is allowed is the service layer's to decide, not the
        board's - it is a rule about setup being open, and a board holds no
        opinion about that. What is refused here is the one thing that would
        be nonsense whatever the caller believes: erasing a casualty. A
        destroyed unit is kept as a record for ever (`combat-resolution`),
        so it is never taken back.
        """
        assert not unit.destroyed, (
            f"{unit.name} is a casualty and is kept as one, not taken back")
        # clears the square if it is standing on one. A client settles its own
        # deployment onto its own board at once, so during setup it usually is
        unit.vacate()
        self.units = [each for each in self.units if each is not unit]
        held = self.unit_dict.get(unit.name, [])
        remaining = [each for each in held if each is not unit]
        if remaining:
            self.unit_dict[unit.name] = remaining
        else:
            self.unit_dict.pop(unit.name, None)
        unit.setOnBoard(False)

    def squareIsFree(self, x, y):
        if not (type(self.board[x, y]) is Empty):
            return False
        for unit in self.units:
            if (unit.state == UnitType.INITIAL
                    and unit.on_board
                    and not unit.destroyed
                    and unit.x == x
                    and unit.y == y):
                return False
        return True

    def commit(self, turn=None):
        """Resolve the turn, and report what happened while doing it.

        Six phases: every awake controller runs against the board as the
        turn began and gives its unit's order, then units waiting to be
        deployed are placed, then every move is planned against that same
        board and applied together, then every square more than one unit
        finished in is fought out, then every unit still standing recovers
        `REST_GAIN` energy, whatever it did, and then each flag heals the
        hurt units around it. What every unit sees is settled after that.

        `turn` is the number of the turn being resolved, which the sensors
        report and the map stamps; left out, it is the one after the last
        this board resolved.

        Movement used to be each unit resolving itself against a live board, so
        what a unit found at its destination depended on who had already moved.
        The same orders could produce different outcomes, and two units ordered
        at each other walked straight through one another.

        The events come back in the order they occurred. Nothing here decides
        whether they are shown, logged or dropped.
        """
        events = []
        if turn is None:
            turn = self.turn + 1
        # whose flag had already fallen when the turn began. A unit of theirs
        # is terrain for the whole of this resolution: it thinks nothing,
        # plans no move and lands no attack, and being read once here rather
        # than per unit is what stops a flag falling mid-turn from silencing
        # an army that was still in the game when the turn started
        self.out = {number for number in self._playerNumbers()
                    if self.flagFallen(number)}
        for unit in self.units:
            unit.woken = False

        # the controllers, against the board as the turn began: the previous
        # turn's contacts are still on every unit, which is what `CONTACT`
        # reads, so they are cleared after the thinking and not before
        self._think(events, turn)

        # clear who met and who sighted each unit on the board, and the square
        # it came from on the previous turn
        for unit in self.units:
            if unit.on_board:
                unit.seen_by = []
                unit.sighted_by = []
                unit.moved_from = None
        # who has struck whom, for the whole turn rather than for one square.
        # A unit strikes each other unit once a turn, and a turn holds more
        # than one exchange now: a contest nobody won sends its movers back
        # into whoever took the square behind them, which is a second fight
        struck = set()

        self._deploy(events)
        pairs, free = self._move(events)
        self._fight(events, pairs, free, struck)
        self._rest(events)
        self._heal(events)
        self._look()
        # what every army learned this turn, from where its units stand and
        # what they fought or saw; read by the controllers next turn and never
        # this
        for number in self._playerNumbers():
            self.maps.setdefault(number, ArmyMap()).observe(
                self.units, number, turn, self.seenBy(number),
                find_flags=self.flags_hidden)
        self._wake(events)
        self._reportFallenFlags(events)
        self.turn = turn
        return events

    def settle(self):
        """Place the units waiting to be deployed, and nothing else.

        What a client does to its own board the moment a unit is deployed,
        so that the unit is seen standing on its square at once. Nothing
        thinks, moves, fights or rests: those are the turn's, and a turn is
        resolved by `commit`. Setup is not a turn, which is why a scout
        deployed during setup does not walk off before the game has begun.
        """
        events = []
        self._deploy(events)
        return events

    # ------------------------------------------------------------ thinking

    def _think(self, events, turn):
        """Run every awake controller against the board as the turn began.

        One snapshot per army, built before any controller runs, so that no
        controller sees another's order, message or move from this turn.
        Messages said this turn are delivered after every controller has
        run, in a settled order, and are read next turn.
        """
        self.traces = []
        snapshots = {}
        pending = []
        flags = {number: (unit.x, unit.y)
                 for number, unit in self.flagBearers().items()
                 if unit.on_board and not unit.destroyed}
        standing = [unit for unit in self.units
                    if unit.on_board and not unit.destroyed
                    and unit.state != UnitType.INITIAL]
        by_player = {}
        for unit in standing:
            by_player.setdefault(unit.player.number, {})[unit.name] = (
                unit.x, unit.y)
        # considered in a settled order. Nothing a controller does is visible
        # to another until next turn, so the order cannot matter; it is
        # settled anyway, so the trace reads the same every time
        for unit in sorted(standing, key=lambda u: (u.player.number, u.name)):
            if unit.type_compute <= 0 or unit.program is None:
                continue
            number = unit.player.number
            if self.isOut(number):
                continue
            if unit.asleep > 0:
                unit.asleep -= 1
                self._trace(events, unit, slept=True)
                continue
            if number not in snapshots:
                snapshots[number] = controller.Snapshot(
                    turn, self.size_x, self.size_y, number,
                    by_player.get(number, {}), flags,
                    self.maps.setdefault(number, ArmyMap()),
                    edge=self._edge(number),
                    known_flags=self.knownFlags(number),
                    supply=self.supplyOf(number))
            me = {
                'x': unit.x, 'y': unit.y, 'health': unit.health,
                'energy': unit.energy, 'flag': unit.flag,
                'number': self._numberAmongType(unit),
            }
            result = controller.run(
                unit.program, snapshots[number], me, self._contact(unit),
                unit.memory, unit.inbox, unit.type_compute, unit.energy,
                unit.meter)
            unit.energy -= result.charged
            unit.meter = result.meter
            if result.order == 'hold':
                unit.hold()
            elif result.order is not None:
                unit.move(result.order)
            if result.sleep:
                unit.asleep = result.sleep
            dropped = []
            for sequence, (to, *words) in enumerate(result.said):
                recipients = self._recipients(unit, to)
                if not recipients:
                    dropped.append([to, *words])
                    continue
                for recipient in recipients:
                    pending.append((turn, unit.name, sequence, recipient,
                                    tuple(words)))
            self._trace(events, unit, result=result, dropped=dropped)
        # delivered in a settled order: the turn sent, the sender's name, and
        # the order the sender said them
        for turn_sent, sender, sequence, recipient, words in sorted(
                pending, key=lambda m: (m[0], m[1], m[2], m[3].name)):
            recipient.inbox.append(words)

    def _recipients(self, sender, to):
        """The friendly controllers a message reaches, or none."""
        number = sender.player.number
        friends = [unit for unit in self.units
                   if unit.player is not None
                   and unit.player.number == number
                   and unit.on_board and not unit.destroyed
                   and unit.type_compute > 0]
        if to == 'all':
            return [unit for unit in friends if unit is not sender]
        return [unit for unit in friends if unit.name == to]

    def _numberAmongType(self, unit):
        """This unit's place, from 0, among its type's units in name order.

        Counted over every unit of the type the player has had, destroyed or
        not, so a number does not change as units fall.
        """
        names = sorted(other.name for other in self.units
                       if other.player is not None
                       and other.player.number == unit.player.number
                       and other.type_name == unit.type_name)
        return names.index(unit.name)

    def _edge(self, number):
        """The row of this player's own edge of the board: 0 for the player
        placed nearer row 0 and the last row for the other, as the placement
        halves have it. A tie for the nearest square is settled towards it,
        so the two seats of a mirror make mirrored choices."""
        numbers = {u.player.number for u in self.units if u.player is not None}
        rows = placement.rows(number, numbers, self.size_y)
        return 0 if rows and rows[0] == 0 else self.size_y - 1

    def _contact(self, unit):
        """The enemy this unit fought last turn, nearest first, or None."""
        enemies = [seen for seen in unit.seen_by
                   if seen.player is not None
                   and seen.player.number != unit.player.number
                   and seen.on_board and not seen.destroyed]
        if not enemies:
            return None
        square = controller.nearest_of(
            [(seen.x, seen.y) for seen in enemies], (unit.x, unit.y),
            self._edge(unit.player.number))
        seen = next(e for e in enemies if (e.x, e.y) == square)
        return (seen.x, seen.y, seen.type_attack, seen.type_health)

    def _trace(self, events, unit, result=None, dropped=(), slept=False):
        """Record what a controller did, for its owner and the observer."""
        trace = {
            'unit': unit.name,
            'player': unit.player.number,
            'slept': slept,
            'woken': False,
            'ticks': 0 if result is None else result.ticks,
            'energy': 0 if result is None else result.charged,
            'order': None if result is None else result.order,
            'said': [] if result is None else [list(m) for m in result.said],
            'dropped': list(dropped),
            'sleep': None if result is None else result.sleep,
            'halted': None if result is None else result.halted,
            'halted_word': None if result is None else result.halted_word,
            # the source lines the run went through, in order of line and
            # not of running: a list, so that it is stored as plain numbers
            'ran': [] if result is None else sorted(result.ran),
        }
        self.traces.append(trace)
        unit.trace = trace

    def _look(self):
        """Record which enemies ended the turn with each unit in sight.

        Read off where the turn left every unit, so it is the same whatever
        order they are held in. Each unit sees as far as its own type does,
        so one may see another that does not see it. Kept apart from
        `seen_by`, which is who was fought: what `CONTACT` answers and what
        wakes a sleeper is a fight, and seeing is not one.
        """
        standing = [unit for unit in self.units
                    if unit.on_board and not unit.destroyed
                    and unit.player is not None]
        for unit in standing:
            unit.sighted_by = [
                other for other in standing
                if other.player.number != unit.player.number
                and squares_apart(other, unit) <= other.type_sight]

    def seenBy(self, player_number):
        """Every square this player's units see or stand on, as the board is."""
        seen = set()
        for unit in self.units:
            if (not unit.on_board or unit.destroyed or unit.player is None
                    or unit.player.number != player_number):
                continue
            reach = unit.type_sight
            seen.update(
                (x, y)
                for x in range(max(0, unit.x - reach),
                               min(self.size_x, unit.x + reach + 1))
                for y in range(max(0, unit.y - reach),
                               min(self.size_y, unit.y + reach + 1)))
        return seen

    # ------------------------------------------------------------ the flags

    def knownFlags(self, number):
        """Where each standing enemy flag is as this army knows it, by owner:
        every one of them where flags are shown, and the ones it has found,
        where it last found them, where they are hidden."""
        standing = {owner: (unit.x, unit.y)
                    for owner, unit in self.flagBearers().items()
                    if owner != number and unit.on_board
                    and not unit.destroyed}
        if not self.flags_hidden:
            return standing
        found = self.maps.setdefault(number, ArmyMap()).flags
        return {owner: found[owner][:2] for owner in standing
                if owner in found}

    def supplyOf(self, number):
        """What this player's flag has left to heal with."""
        return self.supplies.get(number, (SUPPLY, 0))[0]

    def _outOfPlay(self, number):
        """Whether the turn has left this player out of the game: no flag
        standing, or nothing standing that could ever act."""
        carrier = self.flagOf(number)
        if carrier is None or carrier.destroyed or not carrier.on_board:
            return True
        return not any(unit.player is not None
                       and unit.player.number == number
                       and unit.on_board and not unit.destroyed
                       and unit.type_energy > 0 for unit in self.units)

    def _heal(self, events):
        """Let each standing flag heal the hurt units around it.

        Every flag reads the board the fighting and the rest left, so which
        is taken first decides nothing: a flag heals only its own army, and
        nothing here moves or destroys anything. A flag heals all it would or
        none of them - a crowd it cannot pay for gets nothing.
        """
        bearers = {number: unit for number, unit in self.flagBearers().items()
                   if unit.on_board and not unit.destroyed
                   and unit.state != UnitType.INITIAL}
        threats = [unit for unit in self.units
                   if unit.on_board and not unit.destroyed
                   and unit.player is not None]
        out = {number for number in self._playerNumbers()
               if self._outOfPlay(number)}
        for number, flag in bearers.items():
            supply, waited = self.supplies.get(number, (SUPPLY, 0))
            if supply < SUPPLY:
                waited += 1
                if waited >= REFILL:
                    supply, waited = supply + 1, 0
            hurt = sorted(
                (unit for unit in self.units
                 if unit.player is not None
                 and unit.player.number == number and unit is not flag
                 and unit.on_board and not unit.destroyed
                 and unit.type_energy > 0
                 and unit.health < unit.type_health
                 and squares_apart(unit, flag) <= HEAL_REACH),
                key=lambda unit: unit.name)
            stopped = None
            if hurt and any(unit.player.number != number
                            and unit.player.number not in out
                            and squares_apart(unit, flag) <= HEAL_BLOCK
                            for unit in threats):
                stopped = 'enemy'
            elif len(hurt) > supply:
                stopped = 'supply'
            if stopped is not None:
                events.append(Event(
                    'heal_stopped', unit=flag.name, reason=stopped,
                    hurt=len(hurt), supply=supply, players=owners(flag)))
            elif hurt:
                if supply == SUPPLY:
                    waited = 0
                supply -= len(hurt)
                for unit in hurt:
                    unit.health += 1
                    events.append(Event(
                        'healed', unit=unit.name, health=unit.health,
                        supply=supply, players=owners(unit)))
            self.supplies[number] = (supply, waited if supply < SUPPLY else 0)

    def _wake(self, events):
        """End the sleep of every unit that was in a fight this turn."""
        for unit in self.units:
            if not unit.woken:
                continue
            if unit.asleep > 0:
                unit.asleep = 0
                if getattr(unit, 'trace', None) is not None:
                    unit.trace['woken'] = True
                events.append(Event('woken', unit=unit.name,
                                    players=owners(unit)))
        # the event says what a controller came to; where its run went is
        # the trace's alone, so that it is stored once a unit and not twice
        for trace in self.traces:
            events.append(Event('thought', players=str(trace['player']),
                                **{k: v for k, v in trace.items()
                                   if k not in ('player', 'ran')}))

    def _playerNumbers(self):
        """Every player number the board holds a unit for."""
        return {unit.player.number for unit in self.units
                if unit.player is not None}

    def isOut(self, player_number):
        """Whether this player's flag had already fallen when the turn began.

        A unit of theirs takes no order and lands no attack: an army without
        its flag is terrain. Read once at the top of `commit`, so it is the
        same answer for every unit in one resolution - a flag falling mid-turn
        does not silence an army that was still in the game when the turn
        started.
        """
        return player_number in self.out

    def _reportFallenFlags(self, events):
        """Say which flags fell while this turn was being resolved.

        Reported after the fighting rather than inside it: a flag falls
        because its carrier was destroyed, and the destruction is already
        reported where it happened. This is what it cost the player.
        """
        for number, carrier in self.flagBearers().items():
            if carrier.destroyed and number not in self.out:
                events.append(Event('flag_fallen', unit=carrier.name,
                                    player=number,
                                    players=owners(carrier)))

    def _rest(self, events):
        """Give REST_GAIN energy back to every unit standing on the board.

        Whatever the unit did this turn - moved, struck, was struck, thought,
        was charged by its meter, slept or stood still - it recovers the same
        amount (R3.9). Nothing recovers past the energy its type was designed
        with, so a type designed with none recovers nothing, and a destroyed
        unit recovers nothing. The turn's account reports a rest only where
        the energy rose, so a full army at rest is not a line per unit.
        """
        for unit in self.units:
            if unit.destroyed or not unit.on_board:
                continue
            if unit.energy >= unit.type_energy:
                continue
            unit.energy = min(unit.type_energy,
                              unit.energy + UnitType.REST_GAIN)
            events.append(Event('rested', unit=unit.name,
                                energy=unit.energy,
                                players=owners(unit)))

    def _deploy(self, events):
        """Place the units waiting to be put on the board."""
        for unit in self.units:
            if unit.on_board and not unit.destroyed and unit.state == UnitType.INITIAL:
                unit.occupy(unit.x, unit.y)
                unit.state = UnitType.NOP
                events.append(Event(
                    'deployed', unit=unit.name, x=unit.x, y=unit.y,
                    players=owners(unit)))

    def _move(self, events):
        """Plan every move against the board as the turn began, then apply them.

        Returns the head-on pairs to be fought out, and the set of squares the
        movement left empty - judged once, so that one contest resolving cannot
        change where another contest's survivors may fall back to.
        """
        plans = []
        for unit in self.units:
            if not unit.on_board or unit.destroyed:
                continue
            if unit.player is not None and self.isOut(unit.player.number):
                # an army without its flag is terrain: it holds its square and
                # goes nowhere. The order is consumed rather than kept, so
                # nothing is waiting to be carried out if the board is read
                # again
                unit.state = UnitType.NOP
                unit.direction = UnitType.NONE
                continue
            destination, refusal = unit.planMove()
            if refusal is not None:
                events.append(Event(
                    'refused', unit=unit.name, x=unit.x, y=unit.y,
                    reason=refusal, players=owners(unit)))
            if destination is not None:
                plans.append([unit, (unit.x, unit.y), destination])
            # the order is consumed whether or not it was carried out
            if unit.state == UnitType.MOVING:
                unit.state = UnitType.NOP
                unit.direction = UnitType.NONE

        # two units each ordered into the square the other is leaving collide
        # rather than trading places
        by_origin = {origin: plan for plan, origin in
                     ((plan, plan[1]) for plan in plans)}
        pairs = []
        paired = set()
        for unit, origin, destination in plans:
            if id(unit) in paired:
                continue
            other = by_origin.get(destination)
            if other is None or id(other[0]) in paired:
                continue
            if other[2] == origin:
                pairs.append(tuple(sorted(
                    (unit, other[0]),
                    key=lambda u: (u.player.number, u.name))))
                paired.add(id(unit))
                paired.add(id(other[0]))
        # fought in a settled order, so that two collisions resolving in the
        # same turn cannot depend on which was noticed first
        pairs.sort(key=lambda pair: (pair[0].player.number, pair[0].name))

        # everything planned is paid for, whether it arrives or collides
        for unit, origin, destination in plans:
            unit.energy = unit.energy - unit.move_cost

        movers = [plan for plan in plans if id(plan[0]) not in paired]

        # how each move reads is decided from the plan, before any of it is
        # applied. Reading it off the destination square as each unit was
        # placed made it depend on which mover went first, so two units
        # arriving together were narrated as one engaging the other, and which
        # one was whichever the board happened to hold first
        standing = {}
        for x in range(self.size_x):
            for y in range(self.size_y):
                occupant = self.board[x, y]
                if type(occupant) is UnitType:
                    standing[(x, y)] = occupant
        leaving = {id(plan[0]) for plan in movers}
        arrivals = {}
        for unit, origin, destination in movers:
            arrivals[destination] = arrivals.get(destination, 0) + 1

        # vacate every mover's origin before placing any of them, so that a
        # chain of units advancing together needs no ordering rule
        for unit, origin, destination in movers:
            unit.vacate()
        for unit, origin, destination in movers:
            unit.moved_from = origin
            unit.occupy(*destination)
            held_by = standing.get(destination)
            if held_by is not None and id(held_by) not in leaving:
                detail = {'target': held_by.name,
                          'players': owners(unit, held_by)}
                kind = 'engaged'
            elif arrivals[destination] > 1:
                detail = {'players': owners(unit)}
                kind = 'joined'
            else:
                detail = {'players': owners(unit)}
                kind = 'moved'
            events.append(Event(
                kind, unit=unit.name, x=destination[0], y=destination[1],
                **detail))

        free = {(x, y) for x in range(self.size_x) for y in range(self.size_y)
                if type(self.board[x, y]) is Empty}
        return pairs, free

    def _fight(self, events, pairs, free, struck):
        """Fight out every square more than one unit finished the turn in."""
        for x in range(self.size_x):
            for y in range(self.size_y):
                square = self.board[x, y]
                if not (type(square) is list):
                    continue
                if len(square) > 1:
                    resolveContest(self.board, x, y, list(square), free,
                                   events, self.out, struck)
                else:
                    self.board[x, y] = square[0]

        # a collision is fought between whoever is still standing after the
        # squares have been decided
        for first, second in pairs:
            if first.destroyed or second.destroyed:
                continue
            resolveCollision(first, second, events, self.out, struck)

        # a destroyed unit holds no square
        for unit in self.units:
            if unit.destroyed and unit.on_board:
                unit.vacate()
                unit.on_board = False
                events.append(Event('removed', unit=unit.name,
                                    players=owners(unit)))
